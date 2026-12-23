"""Round 26. Python 3 + numpy. Exact finite enumeration and distribution propagation.
All examples are toy models. No random sampling. See printed metric labels.
"""
import itertools as it
from collections import Counter
import numpy as np
bits=(0,1)
states=list(it.product(bits,repeat=5))
def transition(state,u,variant=0,cut=0):
    x,y,r,s,c=state
    return (x^y^u,x^variant,r,s,c), (0 if cut else c*(r^s))
def rows(variant=0,cut=0):
    return [transition(state,u,variant,cut) for state in states for u in bits]
base=rows()
def entropy(values):
    p=np.array(list(Counter(values).values()))/len(values)
    return -p@np.log2(p)
def mi(labels,vals):
    return entropy(labels)+entropy(vals)-entropy(list(zip(labels,vals)))
def assess(gap=0,rule=0,fork=0,erase=0,sealed=0,cut=0,cancel=0):
    """Ordinary active ticks only. Initial writes/resets outside the kernel.
    Both branch clocks identical in copy test. No reads from external history.
    """
    data=[]; actions=[]; labels=[]; link=0
    for v,x,y,w,u in it.product(bits,repeat=5):
        state=(x,y,w if erase else v,v if cancel else 0,1-sealed)
        data.append(state);labels.append(v)
        actions.append(transition(state,u,rule,cut)[1])
        flip=(*state[:2],1-state[2],*state[3:])
        link=max(link,int(transition(flip,u,rule,cut)[1]!=actions[-1]))
    tested=rows(rule,cut)
    full=int(tested==base)
    core=int(all(i[0]==j[0] for i,j in zip(tested,base)))
    # Count independent active 2-bit x,y blocks in the post-transition system.
    count=1+fork
    def block(z):
        return sum([transition((z[i],z[i+1],0,0,1),0,rule,cut)[0][:2]
                    for i in range(0,len(z),2)],())
    adj=np.zeros((2*count,2*count),int)
    for i in range(2*count):
        z=[0]*(2*count);z[i]=1
        adj[i]=np.array(block(z))!=block([0]*(2*count))
    assert all(adj[i,i^1] for i in range(len(adj)))
    org=int(np.all(np.linalg.matrix_power(adj+np.eye(len(adj),dtype=int),len(adj))>0))
    return (int(gap==0),full,org,round(mi(labels,data)),link,round(mi(labels,actions)),core)
print("case E Rfull O H link Use Rstate")
for name,opts in [('base',{}),('pause',dict(gap=1)),('rule',dict(rule=1)),
    ('reset',dict(erase=1)),('copy',dict(fork=1)),('cut',dict(cut=1)),
    ('sealed',dict(sealed=1)),('cancel',dict(cancel=1))]:
    print(name,assess(**opts))
scan=[assess(*cfg) for cfg in it.product(bits,repeat=5)]
assert len(set(row[:5] for row in scan))==32
assert all(r[5]<=r[3] for r in scan)
print('Distinct 5-tuples, distinct 6-tuples',len(set(r[:5] for r in scan)),len(set(r[:6] for r in scan)))
# Same learning kernel and initial distribution as round 25. e=2 means blank.
def memory(learn=.6,forget=.25,drift=.04):
 T=np.zeros((12,12))
 for ee,gg in it.product(range(3),range(4)):
  for l,pl in enumerate([1-learn,learn]):
   gl=min(3,max(0,gg+l*[-1,1,0][ee]))
   for new,pf in [(ee,1-forget),(2,forget)]:
    for dx,pd in [(-1,drift/2),(0,1-drift),(1,drift/2)]:
     T[4*ee+gg,4*new+max(0,min(gl+dx,3))]+=pl*pf*pd
 assert np.allclose(T.sum(1),1)
 return T
T=memory()
p0=np.zeros(12);p0[[1,2,5,6]]=.25
P4=p0@np.linalg.matrix_power(T,4)
# A and B start as copies of one sample, including the SAME g.
start=np.diag(P4)
def write(event):
    return np.eye(12)[np.arange(12)%4+4*event]
WA,WB=write(1),write(0)
pr=1/(1+np.exp(1.5-np.arange(12)%4))
A,B=np.meshgrid(pr,pr,indexing='ij')
def ent(P):
    p=P[P>0]
    return -p@np.log2(p)
def evaluate(P):
    assert np.allclose(P.sum(),1)
    avg=lambda x:np.sum(P*x)
    pa,pb=avg(A),avg(B)
    lpol=avg(abs(A-B))/2
    # Z is the ordered pair, stored using a code 12*i+j. Decode and check each state.
    z=np.arange(144).reshape(12,12)
    assert np.array_equal(P[z//12,z%12],P)
    lmerge=ent(P)-ent(P.ravel())
    assert np.isclose(lmerge,0)
    print('P(A), P(B), half mean gap, Lpol*, Hjoint, Lmerge',
          np.round([pa,pb,abs(pa-pb)/2,lpol,ent(P),lmerge],9))
    return lpol
def roll(repeated):
    P=start.copy()
    for i in range(1,33):
        if i==1 or repeated:P=WA.T@P@WB
        P=T.T@P@T
        if i in (1,4,8,16,32):
            print('repeat' if repeated else 'single',4+i,end=' ')
            evaluate(P)
        if i==8:cut=P.copy()
    return cut
single=roll(False);P=roll(True)
def hit(prob,horizon=8,barrier=4,feedback=False):
    """Position starts at 0. Goal is to hit either boundary on or before horizon.
    In feedback mode, draw at zero, then keep going in the chosen direction.
    """
    v=np.zeros((2*barrier+1,)+prob.shape);v[barrier]=1.
    for _ in range(horizon):
        w=np.zeros_like(v);w[0]=v[0];w[-1]=v[-1]
        for j in range(1,2*barrier):
            p=float(j>barrier) if feedback and j!=barrier else prob
            w[j+1]+=v[j]*p;w[j-1]+=v[j]*(1-p)
        v=w
    assert np.allclose(v.sum(0),1)
    return v[0]+v[-1]
def strategies(P):
    avg=lambda x:np.sum(P*x)
    baseline=.5*(hit(A)+hit(B))
    half=(A+B)/2
    print('reference individual returns',avg(hit(A)),avg(hit(B)))
    for name,pol,V in [('A',A,hit(A)),('B',B,hit(B)),('tick',half,hit(half)),
        ('role',half,baseline),('persist',half,hit(half,feedback=True))]:
        da,db=avg(abs(pol-A)),avg(abs(pol-B))
        print(name,'first Lpol, success, Lcoh',np.round([max(da,db),avg(V),avg(baseline-V)],9))
    # A toy action utility test, external to the stochastic policies.
    for name,p in [('fair',.5),('minimax',10/11),('A',1.),('B',0.)]:
        print(name,'regrets',20*(1-p),2*p)
strategies(P)
# Fully opposed deterministic ideals, with fair per-tick randomization.
print('pure ideals: tick success',hit(np.array(.5)))
print('consistency',.75**128,(1-.02*(2-np.sqrt(2)))**16)

# Full distributions of stopped trajectories, distinct even when ending at the same place.
def paths(path=(), pos=0):
    if abs(pos)==4 or len(path)==8:
        yield path
    else:
        for a in (0,1):
            yield from paths(path+(a,),pos+2*a-1)
traj=list(paths())
def trajectory(p):
    return np.stack([p**sum(z)*(1-p)**(len(z)-sum(z)) for z in traj])
def TV(x,y):
    return abs(x-y).sum(0)/2
Apaths=trajectory(A);Bpaths=trajectory(B)
mid=(A+B)/2
stick=np.zeros_like(Apaths)
stick[traj.index((0,)*4)]=1-mid
stick[traj.index((1,)*4)]=mid
deltas=np.array([2*sum(z)-len(z) for z in traj])
def measure(x):
    return (P*x).sum()
gap=measure(TV(Apaths,Bpaths))/2
print('traj_count, Ltraj*',len(traj),gap)
for name,d in [('tick',trajectory(mid)),('role',(Apaths+Bpaths)/2),('persist',stick)]:
    assert np.allclose(d.sum(0),1)
    risk=max(measure(TV(d,Apaths)),measure(TV(d,Bpaths)))
    assert risk+1e-10>=gap
    if name=='role':assert np.isclose(risk,gap)
    left=measure(d[deltas==-4].sum(0))
    right=measure(d[deltas==4].sum(0))
    print('trajectory', name,'Ltraj, left, right, success',risk,left,right,left+right)
# Exact boolean counterexample: cancellation through paired encoding.
assert assess(cancel=1)[3:6]==(1,1,0)
