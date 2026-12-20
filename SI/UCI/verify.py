from nulls import *
from itertools import permutations
# Enumerate all simple labelled matrices for small margins.
for d in ([2,2,1,1,1],[3,2,1,1,1,1]):
    N=np.array([3,2,sum(d)-5])
    z=[]
    for rows in product(*[list(set(permutations([1]*k+[0]*(3-k)))) for k in d]):
        X=np.array(rows)
        if np.array_equal(X.sum(0),N):z.append((X.T@X)[np.triu_indices(3,1)])
    T,_=topology(N,np.array(d),np.random.default_rng(99))
    print(len(z),np.mean(z,0),T.mean(0))
    assert np.max(abs(np.mean(z,0)-T.mean(0)))<.06
s=pd.read_csv('data/summary.csv')
b=pd.read_csv('data/decomposition.csv')
a=pd.read_csv('data/edges.csv')
assert len(a)==6171 and a.id.nunique()==5602
assert (s.d1+2*s.d2+3*s.d3==s[E].sum(1)).all()
assert np.allclose(b.groupby(['year','sex']).E_O.sum(),s.d2+3*s.d3)
assert np.allclose(b.groupby(['year','sex']).O.sum(),s.d2+3*s.d3)
r=np.load('data/draws.npz')['draws']
assert np.allclose(r[:,:,0,:].sum(2),(s.d2+3*s.d3).values[:,None])
print('max aggregate MC SE for topology',np.sqrt((b.sd_O**2).groupby(b.pair).sum()/B).max())
print(pd.read_csv('data/core.csv').groupby('pair')[['O','E_O']].sum())
# Mean and variance from independent marginal order-statistic identities for degree one.
for n in np.unique(s[E].values):
    assert np.allclose(moments((n,)),[(n+1)/(2*n),np.sqrt((1-1/n**2)/12)])
print('OK')
