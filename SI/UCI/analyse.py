from nulls import *
a=pd.read_csv("data/edges.csv")
cores=[]; summary=[]; links=[]; indiv=[]; simulations=[]; profiles=[]
for (year,sex),g in a.groupby(['year','gender']):
    rng=np.random.default_rng(20261220+year*2+int(sex=='M'))
    raw=g.pivot(index='id',columns='event',values='rank')[E]
    N=raw.count().to_numpy();assert min(N)>0
    gaps=int((raw.max()>N).sum())
    x=(1-(raw.rank()-1)/N).fillna(0).to_numpy()
    d=(x>0).sum(1); assert d.max()<=3
    S=score(x)
    mu,sd=np.array([moments(tuple(sorted(N[row>0]))) for row in x]).T
    Z=(S-mu)/sd
    for uid,u,v,w,z in zip(raw.index,S,mu,sd,Z):indiv.append([year,sex,uid,u,v,w,z])
    core=x[:,[0,2,3,4]]; dc=(core>0).sum(1)
    ix=[0,2,3,4]
    tc,_=topology(N[ix],dc[dc>0],np.random.default_rng(90000+2*year+int(sex=='M')))
    for p,(i,j) in enumerate(combinations(ix,2)):
        cores.append([year,sex,E[i]+'-'+E[j],int(((x[:,i]>0)&(x[:,j]>0)).sum()),tc[:,p].mean(),tc[:,p].std(ddof=1)])
    t,rate=topology(N,d,rng)
    # Joint permutations. Each matrix preserves every column and its support.
    y=np.zeros((B,*x.shape))
    for j in range(5):
        ix=x[:,j]>0
        y[:,ix,j]=rng.permuted(np.broadcast_to(x[ix,j],(B,N[j])),axis=1)
    obs=[]; exp=[]; sims=[]
    for p,(i,j) in enumerate(pairs):
        ix=(x[:,i]*x[:,j]>0); o=ix.sum()
        m=np.minimum(x[ix,i],x[ix,j]).sum()
        b=np.minimum.outer(x[x[:,i]>0,i],x[x[:,j]>0,j]).mean()*o
        rep=np.minimum(y[:,ix,i],y[:,ix,j]).sum(1)
        rho=spearmanr(x[ix,i],x[ix,j]).statistic if o>=3 else np.nan
        links.append([year,sex,E[i]+'-'+E[j],o,t[:,p].mean(),t[:,p].std(ddof=1),m,b,rep.std(ddof=1),rho])
        obs.append(o);exp.append(b);sims.append(rep)
    simulations.append(np.stack([t,np.array(sims).T],axis=1))
    assert sum(obs)==sum(d*(d-1)//2)
    summary.append([year,sex,*N,len(x),sum(d==1),sum(d==2),sum(d==3),sum(dc>0),sum(dc>=2),gaps,S.mean(),mu.mean(),sd.min(),sd.max(),Z.mean(),rate])
pd.DataFrame(summary,columns=['year','sex',*E,'n','d1','d2','d3','core_n','core_multi','gaps','S','mu','sd_min','sd_max','Z','accept']).to_csv('data/summary.csv',index=False)
pd.DataFrame(links,columns='year sex pair O E_O sd_O H E_H sd_H rho'.split()).to_csv('data/links.csv',index=False)
pd.DataFrame(indiv,columns='year sex id S mu sd Z'.split()).to_csv('data/scores.csv',index=False)
pd.DataFrame(cores,columns='year sex pair O E_O sd_O'.split()).to_csv('data/core.csv',index=False)
np.savez_compressed('data/draws.npz',draws=np.array(simulations))
