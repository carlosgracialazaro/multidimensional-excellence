import pandas as pd,numpy as np,subprocess
from scipy.stats import kendalltau
from itertools import product
from pathlib import Path
from math import ceil
from fractions import Fraction
from functools import lru_cache
import tempfile
key=['sport','year','sex']
data=pd.read_csv('data/ranks.csv.gz')
ref=pd.read_csv('data/reference.csv').set_index(key)
grid=[];bench=[];degree=[];dom=[]
def decile(z):
 k=ceil(len(z)/10);v=np.partition(z,-k)[-k]
 return (z>v).astype(float)+(z==v)*((k-(z>v).sum())/(z==v).sum())
def mu(x):
 a=np.unique(np.r_[0,x.ravel(),1]);p=np.ones(len(a)-1)
 for w in x.T:
  w=np.sort(w[w>0]);p*=.5+.5*np.searchsorted(w,a[:-1],'right')/len(w)
 return 2*np.diff(a)@(1-p)
def codes(r,N):
 # Exact order of relative scores. Check close second-coordinate values by integer powers.
 vals={(j,int(r[i,j])) for i,j in zip(*np.where(r>0))}
 frac={(j,v):Fraction(2*int(N[j])-v+2,2*int(N[j])) for j,v in vals}
 X={x:k for k,x in enumerate(sorted(set(frac.values()),reverse=True))}
 loss={a:-np.longdouble(N[a[0]])*np.log(np.longdouble(x.numerator)/x.denominator) for a,x in frac.items()}
 Y={};last=None;k=0
 for a in sorted(vals,key=loss.get):
  if last is not None:
   if loss[a]-loss[last]<1e-10:
    u=frac[last]**int(N[last[0]]);v=frac[a]**int(N[a[0]])
    assert u>=v
    k+=int(u>v)
   else:k+=1
  Y[a]=k;last=a
 return [sorted((X[frac[j,int(v)]],Y[j,int(v)]) for j,v in enumerate(row) if v) for row in r]
def count(rows,exe):
 text=str(len(rows))+'\n'+'\n'.join(str(len(row))+' '+' '.join(f'{x} {y}' for x,y in row) for row in rows)
 return [list(map(int,l.split())) for l in subprocess.check_output([exe],input=text,text=True).splitlines()]
def analyse(k,g,exe):
 r=g.pivot(index='row',columns='event',values='rank2').fillna(0).to_numpy(int)
 N=(r>0).sum(0);d=(r>0).sum(1)
 assert d.max()<32 and np.all(r.sum(0)==N*(N+1))
 x=np.where(r>0,(2*N+2-r)/(2*N),0)
 S=np.sort(x)[:,::-1]@(.5**np.arange(len(N)))
 U=np.empty(len(d))
 for b in np.unique(x>0,axis=0):U[((x>0)==b).all(1)]=mu(x[:,b])
 assert np.allclose([S.mean(),U.mean()],ref.loc[k,['S','mu']],atol=1e-10,rtol=0),k
 for v in np.unique(d):
  b=d==v;degree.append([*k,v,b.sum(),S[b].mean(),U[b].mean()])
 rows=codes(r,N)
 for l,res in enumerate(count(rows,exe)):dom.append([*k,l+1,*res])
 base=np.log(S).round(12);a=decile(base)
 def compare(z):
  t=kendalltau(base,z).statistic
  return t,np.minimum(a,decile(z)).sum()/a.sum()
 for name,z in [('Degree',d),('Peak',x.max(1)),('Sum',x.sum(1)),('Mean',x.sum(1)/d)]:
  bench.append([*k,name,*compare(np.log(z).round(12))])
 logx=np.log(x,where=x>0,out=np.full_like(x,-np.inf))
 for eta in np.arange(5)/4:
  z=np.sort(logx*(N/1000)**eta)[:,::-1]
  for gamma in 2.**np.arange(-2,5):
   scaled=np.exp((z-z[:,[0]])*gamma)
   for alpha in np.arange(20)/20:
    score=(gamma*z[:,0]+np.log((scaled*alpha**np.arange(len(N))).sum(1))).round(12)
    tau,top=compare(score)
    if (alpha,gamma,eta)==(.5,1,0):assert abs(tau-1)<1e-10 and abs(top-1)<1e-10
    grid.append([*k,alpha,gamma,eta,tau,top])
 print(k,flush=True)
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as tmp:
  exe=tmp+'/match'
  subprocess.run(['g++','-std=c++17','-O3','dominance.cpp','-o',exe],check=True)
  for k,g in data.groupby(key):analyse(k,g,exe)
 assert len(grid)==23800
 for name,rows,cols in [('grid',grid,'alpha gamma eta tau top'),('bench',bench,'metric tau top'),('degree',degree,'d n S mu'),('dominance',dom,'min_degree n pairs comparable mutual undominated')]:
  pd.DataFrame(rows,columns=key+cols.split()).to_csv('data/'+name+'.csv',index=False)
