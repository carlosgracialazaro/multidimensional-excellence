"""Descriptive decomposition with margins conditioned on membership in each pair."""
import pandas as pd,numpy as np
a=pd.read_csv('data/edges.csv')
b=pd.read_csv('data/links.csv')
c=pd.read_csv('data/summary.csv')
s=pd.read_csv('data/scores.csv')
a['w']=a.groupby(['year','gender','event'])['rank'].transform(lambda x:1-(x.rank()-1)/len(x))
x=a.pivot(index=['year','gender','id'],columns='event',values='w')
def shared(r):
    i,j=r.pair.split('-')
    u=x.loc[(r.year,r.sex),[i,j]].dropna().to_numpy()
    return np.minimum.outer(*u.T).sum()/len(u) if len(u) else 0
b['H_shared']=b.apply(shared,axis=1)
b['selection']=b.H_shared-b.E_H
b['alignment']=b.H-b.H_shared
b.to_csv('data/decomposition.csv',index=False)
assert np.allclose(b.selection+b.alignment,b.H-b.E_H)
assert np.allclose(s.set_index(['year','sex','id']).S.sort_index(),x.apply(lambda r:sum(.5**k*v for k,v in enumerate(sorted(r.dropna(),reverse=True))),axis=1))
p=b.groupby('pair')[['O','E_O','H','E_H','selection','alignment']].sum()
print(p.round(3))
print('O>=2', (b.O>=2).sum())
for ix in [c,c[c.gaps==0],c[c.year<=2019],c[c.sex=='F'],c[c.sex=='M']]:
    z=ix.sum(numeric_only=True);v=b.merge(ix[['year','sex']])
    print(len(ix),z.n,z.d2+z.d3,z.core_n,z.core_multi,v.O.sum(),v[v.pair=='RR-TT'].O.sum(),v[v.pair=='RR-CX'][['O','E_O','H','E_H','selection','alignment']].sum().round(3).tolist())
print(s.groupby('sex')[['S','mu','Z']].mean())
print(b[b.pair=='RR-CX'][['year','sex','O','selection','alignment']].round(2).to_string(index=False))
print(a.groupby(['year','gender','event'])['rank'].apply(lambda x:max(x)-len(x)).sum())
print(s.groupby('sex').sd.agg(['min','max']))
