"""Labelled fixed-margin counts. All combinatorics in Python integers."""
from itertools import combinations,product
from functools import lru_cache
from math import comb,sqrt
from collections import Counter
import csv
E=['DH','SG','GS','SL']
pairs=list(combinations(range(4),2))
@lru_cache(None)
def C(n,k):
 return comb(n,k) if 0<=k<=n else 0
@lru_cache(None)
def three(b,t,u,v):
 # residual degrees 1 and 2, t,u,v column sums
 a=t+u+v-2*b
 if min(a,b,t,u,v)<0 or max(t,u,v)>a+b:return 0
 return sum(C(b,l)*C(a,t-l)*C(a-t+2*l,u-b+l) for l in range(max(0,t-a),min(t,b)+1))
@lru_cache(None)
def omega(a,b,c,N):
 h,s,g,r=N
 if min(a,b,c,*N)<0 or max(N)>a+b+c or sum(N)!=a+2*b+3*c:return 0
 total=0
 for k in range(min(c,h)+1):
  for j in range(max(0,h-k-a),min(b,h-k)+1):
   i=h-j-k
   total+=C(a,i)*C(b,j)*C(c,k)*three(b-j+k,s-c+k,g-c+k,r-c+k)
 return total
def moments(freq):
 f=freq[15]
 rows=Counter()
 for u,n in freq.items():
  if u!=15:rows[u.bit_count()]+=n
 a,b,c=(rows[i] for i in [1,2,3])
 N=tuple(sum(n for u,n in freq.items() if u&(1<<i))-f for i in range(4))
 den=omega(a,b,c,N);assert den>0
 out=[];total=0
 for p in pairs:
  # First and second falling factorial numerators on residual matrix
  patterns=[p]+[p+(z,) for z in range(4) if z not in p]
  nums=[]
  for order in [1,2]:
   val=0
   for sets in product(patterns,repeat=order):
    B,D=b,c;w=1;M=list(N)
    for A in sets:
     if len(A)==2:w*=B;B-=1
     else:w*=D;D-=1
     for z in A:M[z]-=1
    if w:val+=w*omega(a,B,D,tuple(M))
   nums.append(val)
  x,y=nums
  total+=x
  out.append((den,x+f*den,y+2*f*x+f*(f-1)*den))
 assert total==den*(b+3*c)
 return out
def clear():
 for fun in [omega,three,C]:fun.cache_clear()
if __name__=='__main__':
 import sys
 sys.set_int_max_str_digits(0) if hasattr(sys,'set_int_max_str_digits') else None
 from collections import defaultdict
 d=defaultdict(Counter)
 for y,s,u,n in list(csv.reader(open('data/patterns.csv')))[1:]:d[y,s][int(u)]=int(n)
 with open('data/exact.csv','w') as fout,open('data/integers.csv','w') as ints:
  a=csv.writer(fout);a.writerow('year sex pair observed expectation sd T'.split())
  z=csv.writer(ints);z.writerow('year sex pair Omega first second_factorial'.split())
  for (year,sex),freq in d.items():
   r=moments(freq)
   for (i,j),(den,x,y) in zip(pairs,r):
    tag=[year,sex,E[i]+'-'+E[j]]
    obs=sum(n for u,n in freq.items() if u&(1<<i) and u&(1<<j))
    mu=x/den;sd=sqrt(((x+y)*den-x*x)/(den*den))
    a.writerow(tag+[obs,mu,sd,(obs-mu)/sd]);z.writerow(tag+[den,x,y])
   print(year,sex,len(str(den)),three.cache_info(),flush=True)
   clear()
