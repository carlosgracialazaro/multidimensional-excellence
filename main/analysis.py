"""Reproducible synthetic demonstration; no real athlete data.
Run: python analysis.py [rankings.csv]
CSV columns: athlete,discipline,rank; one complete stratum, unique ranks 1..N.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, rankdata

ROOT=Path(__file__).resolve().parent
FIG=ROOT/'figures'; FIG.mkdir(exist_ok=True)
rng=np.random.default_rng(20261219)
alpha=.5; gamma=4.; eta=0.
def rank_weights(R, gamma=gamma, eta=eta):
    N=np.count_nonzero(R,axis=0)
    return np.where(R>0,(1-(np.maximum(R,1)-1)/N)**(gamma*N**eta),0.)
def score(W, alpha=alpha):
    return np.sort(W,axis=1)[:,::-1] @ (alpha**np.arange(W.shape[1]))
def exact_mean(W, B, alpha=alpha):
    # Integrate stepwise over all marginal support points, incl. zero and one.
    t=np.unique(np.r_[0.,W.ravel(),1.])
    mid=(t[:-1]+t[1:])/2
    P=np.column_stack([(W[B[:,j],j][:,None]>mid).mean(axis=0) for j in range(B.shape[1])])
    patterns, inverse=np.unique(B,axis=0,return_inverse=True)
    F=np.array([np.dot(np.diff(t),(1-np.prod(1-(1-alpha)*P[:,mask],axis=1))/(1-alpha)) for mask in patterns])
    return F[inverse]
def corr_matrix(R,B):
    m=B.shape[1]; C=np.eye(m)
    for j in range(m):
        for k in range(j+1,m):
            sel=B[:,j]&B[:,k]
            C[j,k]=C[k,j]=spearmanr(R[sel,j],R[sel,k]).statistic if sel.sum()>=5 else np.nan
    return C
def trade(rows,steps):
    for _ in range(steps):
        i,j=rng.integers(len(rows),size=2)
        if i==j: continue
        a,b=rows[i],rows[j]; only_a=a-b; only_b=b-a
        if not only_a or not only_b: continue
        pool=sorted(only_a|only_b); rng.shuffle(pool)
        common=a&b; n=len(only_a)
        rows[i]=common|set(pool[:n]); rows[j]=common|set(pool[n:])
def incidence(rows,m):
    X=np.zeros((len(rows),m),dtype=np.int64)
    for i,cols in enumerate(rows): X[i,list(cols)]=1
    return X
def synth():
    n,m=600,12
    block=rng.integers(3,size=n)
    degree=rng.choice([1,2,3,4,5],n,p=[.24,.27,.25,.16,.08])
    R=np.zeros((n,m),int)
    for i in range(n):
        p=np.where(np.arange(m)//4==block[i],7.,1.); p/=p.sum()
        R[i,rng.choice(m,degree[i],replace=False,p=p)]=1
    B=R>0; latent=rng.normal(size=(n,3))
    for j in range(m):
        ids=np.flatnonzero(B[:,j])
        ability=latent[ids,j//4]+.6*rng.normal(size=len(ids))
        R[ids[np.argsort(-ability)],j]=np.arange(1,len(ids)+1)
    return R, [f'D{j+1}' for j in range(m)]
def import_csv(path):
    d=pd.read_csv(path)
    if d.duplicated(['athlete','discipline']).any(): raise ValueError('Duplicate edge')
    R=d.pivot(index='athlete',columns='discipline',values='rank').fillna(0)
    if np.any(R.values<0) or np.any(R.values%1): raise ValueError('Ranks must be positive integers')
    R=R.astype(int)
    for j in R:
        ranks=np.sort(R[j][R[j]>0])
        if not np.array_equal(ranks,np.arange(1,len(ranks)+1)): raise ValueError('Incomplete ranking or ties: '+str(j))
    return R.values, list(R.columns)
def main():
    demo=len(sys.argv)==1
    R,labels=synth() if demo else import_csv(sys.argv[1])
    B=R>0; X=B.astype(int); n,m=B.shape; deg=X.sum(1); N=X.sum(0)
    W=rank_weights(R); S=score(W); E=exact_mean(W,B)
    assert np.all(S<2) and np.all(S>=W.max(1)-1e-12)
    C=X.T@X; rows=[set(np.flatnonzero(row)) for row in B]
    trade(rows,10000)
    overlaps=[]
    for b in range(199):
        trade(rows,2500)
        A=incidence(rows,m)
        assert np.array_equal(A.sum(0),N) and np.array_equal(A.sum(1),deg)
        overlaps.append(A.T@A)
    overlaps=np.asarray(overlaps); sd=overlaps.std(0,ddof=1)
    topo=np.divide(C-overlaps.mean(0),sd,out=np.zeros_like(C,dtype=float),where=sd>0)
    upper=np.triu_indices(m,1)
    corr=corr_matrix(R,B)
    null=[]; null_corr=[]
    for b in range(499):
        Rb=R.copy()
        for j in range(m): Rb[B[:,j],j]=rng.permutation(R[B[:,j],j])
        null.append(score(rank_weights(Rb)))
        null_corr.append(np.nanmean(corr_matrix(Rb,B)[upper]))
    null=np.asarray(null); null_corr=np.asarray(null_corr)
    print('n,m,edges,Nmin,Nmax',n,m,int(X.sum()),int(N.min()),int(N.max()))
    print('degree distribution',np.unique(deg,return_counts=True))
    print('exact mean versus MC RMSE',np.sqrt(np.mean((E-null.mean(0))**2)))
    print('S observed mean, exact null mean',S.mean(),E.mean())
    print('mean pairwise correlation, shuffled',np.nanmean(corr[upper]),np.nanmean(null_corr))
    if demo:
        within=(np.arange(m)[:,None]//4==np.arange(m)[None,:]//4)[upper]
        print('within/between overlap z',topo[upper][within].mean(),topo[upper][~within].mean())
        print('within/between correlation',np.nanmean(corr[upper][within]),np.nanmean(corr[upper][~within]))
    for d in np.unique(deg):
        mask=deg==d
        print('d,n,obs,null',d,mask.sum(),S[mask].mean(),E[mask].mean())
    # Plot 1 -- exact response curves and independent homogeneous null.
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(5,2.4),layout='constrained')
    r=np.arange(1,101)
    for N0 in [100,1000,10000]:
        ax[0].plot(r,(1-(r-1)/N0)**4,label=f'N={N0:,}')
        ax[0].plot(r,(1-(r-1)/N0)**(.04*N0),ls='--',color=ax[0].lines[-1].get_color())
    ax[0].set(xlabel='Absolute rank',ylabel='Transformed score',title='(a) Local scores')
    ax[0].legend(fontsize=7,frameon=False)
    from scipy.special import betaln
    ds=np.arange(1,13)
    for g in [1,4,16]:
        vals=[sum(alpha**k*np.exp(betaln(d-k+g,k+1)-betaln(d-k,k+1)) for k in range(d)) for d in ds]
        ax[1].plot(ds,vals,'o-',ms=2,label=rf'$\gamma={g}$')
    ax[1].set(xlabel='Number of rankings',ylabel='Expected index',title='(b) Independent ranks')
    ax[1].legend(fontsize=7,frameon=False)
    fig.savefig(FIG/'formalism.pdf'); plt.close(fig)
    # Plot 2 -- observed topology, rank correlation, degree-stratified score.
    fig,ax=plt.subplots(1,2,figsize=(5,2.55),layout='constrained')
    lim=max(1,np.max(np.abs(topo)))
    im=ax[0].imshow(topo,cmap='RdBu_r',vmin=-lim,vmax=lim)
    fig.colorbar(im,ax=ax[0],shrink=.75,label='Overlap z')
    im=ax[1].imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1)
    fig.colorbar(im,ax=ax[1],shrink=.75,label='Spearman correlation')
    for a,title in zip(ax,['(a) Overlap','(b) Concordance']):
        a.set(title=title,xticks=range(m),yticks=range(m),xticklabels=labels,yticklabels=labels)
        a.tick_params(axis='x',rotation=90,labelsize=6); a.tick_params(axis='y',labelsize=6)
    fig.savefig(FIG/'networks.pdf'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(4.8,2.6),layout='constrained')
    ds=np.unique(deg)
    ax.plot(ds,[S[deg==d].mean() for d in ds],'o-',label='Synthetic observation')
    ax.plot(ds,[E[deg==d].mean() for d in ds],'s--',label='Exact rank-null expectation')
    ax.set(xlabel='Number of ranked disciplines',ylabel='Mean index',xticks=ds)
    ax.legend(frameon=False)
    fig.savefig(FIG/'nullscores.pdf'); plt.close(fig)
    if demo:
        ii,jj=np.where(B)
        pd.DataFrame({'athlete':[f'A{i+1}' for i in ii],'discipline':[labels[j] for j in jj],'rank':R[ii,jj]}).to_csv(ROOT/'synthetic_rankings.csv',index=False)
if __name__=='__main__': main()
