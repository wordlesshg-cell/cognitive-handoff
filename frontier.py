"""Supplement to the English edition. Compare a finite TV frontier to sparse LPs.
Run from this folder. No downloads and no sampling. Requires numpy and scipy.
"""
from contextlib import redirect_stdout
import os
import io
import csv
import numpy as np
from scipy import sparse
from scipy.optimize import linprog
with redirect_stdout(io.StringIO()):
    import round26 as old

# The policy depends only on (gA,gB). Pooling identical conditional laws
# preserves the optimum by convexity, and a pooled policy can be copied
# to every component with the same g. Set FULL_CONTEXT=1 for the full run.
mu = old.P.ravel()
keep = mu > 0
mu = mu[keep]
paths = old.traj
win = np.array([abs(2*sum(p)-len(p)) == 4 for p in paths])
def joint(a):
    return (a.reshape(len(paths),-1)[:,keep] * mu).T
p,q = joint(old.Apaths),joint(old.Bpaths)
if os.getenv("FULL_CONTEXT")=="1":
    orig=np.flatnonzero(keep)
    zmap={z:i for i,z in enumerate(orig)}
    flip=lambda v: 4*(1-v//4 if v//4 < 2 else 2)+3-v%4
    rev=[zmap[flip(z%12)*12+flip(z//12)] for z in orig]
else:
    grouping=np.eye(16)[np.array([4*((z//12)%4)+z%4 for z in np.flatnonzero(keep)])].T
    mu,p,q=grouping@mu,grouping@p,grouping@q
    orig=np.arange(16)
    rev=[4*(3-z%4)+(3-z//4) for z in orig]
m,h = (p+q)/2, np.abs(p-q)/2
r0 = h.sum()/2
b0 = m[:,win].sum()
assert np.allclose(m.sum(1),mu)
inv=[paths.index(tuple(1-a for a in t)) for t in paths]
assert np.max(np.abs(p[rev][:,inv]-q)) < 1e-14
assert np.array_equal(win[inv],win)

def cells(k):
    group={}
    for i,path in enumerate(paths):
        group.setdefault(path[:k],[]).append(i)
    mat=np.zeros((len(group),len(paths)))
    for i,js in enumerate(group.values()):
        mat[i,js]=1
    return sparse.kron(sparse.eye(len(mu)),sparse.csr_matrix(mat),format='csr')

def formula(C):
    def agg(arr):return C@arr.ravel()
    w,f=agg(h*win),agg(h*(~win))
    cap=agg(m*(~win))*(agg(np.broadcast_to(win,m.shape))>0)
    free=np.minimum(w,f)
    cheap=np.minimum(np.maximum(w,f),cap)-free
    costly=cap-cheap-free
    assert min(cheap.min(),costly.min())>-1e-13
    return free.sum(),cheap.sum(),costly.sum()

def curve(parts,delta):
    g,t,u=parts
    return b0+g+min(2*delta,t)+min(max(2*delta-t,0)/2,u)

# Independent optimizer. Variables s, y, z (one entry per context and path).
# y >= |s-p|, z >= |s-q|, fixed context/prefix masses, two global TV caps.
def lp(C):
    n=m.size
    I=sparse.eye(n,format='csr')
    ones=sparse.csr_matrix(np.ones((1,n)))
    empty=sparse.csr_matrix((1,n))
    G=sparse.bmat([[I,-I,None],[-I,-I,None],[I,None,-I],[-I,None,-I],
                   [empty,ones,empty],[empty,empty,ones]],format='csr')
    rhs=np.r_[p.ravel(),-p.ravel(),q.ravel(),-q.ravel(),0.,0.]
    A=sparse.hstack([C,sparse.csr_matrix((C.shape[0],2*n))],format='csr')
    b=C@m.ravel()
    obj=np.r_[np.tile(win.astype(float),len(mu)),np.zeros(2*n)]
    def solve(radius,sign):
        rhs[-2:]=2*radius
        scale=1000.
        result=linprog(sign*obj,A_ub=G,b_ub=rhs*scale,A_eq=A,b_eq=b*scale,bounds=(0,None),
                       method='highs-ds',options={'primal_feasibility_tolerance':1e-10,
                                                 'dual_feasibility_tolerance':1e-10})
        if not result.success:raise RuntimeError(result.message)
        s=result.x[:n].reshape(m.shape)/scale
        err=np.abs(C@s.ravel()-b).max()
        risk=max(abs(s-p).sum(),abs(s-q).sum())/2
        assert s.min()>-1e-9 and risk<=radius+2e-8 and err<1e-9
        return s[:,win].sum(),risk,s
    return solve

def witness():
    # Explicit maximizing distribution at k=1 and the minimum radius.
    # Distribute each class transfer in proportion to the coordinate budgets.
    s=m.copy()
    for first in (0,1):
        group=np.array([t[0]==first for t in paths])
        yes=group&win
        no=group&~win
        hw=h[:,yes].sum(axis=1)
        hf=h[:,no].sum(axis=1)
        d=np.minimum(hw,hf)
        for mask,r,sign in [(yes,hw,1),(no,hf,-1)]:
            factor=np.divide(d,r,out=np.zeros_like(d),where=(r>0))
            s[:,mask]+=sign*h[:,mask]*factor[:,None]
    assert np.min(s)>-1e-14
    assert abs(cells(1)@(s-m).ravel()).max()<1e-13
    assert max(abs(abs(s-x).sum()/2-r0) for x in [p,q]) < 1e-13
    assert abs(s[:,win].sum()-b0-formula(cells(1))[0])<1e-13
    with open('prefix1_witness.csv','w',newline='') as out:
        wr=csv.writer(out)
        wr.writerow(['context','path','joint_P','joint_Q','joint_S'])
        for i,id in enumerate(orig):
            for j,t in enumerate(paths):
                wr.writerow([id,'t'+''.join(map(str,t)),p[i,j],q[i,j],s[i,j]])
    print('witness: success, TV to A and B',s[:,win].sum(),abs(s-p).sum()/2,abs(s-q).sum()/2)

def main():
    witness()
    print('Positive contexts',len(mu),'paths',len(paths),'minimax radius',r0,'role success',b0)
    errors=[]
    with open('frontier.csv','w',newline='') as file,open('lp_checks.csv','w',newline='') as check:
        writer=csv.writer(file)
        audit=csv.writer(check)
        writer.writerow('prefix,free,cheap,costly,success_min_at_r0,success_max_at_r0,success_ceiling,radius_for_ceiling'.split(','))
        audit.writerow('prefix,test,radius,analytic,lp,absolute_error,actual_risk'.split(','))
        for k in range(9):
            C=cells(k)
            parts=formula(C)
            g,t,u=parts
            solve=lp(C)
            cap=b0+g+t+u
            top=r0+t/2+u
            writer.writerow([k,g,t,u,b0-g,b0+g,cap,top])
            print('prefix',k,'at optimum',b0-g,b0+g,'ceiling and radius',cap,top)
            for desc,delta in [('min',0),('max',0),('early',t/4),('bend',t/2),
                               ('late',t/2+u/2),('ceiling',t/2+u)]:
                pred=b0-g if desc=='min' else curve(parts,delta)
                val,risk,S=solve(r0+delta,1 if desc=='min' else -1)
                err=abs(pred-val)
                errors.append(err)
                audit.writerow([k,desc,r0+delta,pred,val,err,risk])
    print('LPs',len(errors),'max discrepancy',max(errors))
    assert max(errors)<2e-7
    assert abs(b0-.8345344602686)<1e-11
    assert abs(formula(cells(1))[0]+b0-.9460646733327)<1e-11
if __name__=='__main__':main()
