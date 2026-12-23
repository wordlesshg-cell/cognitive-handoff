"""Independent symmetric finite problems. No walk model or trajectory inputs.
These are seeded test fixtures, not Monte Carlo estimates of performance.
"""
import csv
import numpy as np
from scipy.optimize import linprog

def solve(P,Q,cells,W,r,sign):
    n=len(P)
    # Independent epigraph formulation in positive parts, using normalization.
    # TV(S,P) = sum_i max(S_i-P_i,0).
    I=np.eye(n)
    Z=np.zeros_like(I)
    O=np.ones((1,n))
    z=np.zeros_like(O)
    A=np.block([[I,-I,Z],[I,Z,-I],[z,O,z],[z,z,O]])
    C=(np.unique(cells)[:,None]==cells).astype(float)
    D=np.zeros_like(C)
    b=C@((P+Q)/2)
    lp=linprog(np.r_[sign*W,np.zeros(2*n)],A_ub=A,b_ub=np.r_[P,Q,r,r],
               A_eq=np.block([C,D,D]),b_eq=b,bounds=(0,None),method="highs",
               options={'primal_feasibility_tolerance':1e-9,
                        'dual_feasibility_tolerance':1e-9})
    assert lp.success, lp.message
    S=lp.x[:n]
    assert np.allclose(C@S,b,atol=1e-8,rtol=0)
    for law in P,Q: assert np.abs(S-law).sum()*.5<=r+1e-8
    return S@W

def bounds(P,Q,C,W):
    # Alternative evaluation by marginal prices, without frontier.py.
    h=abs(P-Q)/2
    M=(P+Q)/2
    gain=one=two=0.
    for cell in np.unique(C):
        w=(C==cell)&(W==1)
        f=(C==cell)&(W==0)
        if not w.any(): continue
        lo,hi=sorted((h[w].sum(),h[f].sum()))
        cap=M[f].sum()
        gain+=lo
        one+=min(hi,cap)-lo
        two+=max(cap-hi,0.)
    return M@W,h.sum()/2,gain,one,two

def run():
    rng=np.random.default_rng(147)
    errors=[]
    with open('stress.csv','w',newline='') as out:
        wr=csv.writer(out)
        wr.writerow(['instance','n','test','radius','prediction','lp','abs_error'])
        for k in range(48):
            n=int(rng.integers(4,20))
            inv=np.arange(2*n)^1
            # Combine cells mapped onto themselves and distinct pairs of cells.
            base=rng.integers(0,4,n)
            coupled=base>=2
            cells=np.column_stack((2*base,2*base+coupled)).ravel()
            W=np.repeat(rng.integers(0,2,n),2)
            raw=rng.integers(0,10,2*n)
            if k==0:raw[:]=1
            if k==1:W[:]=0
            if k==2:W[:]=1
            P=raw/raw.sum()
            Q=P[inv]
            j,r,g,t,u=bounds(P,Q,cells,W)
            for name,sign,d in [('minimum',1,0.),('maximum',-1,0.),
                                ('random slack',-1,rng.random()*(t/2+u)),
                                ('ceiling',-1,t/2+u)]:
                pred=j-g if sign==1 else j+g+min(t,2*d)+min(u,max(d-t/2,0.))
                val=solve(P,Q,cells,W,r+d,sign)
                err=abs(val-pred)
                wr.writerow([k,len(P),name,r+d,pred,val,err])
                errors.append(err)
    for sign in [1,-1]:
        val=solve(np.array([.8,.2]),np.array([.2,.8]),np.array([0,0]),np.array([1,0]),.3,sign)
        assert abs(val-.5)<1e-10
    print('Symmetric finite LPs',len(errors),'max discrepancy',max(errors))
    print('Without symmetry, both endpoints at minimum radius equal 0.5 in S3 example.')
    assert max(errors)<1e-8
if __name__=='__main__':run()
