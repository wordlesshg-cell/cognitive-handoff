"""Additional exact checks for the paper. Standard library only."""
from fractions import Fraction as F
from itertools import permutations,product
from collections import Counter,defaultdict
from math import prod,log2
from pathlib import Path
import csv
# Each target computes on the carrier assigned AFTER the move.
# Every edge from a differently located previous register is noisy, including self-reads.
parents=((0,3),(0,),(2,1),(2,))
states=list(product([0,1],repeat=4))
def ring(x):
    return tuple(sum(x[j] for j in group)%2 for group in parents)
def plus(x,y):
    return tuple(i^j for i,j in zip(x,y))
def propagate(seq,e,b):
    p={(0,)*4:F(1)}
    total=0
    counts=[]
    for h in range(1,5):
        prev,curr=seq[:h-1],seq[:h]
        cross=[sum((i in curr)!=(j in prev) for j in group) for i,group in enumerate(parents)]
        total+=sum(cross);counts.append(sum(cross))
        q=[(1-(1-2*e)*(1-2*b)**d)/2 for d in cross]
        noise={y:prod(a if bit else 1-a for bit,a in zip(y,q)) for y in states}
        nxt=defaultdict(F)
        for x,px in p.items():
            for y,py in noise.items():
                nxt[plus(ring(x),y)]+=px*py
        p=nxt
        assert sum(p.values())==1
    correct=[sum(v for x,v in p.items() if not x[i]) for i in range(4)]
    joint=p[(0,)*4]
    mi=4+sum(float(v)*log2(float(v)) for v in p.values() if v)
    return counts,correct,joint,mi
def fmt(x):return f'{float(x):.9f}'
rows=[]
assert len({ring(x) for x in states})==16
for b in [F(0),F(1,10),F(1,5),F(1,2)]:
    for seq in permutations(range(4)):
        cross,cor,joint,mi=propagate(seq,F(1,10),b)
        rows.append([''.join(map(str,seq)),float(b),*cross,sum(cross),*map(fmt,cor),fmt(sum(cor)/4),fmt(joint),fmt(mi)])
    chunk=rows[-24:]
    print('b',float(b),'reference, worst mean, best mean')
    for row in (chunk[0],min(chunk,key=lambda x:x[-3]),max(chunk,key=lambda x:x[-3])):
        print(row)
    print('ranges',[(min(r[j] for r in chunk),max(r[j] for r in chunk)) for j in [-3,-2,-1]])
    if not b:assert len(set(tuple(row[-7:]) for row in chunk))==1
with open('migration.csv','w',newline='') as f:
    csv.writer(f).writerows([['order','bridge','n1','n2','n3','n4','total','xa','ma','xb','mb','mean_ok','whole_ok','mutual_info'],*rows])
assert propagate((0,1,2,3),F(0),F(0))[2]==1
# Rational propagation of the 12-state learning model.
def memory(l=F(3,5),f=F(1,4),d=F(1,25)):
    mat=[[F(0) for _ in range(12)] for _ in range(12)]
    clamp=lambda k:max(0,min(k,3))
    for i in range(12):
        e,g=divmod(i,4)
        for learn,pl in enumerate([1-l,l]):
            y=clamp(g+learn*[-1,1,0][e])
            for ee,pf in [(e,1-f),(2,f)]:
                for z,pd in [(-1,d/2),(0,1-d),(1,d/2)]:
                    mat[i][4*ee+clamp(y+z)]+=pl*pf*pd
        assert sum(mat[i])==1
    return mat
def MI(A,B):
    return .5*sum(float(a)*log2(float(2*a/(a+b))) for p,q in [(A,B),(B,A)] for a,b in zip(p,q) if a)
def memory_audit(l,f,d):
    mat=memory(l,f,d)
    P=[[F(int(i in (1+4*v,2+4*v)),2) for i in range(12)] for v in (0,1)]
    for h in range(129):
        for v in (0,1):
            assert sum(P[v][4*v:4*v+4])==(1-f)**h
            assert sum(P[v])==1
        G=[[sum(p[j::4]) for j in range(4)] for p in P]
        if h in (4,32,128):
            print('memory',h,float((1-f)**h),MI(*G))
        if h==32:trace=MI(*G)
        P=[[sum(p[i]*mat[i][j] for i in range(12)) for j in range(12)] for p in P]
    return trace
for ll,ff,dd in [(60,25,4),(0,25,4),(60,25,0),(60,25,20),(60,50,4)]:
    trace=memory_audit(F(ll,100),F(ff,100),F(dd,100))
    print('sensitivity %',ll,ff,dd,'trace t32',trace)
# 256 fixed-length histories truncated at the first visit of either barrier.
ends=Counter()
for seq in product([-1,1],repeat=8):
    z=0
    for k,a in enumerate(seq,1):
        z+=a
        if abs(z)==4:break
    ends[(seq[:k],abs(z)==4)]+=1
print(Counter((len(t),win) for (t,win) in ends))
assert len(ends)==202 and sum(n for (t,win),n in ends.items() if win)==92
