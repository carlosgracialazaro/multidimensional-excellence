from analyse import *
a=source(False)
a=a[a.event.isin(E)]
out=[]
for (year,sex),g in a.groupby(['year','sex']):
 x=g.pivot(index='id',columns='event',values='w').fillna(0).to_numpy()
 b=x>0
 for d in [2]:
    sums=0;align=0;obs=0;n=0;single=0
    for m in np.unique(b[b.sum(1)==d],axis=0):
        v=x[(b==m).all(1)][:,m];h=len(v)
        n+=h;single+=int(h==1)
        u,w=v.T
        align+=np.minimum(u,w).sum()-np.minimum.outer(u,w).sum()/h
        sums+=h*(np.maximum.outer(u,w)+.5*np.minimum.outer(u,w)).mean()
        obs+=score(v).sum()
    assert abs(obs-sums+.5*align)<1.e-10
    out.append([year,sex,n,single,obs/n,sums/n,align,obs/n-sums/n])
r=pd.DataFrame(out,columns='year sex n frozen mean_S profile_mean alignment delta'.split())
r.to_csv('data/degree2.csv',index=False)
print(r);print(r.alignment.sum(),(r.n*r.delta).sum()/r.n.sum())
