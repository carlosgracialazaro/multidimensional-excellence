from extract import source
from itertools import combinations,product
import numpy as np,pandas as pd
from scipy.stats import kendalltau
ST=['FREE','BACK','BREAST','FLY']
D=[50,100,200]
E=[f'{s}_{d}' for s in ST for d in D]
B=4999
def score(x):
    return np.sort(x,axis=-1)[...,::-1]@(.5**np.arange(x.shape[-1]))
def moments(V):
    t=np.unique(np.concatenate([[0,1]]+V));h=np.diff(t)
    p=np.array([1-np.searchsorted(np.sort(v),t[:-1],side='right')/len(v) for v in V])
    P=(1-.5*p).prod(0)
    # Stable integration over ordered threshold rectangles.
    Q=np.ones((len(h),len(h)))
    for u in p:Q*=1-.5*np.maximum.outer(u,u)-.25*np.minimum.outer(u,u)
    return 2*(1-h@P),2*np.sqrt(h@Q@h-(h@P)**2)
def align(x,axis):
    # rows of x are swimmers, next axis indexes blocks, last indexes matched labels
    n,m,k=x.shape
    d=x.sum(2)
    P=np.zeros_like(x,float)
    for j in range(m):
        for v in np.unique(d[:,j]):
            ix=d[:,j]==v
            P[ix,j]=x[ix,j].mean(0)
    parts=[]
    for i,j in combinations(range(m),2):
        parts.append([i,j,int((d[:,i]*d[:,j]).sum()),int((x[:,i]*x[:,j]).sum()),(P[:,i]*P[:,j]).sum()])
    return np.array(parts)
def run():
 a=source(False)
 summary=[];overlap=[];pairs=[];perf=[];sizes=[];sensitivity=[];draws=[]
 for (y,sex),g in a.groupby(['year','sex']):
    k=[y,sex];rng=np.random.default_rng(20261220+10*y+int(sex=='M'))
    full=g.pivot(index='id',columns='event',values='w').fillna(0)
    X=full[E];X=X.loc[X.sum(axis=1)>0];x=X.to_numpy()
    b=x>0;n=len(x);d=b.sum(1);N=b.sum(0)
    for name,l in g.groupby('event'):
        sizes.append(k+[name,len(l),l.place.duplicated(keep=False).sum(),l.place.nunique()])
    S=score(x);M=np.empty((n,2))
    V=[v[v>0] for v in x.T]
    for row in np.unique(b,axis=0):
        group=(b==row).all(1);M[group]=moments([V[j] for j in np.flatnonzero(row)])
    mu,sd=M.T;Z=(S-mu)/sd
    summary.append(k+[len(full),len(g),n,d.sum(),*np.bincount(d,minlength=7)[1:],S.mean(),mu.mean(),sd.min(),sd.max(),Z.mean(),np.corrcoef(d,Z)[0,1]])
    for tag,extra in [('long',['FREE_400','FREE_800','FREE_1500']),('IM',['MEDLEY_200','MEDLEY_400']),('all',sorted(set(full)-set(E)))]:
        u=full[E+extra];s=score(u.loc[X.index].to_numpy())
        sensitivity.append(k+[tag,(u.sum(axis=1)>0).sum(),int((s>S+1e-12).sum()),kendalltau(S,s).statistic])
    for tag,X3,labels in [('stroke',b.reshape(n,4,3).transpose(0,2,1),D),('distance',b.reshape(n,4,3),ST)]:
        for i,j,allp,obs,exp in align(X3,tag):
            overlap.append(k+[tag,labels[int(i)],labels[int(j)],int(allp),int(obs),exp])
    # Each null replicates the whole network. Only pair overlaps enter performance sums.
    matched=[p for p in combinations(range(12),2)]
    obs=[];u0=[];ui=[];o=[];groups=[]
    for i,j in matched:
        ids=np.flatnonzero(b[:,i]&b[:,j]);l=len(ids)
        h=np.minimum(x[ids,i],x[ids,j]).sum()
        h0=l*np.minimum.outer(V[i],V[j]).mean()
        hi=np.minimum.outer(x[ids,i],x[ids,j]).mean()*l if l else 0
        cat='stroke' if i//3==j//3 else ('distance' if i%3==j%3 else 'neither')
        pairs.append(k+[E[i],E[j],cat,l,h,h0,hi,hi-h0,h-hi])
        obs.append(h);u0.append(h0);ui.append(hi);o.append(l);groups.append(cat)
    # Aggregated conditional alignment, permuting each event within its exact participation profile.
    parts=np.unique(b,axis=0,return_inverse=True)[1].ravel()
    for null in ['column','profile']:
        # H summed over all pairs = sum of all row minima over unordered incident pairs.
        # Constant row group of size 1 remains fixed in the profile null.
        H=np.zeros(B);mean=0
        for g0 in ([np.arange(n)] if null=='column' else [np.flatnonzero(parts==i) for i in np.unique(parts)]):
            idx=np.flatnonzero(b[g0].any(0))
            if len(idx)<2:continue
            val=x[g0][:,idx]
            for i,j in combinations(range(len(idx)),2):
                v,w=val[:,i],val[:,j]
                mean+=((v*w)>0).sum()*np.minimum.outer(v[v>0],w[w>0]).mean()
            step=250
            for r in range(0,B,step):
                nr=min(step,B-r);Xr=np.zeros((nr,*val.shape))
                for i,v in enumerate(val.T):
                    mask=v>0
                    Xr[:,mask,i]=rng.permuted(np.broadcast_to(v[mask],(nr,mask.sum())),axis=1)
                H[r:r+nr]+= (np.sort(Xr,axis=2)@np.arange(len(idx)-1,-1,-1)).sum(1)
        if null=='column':assert np.isclose(mean,sum(u0))
        assert np.isclose(sum(obs),(np.sort(x,axis=1)@np.arange(11,-1,-1)).sum())
        draws.append(H)
        perf.append(k+[null,sum(o),sum(obs),mean,(sum(obs)-mean)/sum(o),H.mean(),H.std(ddof=1),int((H>=sum(obs)-1e-9).sum()),B])
 for name,rows,cols in [('summary',summary,'n17 edges17 n edges d1 d2 d3 d4 d5 d6 S mu min_sd max_sd Z corr_dZ'),('sizes',sizes,'event N tied distinct'),('structural',overlap,'match block1 block2 eligible observed expected'),('pairs',pairs,'j k type O H H0 HI margins alignment'),('performance',perf,'null O H expected excess_per_pair MC SD exceed draws'),('sensitivity',sensitivity,'added n_extended improved tau_b')]:
    pd.DataFrame(rows,columns=['year','sex']+cols.split()).to_csv('data/'+name+'.csv',index=False)
 np.savez_compressed('data/joint.npz',H=np.array(draws))
if __name__=='__main__':run()
