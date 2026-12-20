from run import *
from scipy.optimize import linear_sum_assignment
import math
rng=np.random.default_rng(42)
def brute(a,b):
 if len(a)<len(b):return False
 ok=(np.array(a)[:,None,:]<=np.array(b)[None,:,:]).all(-1)
 i,j=linear_sum_assignment(~ok)
 return ok[i,j].all()
with tempfile.TemporaryDirectory() as tmp:
 exe=tmp+'/test'
 subprocess.run(['g++','-O3','-std=c++17','dominance.cpp','-o',exe],check=True)
 total=0
 for k,g in data.groupby(key):
  r=g.pivot(index='row',columns='event',values='rank2').fillna(0).to_numpy(int)
  N=(r>0).sum(0); rows=codes(r,N)
  ix=rng.choice(len(rows),min(45,len(rows)),replace=False)
  u=[rows[i] for i in ix]+[rows[ix[0]]]
  test=count(u,exe)
  mat=np.array([[brute(a,b) for b in u] for a in u])
  total+=len(u)*(len(u)-1)//2
  for l in [0,1]:
   ids=np.flatnonzero([len(a)>l for a in u]);m=mat[np.ix_(ids,ids)]
   assert test[l]==[len(m),math.comb(len(m),2),np.triu(m|m.T,1).sum(),np.triu(m&m.T,1).sum(),(~(m&~m.T).any(0)).sum()]
print(total,'sample pairs checked by independent linear assignment, including duplicate profiles')
G=pd.read_csv('data/grid.csv');B=pd.read_csv('data/bench.csv')
assert G.groupby(key).size().eq(700).all() and not G.duplicated(key+['alpha','gamma','eta']).any()
assert G.tau.between(-1,1).all() and G.top.between(0,1+1e-12).all()
assert np.allclose(G.query('alpha==0 and gamma==1 and eta==0')[['tau','top']],B.query('metric=="Peak"')[['tau','top']])
for _,g in G.query('alpha==0 and eta==0').groupby(key):assert np.allclose(g[['tau','top']],g[['tau','top']].iloc[0])
d=pd.read_csv('data/degree.csv')
assert (d.n.sum(),(d.n*d.d).sum())==(41330,102767)
assert np.allclose(d.query('d==1 and sport=="Ski"').n.sum()/33194,.10,atol=.001)
C=pd.read_csv('data/cycling.csv')
for k,g in C.groupby(['year','sex','drop']):assert np.isclose(g.observed.sum(),g.expectation.sum(),atol=1e-9,rtol=0)
print('34 strata, 23800 grid runs, peak limit, margins and pair totals OK')
