"""Standard-library check of the published policy, including online realization."""
from collections import defaultdict
from csv import DictReader
from math import prod

mass=defaultdict(float)
table={}
with open('prefix1_witness.csv') as file:
    for r in DictReader(file):
        z,t=int(r['context']),r['path'][1:]
        row=tuple(float(r['joint_'+s]) for s in 'PQS')
        assert min(row)>=-1e-13
        assert min(row[:2])-1e-13 <= row[2] <= max(row[:2])+1e-13
        assert (z,t) not in table
        table[z,t]=row
        assert len(t)<=8 and all(abs(2*t[:i].count('1')-i)<4 for i in range(len(t)))
        assert len(t)==8 or abs(2*t.count('1')-len(t))==4
        for i in range(len(t)+1):
            for j,x in enumerate(row):
                mass[z,t[:i],j]+=x

# At any visited prefix, use the fraction of its mass assigned to the chosen child.
# Zero-probability histories need no special knowledge of future successes.
def conditional(z,t):
    total=mass[z,t[:-1],2]
    return mass[z,t,2]/total if total>0 else .5
for (z,t),(p,q,s) in table.items():
    online=mass[z,'',2]*prod(conditional(z,t[:i+1]) for i in range(len(t)))
    assert abs(s-online)<1e-13
    for a in ['', '0','1']:
        assert abs(mass[z,a,2]-(mass[z,a,0]+mass[z,a,1])/2)<1e-13
assert all(abs(sum(r[i] for r in table.values())-1)<1e-12 for i in range(3))
tvs=[sum(abs(r[i]-r[2]) for r in table.values())/2 for i in (0,1)]
win=sum(r[2] for (z,t),r in table.items() if abs(2*t.count('1')-len(t))==4)
assert all(abs(x-.46651541303104)<1e-10 for x in tvs)
assert abs(win-.94606467333272)<1e-10
print('online witness',len(table),'joint atoms, TV',*tvs,'success',win)
