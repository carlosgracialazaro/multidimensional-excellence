from exact import *
import numpy as np,pandas as pd,unicodedata as ud
from pathlib import Path
src=Path('../data')
def csvdata(name):return pd.read_csv(src/(name+'.csv'))
def integral(x,y):
    # independent survival integral over merged breakpoints
    t=np.unique(np.r_[0,x,y,1])
    return np.diff(t)@((len(x)-np.searchsorted(sorted(x),t[:-1],'right'))*(len(y)-np.searchsorted(sorted(y),t[:-1],'right')))/(len(x)*len(y))
@lru_cache(None)
def stats(ns):
    # rank-null moments by filtration on threshold rectangles
    t=np.unique(np.r_[0,np.concatenate([np.arange(1,n+1)/n for n in ns])])
    h=np.diff(t);v=(t[1:]+t[:-1])/2
    P=np.ones(len(v));Q=np.ones((len(v),len(v)))
    for n in ns:
        p=1-np.floor(v*n)/n
        P*=1-p/2
        Q*=1-np.maximum.outer(p,p)/2-np.minimum.outer(p,p)/4
    return 2*(1-h@P),2*np.sqrt(h@Q@h-(h@P)**2)
def S(z):
    t=np.unique(np.r_[0,z,1])
    return np.diff(t)@(2*(1-.5**(len(z)-np.searchsorted(sorted(z),t[:-1],'right'))))
edges=csvdata('edges')
old=csvdata('scores').set_index('id')
links=csvdata('decomposition').set_index(['year','sex','pair'])
summary=csvdata('summary').set_index(['year','sex'])
scores=[];pairs=[];gaps=[]
for (year,sex),g in sorted(read().items()):
    ids=edges[(edges.year==year)&(edges.gender==sex)]
    lut={(v.event,v.rank):v.id for v in ids.itertuples()}
    assert len(set(k[0] for k in g))==len(set(''.join(x for x in ud.normalize('NFKD',k[0].casefold()) if x.isalnum()) for k in g))==len(g)==ids.id.nunique()
    ranks={j:sorted(u[j] for u in g.values() if j in u) for j in E}
    N={j:len(v) for j,v in ranks.items()}
    for j,v in ranks.items():
        assert min(v)==1 and len(v)==len(set(v))
        for slot in sorted(set(range(1,max(v)+1))-set(v)):gaps.append([year,sex,j,slot])
    d=Counter(map(len,g.values()))
    c=summary.loc[year,sex]
    assert list(c[E])+list(c[['n','d1','d2','d3']])==list(N.values())+[len(g),d[1],d[2],d[3]]
    X={}
    for k,u in g.items():
        uid,={lut[j,m] for j,m in u.items()}
        X[k]={j:(N[j]-ranks[j].index(m))/N[j] for j,m in u.items()}
        obs=S(list(X[k].values()))
        mu,sd=stats(tuple(sorted(N[j] for j in u)))
        vals=[obs,mu,sd,(obs-mu)/sd]
        scores.append([uid,*vals])
    for j,k in combinations(E,2):
        pair=j+'-'+k
        I=[u for u in X.values() if j in u and k in u];o=len(I)
        H=H0=HI=0
        if o:
            x,y=map(np.array,zip(*[(u[j],u[k]) for u in I]))
            H=sum((x+y-abs(x-y))/2)
            H0=o*integral(*[np.arange(1,n+1)/n for n in (N[j],N[k])])
            HI=o*integral(x,y)
        pairs.append([year,sex,pair,o,H,H0,HI,HI-H0,H-HI])
sc=pd.DataFrame(scores,columns='id S mu sd Z'.split()).set_index('id').sort_index()
p=pd.DataFrame(pairs,columns='year sex pair O H E_H H_shared selection alignment'.split()).set_index(['year','sex','pair']).sort_index()
for a,b in [(sc,old),(p,links)]:
    error=(a-b[a.columns]).abs()
    assert not error.isna().any().any() and error.max().max()<1e-10
    print('max errors',error.max().to_dict())
print(sc.groupby(old.sex).mean(),sc.sd.min(),sc.sd.max())
print(p.groupby('pair').sum().round(5));print((p.O>=2).sum())
pd.DataFrame(gaps,columns=['year','sex','event','rank']).to_csv('gaps.csv',index=False)
q=p.reset_index();q=q[~q.apply(lambda r:(r.year,r.sex) in {(v[0],v[1]) for v in gaps},axis=1)]
print(q.O.sum(),q[q.pair=='RR-TT'].O.sum(),q[q.pair=='RR-CX'].sum(numeric_only=True))
print(p.xs('RR-CX',level='pair').groupby('sex').sum())
ex=pd.read_csv('exact.csv')
out=[]
for drop,name in [('none','links'),('TT','core'),('RR','without_RR')]:
    a=ex[ex['drop']==drop].merge(csvdata(name),on=['year','sex','pair'],validate='one_to_one')
    assert (a.O==a.observed).all()
    for pair,g in a.groupby('pair'):
        out.append([drop,pair,g.O.sum(),g.expectation.sum(),g.E_O.sum(),np.sqrt((g.sd_O**2).sum()/1999) if 'sd_O' in g else None])
    gg=[sum(len(u.keys()-{drop})>=1 for g in read().values() for u in g.values()),sum(len(u.keys()-{drop})>=2 for g in read().values() for u in g.values())]
    print(drop,gg)
r=pd.DataFrame(out,columns='drop pair O exact MC MCSE'.split())
r['difference']=r.MC-r.exact
print(r.round(5).to_string(index=False))
r.to_csv('comparison.csv',index=False)
