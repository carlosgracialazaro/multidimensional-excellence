from exact import *
from itertools import product
for m,d in [(3,[1,1,2,2]),(4,[1,2,3,2]),(5,[1,1,2,3,3])]:
    b=d.count(2); c=d.count(3);ev=range(m)
    freq=Counter();ov=Counter()
    for rows in product(*(combinations(ev,k) for k in d)):
        n=tuple(sum(j in r for r in rows) for j in ev)
        freq[n]+=1
        for r in rows:
            for j,k in combinations(r,2):ov[n,j,k]+=1
    for n,z in freq.items():
        N=dict(enumerate(n))
        assert count(N,b,c)==z
        for j,k in combinations(ev,2):
            assert b*count(N,b-1,c,[j,k])+c*sum(count(N,b,c-1,[j,k,l]) for l in ev if l not in (j,k))==ov[n,j,k]
    print(m,len(freq),sum(freq.values()))
