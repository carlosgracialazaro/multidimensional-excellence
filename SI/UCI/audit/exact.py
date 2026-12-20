"""Count labelled binary matrices by peeling off columns. Python stdlib only."""
from math import comb
from functools import lru_cache
from itertools import combinations
from collections import Counter,defaultdict
import csv
E=['RR','TT','CX','XC','IP']
def read():
    import os
    if 'KORF_TEMP_INPUT' not in os.environ:return from_edges()
    out=defaultdict(lambda:defaultdict(dict))
    for line in open(os.environ['KORF_TEMP_INPUT'],encoding='utf8'):
        import re
        line=re.sub(r'\\x([0-9A-Fa-f]{2})',lambda m:bytes([int(m[1],16)]).decode("cp1252"),line)
        r=line.strip().split(';')
        assert len(r)==18
        j={'Individual Road Race':'RR','Individual Time Trial':'TT','Individual':'CX','Cross-country Olympic':'XC','Individual Pursuit':'IP'}[r[1]]
        u=out[int(r[6]),r[14]][r[9],r[12],r[15]]
        assert j not in u
        u[j]=int(r[8])
    return out
def from_edges():
    out=defaultdict(lambda:defaultdict(dict))
    from pathlib import Path
    with (Path(__file__).resolve().parents[1]/'data'/'edges.csv').open() as f:
        for r in csv.DictReader(f):
            u=out[int(r['year']),r['gender']][r['id']]
            assert r['event'] not in u
            u[r['event']]=int(r['rank'])
    return out
@lru_cache(None)
def C(cols,b,c):
    # b rows need 2 more ones, c rows need 3, a rows need 1
    a=sum(cols)-2*b-3*c
    if min(a,b,c)<0 or (cols and cols[0]>a+b+c):return 0
    if not cols:return 1
    if len(cols)<3 and c:return 0
    if len(cols)==1:return int(b==0)
    if len(cols)==2:return comb(a,cols[0]-b) if 0<=cols[0]-b<=a else 0
    n=cols[0]
    z=0
    for k in ([c] if len(cols)==3 else range(min(c,n)+1)):
        for l in range(max(0,n-k-a),min(b,n-k)+1):
            z+=comb(c,k)*comb(b,l)*comb(a,n-k-l)*C(cols[1:],b-l+k,c-k)
    return z
def count(N,b,c,remove=()):
    return C(tuple(sorted([n-(j in remove) for j,n in N.items()],reverse=True)),b,c)
def run():
    with open('exact.csv','w') as f:
        wr=csv.writer(f);wr.writerow(['year','sex','drop','pair','observed','expectation'])
        for (y,s),g in sorted(read().items()):
            for drop in ['none','TT','RR']:
                ev=[j for j in E if j!=drop]
                N={j:sum(j in row for row in g.values()) for j in ev}
                d=Counter(len(set(row)&set(ev)) for row in g.values())
                assert max(d)<=3
                b,c=d[2],d[3]
                den=count(N,b,c)
                total=0
                for j,k in combinations(ev,2):
                    num=b*count(N,b-1,c,[j,k])+c*sum(count(N,b,c-1,[j,k,l]) for l in ev if l not in (j,k))
                    total+=num
                    wr.writerow([y,s,drop,j+'-'+k,sum(j in r and k in r for r in g.values()),num/den])
                assert total==den*(b+3*c)
                C.cache_clear()
if __name__=='__main__':run()
