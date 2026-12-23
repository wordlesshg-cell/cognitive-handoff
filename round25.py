"""Executable extracts relevant to the article, with both cue polarities."""
import numpy as np
import itertools as it

def H(p):
 p=np.array(p);p=p[p>0]
 return -p@np.log2(p)
def js(x):
 return max(0., H(x.mean(axis=0))-(H(x[0])+H(x[1]))/2)
def bern(x):
 return np.stack((1-x,x),axis=-1)
def metrics(P):
 p=P.reshape(2,3,4)
 E=p.sum(axis=2);G=p.sum(axis=1)
 f=G@(1/(1+np.exp(1.5-np.arange(4))))
 return np.array([js(E),js(bern(E@[.1,.9,.5])),js(G),js(bern(f)),f[1]-f[0]])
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
def reset(P,erase_e,erase_g):
 Z=P.copy().reshape(2,3,4)
 if erase_e:
  gg=Z.sum(1); Z[:]=0;Z[:,2]=gg
 if erase_g:
  ee=Z.sum(2); Z[:]=0;Z[:,:,1]=Z[:,:,2]=ee/2
 return Z.reshape(2,12)
P0=np.zeros((2,12));P0[0,1:3]=.5;P0[1,5:7]=.5
T=memory()
def forward(P,h):return P@np.linalg.matrix_power(T,h)
def measures(P):
 return np.r_[metrics(P),metrics(forward(reset(P,True,False),8))[3]]
curve=np.array([measures(forward(P0,h)) for h in range(129)])
assert np.allclose(curve[:,0],.75**np.arange(129))
for h in [0,1,2,4,8,16,24,32,64,128]:
 print('time',h,'content query trace policy TV goal',curve[h])
for ee,gg in it.product(range(2),repeat=2):
 p=reset(forward(P0,4),ee,gg)
 print('erase e,g',ee,gg,'now',measures(p),'after 8',measures(forward(p,8)))
# Environment. g takes a controlled value at the cue, so propagation uses two 256-state blocks.
import math
X=(np.arange(64)[:,None]>>np.arange(6))&1
a,m,b,r,L,R=X.T
def tv(p,q):
 return abs(p-q).sum()/2
def environment(cfg,mode,goal_bit,abl=False,transfer=False,initial_R=0):
 v=np.zeros((4,64));v[0,32*initial_R:32*initial_R+16]=1/16
 results=[];G=side=itd=back=feedback=0.
 obs=np.zeros((2,2,2)) # g, current R, action with u removed
 for step in range(1,25):
  typ=1 if step in (12,18) else 2 if step==20 else 0
  j=np.searchsorted(np.cumsum(cfg),step);err=[]
  for i,n in enumerate(cfg):
   e=.1+.08*(j==i)
   err.append(sum(math.comb(n-1,z)*.1**z*.9**(n-1-z)*(e if z==n//2 else 1) for z in range(n//2,n)))
  err=np.array(err)
  nxt=np.zeros_like(v);score=0
  if typ==2 and abl:
   v=np.repeat(v.reshape(4,4,16).sum(2)/16,16,axis=1)
  for h in range(4):
   noisy=.25*int(h>0)
   for u in [0,1]:
    flag=(goal_bit^(a^b if transfer else 0)) if typ==2 else 0
    goal=[a,0*a,0*a+initial_R][typ]^u^flag
    pick=[a,m,r if mode=='relay' else R if mode=='direct' else a][typ]
    action=pick^u^(flag if mode in ('relay','direct') else 0)
    y=np.stack([a^r^b,L if step in (11,17) else a,action,R if step==19 else b,L,R],axis=1)
    z=err.copy();z[2]=err[2]+noisy*(1-2*err[2])
    noise=np.where(X,z,1-z).prod(1)
    T=noise[(y@(2**np.arange(6)))[:,None]^np.arange(64)]
    if typ==2:
     wt=.5*v[h].sum()
     side+=.5*v[h]@(.1+.8*(R==initial_R))
     # Causal contrasts conditional on pre-action state. Path output intervention after noise.
     if mode in ['direct','relay']:
      itd+=wt*js(bern(np.array([z[2],1-z[2]])))
      for gg in [0,1]:
       candidate=pick^gg
       obs[gg]+=np.eye(2)[R].T@((.5*v[h])[:,None]*bern(z[2]+candidate*(1-2*z[2])))
      # Intervention on x_B' with environment held fixed. x_A'' = x_A' xor m_B' xor x_B' xor noise.
      n=cfg[0];znext=sum(math.comb(n,k)*.1**k*.9**(n-k) for k in range(n//2+1,n+1))
      back+=wt*tv(bern(znext),bern(1-znext))
     # If a disconnected display is forced either way, the same action distribution obtains.
     actuate=np.array([0.,1.]) if mode!='side' else np.array([.5,.5])
     env=np.eye(4)[[0,3]]
     feedback+=wt*tv(bern(actuate[0])@env,bern(actuate[1])@env)
    if typ==2 and mode=='parasite':
     # Overrides actuator. Internal x_B' keeps ordinary update.
     ok=np.where((R^u)==goal,1-z[2],z[2])[:,None]
    else:
     ok=(goal[:,None]==b[None,:])
    p=.5*v[h]@T;q=.5*v[h]@(T*ok)
    score+=q.sum()
    nxt[0 if typ else max(0,h-1)]+=q
    nxt[[max(1,h-1),2,3][typ]]+=p-q
  G+=.95**(step-1)*(2*score-1)*[1,3,10][typ]
  v=nxt;results.append(score)
  assert abs(v.sum()-1)<1e-10
 marginal=0
 for rr in [0,1]:
  pr=obs[0,rr].sum()
  if pr: marginal+=pr*js(obs[:,rr]/pr)
 return np.array([results[19],G,side,itd,back,feedback,marginal])
for cfg in [[3]*6,[3,1,3,1,5,5]]:
 print('budget',cfg)
 ref=environment(cfg,'side',1)[1]
 for mode in ['side','parasite','direct','relay']:
  base=environment(cfg,mode,0); flipped=environment(cfg,mode,1)
  print(mode,'base',base,'flip',flipped[:2],'ablated acc',environment(cfg,mode,1,True)[0],
        'Vremove',flipped[1]-ref,'combo',environment(cfg,mode,1,False,True)[0])
  if mode in ['direct','relay']:
   assert abs(base[0]-[.618003,.785680 if mode=='direct' else .732525][int(cfg[1]==1)])<.000001
# 64-tick FIFO, writes after reads. No more than four writes before stopping.
from collections import defaultdict
def queue():
 st={(b,0,0,0):x for b,x in enumerate([40/49,9/49])}
 tm=over=0;badwait=wait=0;errors=np.zeros((3,4))
 bins=np.zeros((5,2))
 for step in range(1,65):
  tmp=defaultdict(float)
  for (b,c,k,n),w in st.items():
   e=[.01,.5][b];f=e*e*(3-2*e)
   G=sum(math.comb(12,j)*e**j*(1-e)**(12-j) for j in range(3))
   gate=G if c==0 else 0
   prob=gate*(f*e**3+(1-f)*(1-e)**3)
   tm+=w
   if n>0:
    wait+=w;badwait+=w*b;bins[n,b]+=w
    for j,rho in enumerate([.5,.2,(1-.6**n)/2]):
     errors[j]+=w*np.array([rho,e,gate*e+(1-gate)*rho,G*e+(1-G)*rho])
   for incoming in [0,1]:
    v=w*(.1 if incoming else .9);N=n+incoming
    if N>4:over+=v;continue
    C,K=(c-1,k) if c>0 else (2**k,min(2,k+1))
    for B,y in enumerate([[.955,.045],[.2,.8]][b]):
     tmp[B,C,K,N]+=v*(1-prob)*y
  st=tmp
 print('wait, cond bad, overflow, timeout',wait/tm,badwait/wait,over,sum(st.values()))
 print('freshness, task',1-errors/tm,.9-.8*errors/tm)
 print('occupancy by n and G/B',bins/tm)
queue()

# Deterministic finite-state genealogy. Trace 16 ancestor states x 4 private events.
def update(X):
 a,m,b,r=X.T
 return np.column_stack([a^r,a,b^m,b])
def ent(x):
 counts=np.unique(x,axis=0,return_counts=True)[1]
 return H(counts/counts.sum())
def mutual(x,y):return ent(x)+ent(y)-ent(np.column_stack([x,y]))
def genealogy():
 ancestor=X[:,:4];A=ancestor.copy();B=0*A
 times={}
 for h in range(7):
  if h:
   A=update(A)
   B=A.copy() if h<=2 else update(B)
  # At t=1 B is a passive snapshot. At t=2 it becomes hot, locked to A.
  # At t=3 separate active transitions. At t=4 opposite actuator policies.
  # At t=5 private events are latched and enter the next update as known local inputs.
  if h==6:
   A[:,0]^=X[:,4]; B[:,0]^=X[:,5]
  sA=np.column_stack((A,X[:,4] if h>=5 else np.zeros(len(X),int)))
  sB=np.column_stack((B,X[:,5] if h>=5 else np.zeros(len(X),int)))
  dup=min(mutual(ancestor,sA),mutual(ancestor,sB))>=4-1e-12
  pot=h>=2
  # The two logical outputs are authorized together beginning with tick 3.
  # Before tick 3 the second branch mirrors the first, afterwards its next state is local.
  executable=pot and h>=3
  mismatch=(A[:,0]!=(1^B[:,0])).mean() if h>=4 else 0.
  joint=ent(np.column_stack([sA,sB]))
  UA=joint-ent(sB);UB=joint-ent(sA) # deterministic projections of the full target
  assert (UA,UB)==((1.,1.) if h>=5 else (0.,0.) if h else (4.,0.))
  for k,ok in [('dup',dup),('potential',pot),('exec',executable),('act',mismatch>0),
               ('distinct',min(UA,UB)>0),('loss_5bit',joint>5),('loss_6bit',joint>6)]:
   if ok:times.setdefault(k,h)
  print('fork',h,dup,pot,executable,mismatch,UA,UB,joint)
 print(times)
 assert list(times.values())==[1,2,3,4,5,5]
genealogy()
# Does a later reward favor protecting g or protecting e?
# Unit reward for matching u when V=1 and reversing it when V=0.
def utility(q):
 return np.mean([.5+.5*metrics(forward(q,k))[4] for k in range(8)])
for start in [0,1,4,16]:
 rewards=np.array([utility(reset(forward(P0,start),i,j)) for i,j in it.product([0,1],repeat=2)])
 print("8-step mean rewards, full/g lost/e lost/both lost",start,rewards,"loss vs full",rewards[0]-rewards)
# Alternative branch experiment with the same 4-bit dynamics, changing only the release policy.
def check_split():
 for switch in [3,7]:
  first={}
  A=X[:,:4].copy(); B=A*0
  for step in range(1,7):
   def pair(x,y):
    x1=update(x)
    return x1, x1.copy() if step<switch else update(y)
   a1,b1=pair(A,B)
   # Perturb one side at a time and check whether the other side is influenced.
   changes=[]
   for i in range(4):
    z=np.eye(4,dtype=int)[i]
    changes.append((np.any(pair(A^z,B)[1]!=b1),np.any(pair(A,B^z)[0]!=a1)))
   separate=not np.any(changes) and ent(a1)==4 and ent(b1)==4
   assert separate==(step>=switch)
   if separate:first.setdefault("independent_updates",step)
   A,B=a1,b1
   if step>=4 and separate and np.any(A[:,0]!=(1^B[:,0])):first.setdefault("different_actions",step)
  print("release policy",switch,first)
check_split()
