"""Recheck the unused cue polarity, plus recovery controls."""
import contextlib, io, csv
import numpy as np
from itertools import product
from collections import defaultdict
with contextlib.redirect_stdout(io.StringIO()):
    from round25 import environment, curve
with open('memory.csv','w',newline='') as f:
    csv.writer(f).writerows([['tick','content','query','trace','policy','action_gap','after_clear_8']]+
        [[i,*map(float,row)] for i,row in enumerate(curve)])
for cfg in ([3]*6,[3,1,3,1,5,5]):
 for mode in ['side','parasite','direct','relay']:
    out=[]
    for polarity in [0,1]:
        def env(*args):
            return environment(*args,initial_R=polarity)
        out.append([env(cfg,mode,0)[0],env(cfg,mode,1)[0],env(cfg,mode,1,True)[0],env(cfg,mode,1)[1]])
    print(cfg,mode,'R=0/1',out)
    assert np.allclose(out[0],out[1],rtol=0,atol=1e-12)
# Reachable-state test of extension and of delay in the readout.
def step(s,u):x,m=s;return (x^m^u,x)
for horizon in (1,2,3,4):
    groups=defaultdict(list)
    for s in product([0,1],repeat=2):
        signature=[]
        for test in product([0,1],repeat=horizon-1):
            z=s; signature.append(z[1])
            for u in test:
                z=step(z,u);signature.append(z[1])
        groups[tuple(signature)].append(s)
    print('horizon',horizon,'classes',list(groups.values()))
    assert len(groups)==(2 if horizon==1 else 4)
for d in (0,.01,.1,.5):
    best=max(sum(.5*(1-d if x==m else d)*(g[m]==x) for x,m in product([0,1],repeat=2))
             for g in product([0,1],repeat=2))
    print('disagreement',d,'best predict next',best)
    assert abs(best-(1-d))<1e-12
