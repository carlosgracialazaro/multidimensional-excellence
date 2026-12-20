from audit import *
for d in range(1,6):
    cols=[np.array([.25,.25,1.]),np.array([.1,.4,.7,1.]),np.array([.8,1.]),np.array([.1,.3,.5]),np.array([.15,.85])][:d]
    v=np.sort(np.array(list(it.product(*cols))))[:,::-1]@(.5**np.arange(d))
    np.testing.assert_allclose(moments(cols),[v.mean(),v.std()],atol=1e-12)
s=pd.read_csv('summary.csv')
assert (s.n==s[['d1','d2','d3','d4','d5']].sum(axis=1)).all()
assert (s.edges==s[D].sum(axis=1)).all()
assert (s.edges==s[['d1','d2','d3','d4','d5']].values@np.arange(1,6)).all()
assert pd.read_csv('entries.csv').appearance2026.sum()==584
print('OK')
