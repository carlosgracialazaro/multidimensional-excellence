from pathlib import Path
import numpy as np,pandas as pd,itertools as it,hashlib
from scipy.stats import spearmanr
D=['DH','SG','GS','SL','AC']
def moments(cols):
    # alpha=1/2. Integrate the upper triangle by expanding Q(s,t)
    t=np.unique(np.concatenate([[0.,1.]]+cols)); h=np.diff(t)
    p=np.array([1-np.searchsorted(np.sort(x),t[:-1],side='right')/len(x) for x in cols])
    A=1-.5*p; P=A.prod(0); mu=2*np.sum(h*(1-P))
    q=0.
    for flags in it.product([0,1],repeat=len(cols)):
        left=h.copy(); right=h.copy()
        for i,k in enumerate(flags):
            if k: right*=-.25*p[i]
            else: left*=A[i]
        q+=np.sum(right*(2*np.cumsum(left)-left))
    return mu,np.sqrt(max(0,4*(q-(h*P).sum()**2)))
def run():
    rows=[]; prof=[]; pairs=[]; source=[]; flags=[]; test=[]; history={}
    for year,lid in [(2024,390),(2025,412),(2026,452)]:
        path=Path(f'raw/{year}.csv'); d=pd.read_csv(path,encoding='latin1',low_memory=False)
        assert d.Listid.eq(lid).all() and d.Fiscode.is_unique and d.Fiscode.notna().all() and set(d.Gender)=={'M','W'}
        source.append([year,lid,d.Calculationdate.iloc[0],len(d),hashlib.sha256(path.read_bytes()).hexdigest()])
        for sex,b in d.groupby('Gender'):
            for j in D:
                x=b[j+'points'];r=b[j+'pos'];assert r.equals(x.rank(method='min')) or r.fillna(0).eq(x.rank(method='min').fillna(0)).all()
                flags.append([year,sex,j,x.count(),(x==999.99).sum(),(b[j+'Sta']=='*').sum(),(b[j+'Sta']=='+').sum(),(x.notna()&b[j+'Sta'].isna()).sum()])
            for cap,m in [(False,4),(False,5),(True,4),(True,5)]:
                x=b.set_index('Fiscode')[[j+'points' for j in D[:m]]]
                if cap: x=x.mask(x==999.99)
                x=x.dropna(how='all');B=x.notna().to_numpy(); N=B.sum(0);deg=B.sum(1)
                if not cap and m==4: history[year,sex]=x.notna()
                W=(1-(x.rank()-1)/N).fillna(0).to_numpy()
                S=np.sort(W)[:,::-1]@(.5**np.arange(m))
                key=[year,sex,m,int(cap)]; cols=[W[B[:,j],j] for j in range(m)]
                mask,idx=np.unique(B,axis=0,return_inverse=True); idx=idx.ravel()
                Z=np.zeros(len(S)); E=Z.copy(); SD=Z.copy()
                for k,pat in enumerate(mask):
                    sub=idx==k; js=np.where(pat)[0];mu,sd=moments([cols[j] for j in js])
                    E[sub]=mu;SD[sub]=sd;Z[sub]=(S[sub]-mu)/sd if sd else np.nan
                    prof.append(key+['+'.join(D[j] for j in js),sub.sum(),mu,sd,S[sub].mean(),Z[sub].mean()])
                rows.append(key+[len(b),len(x),B.sum(),*list(N),*([0]*(5-m)),*np.bincount(deg,minlength=6)[1:],S.mean(),E.mean(),SD.min(),SD.max(),Z.mean(),np.corrcoef(deg,Z)[0,1]])
                if m==5:continue
                ij=list(it.combinations(range(4),2)); inout=np.array([.5,-.25,-.25,-.25,-.25,.5]); ex=[];common=[]
                for j,k in ij:
                    sel=B[:,j]&B[:,k]; common.append(np.flatnonzero(sel))
                    a,c=cols[j],cols[k];c=np.sort(c);u=np.searchsorted(c,a)
                    null=((np.r_[0.,np.cumsum(c)][u]+(len(c)-u)*a)/len(c)).mean()
                    obs=np.minimum(W[sel,j],W[sel,k]).mean()
                    ex.append(obs-null);pairs.append(key+[D[j],D[k],sel.sum(),spearmanr(W[sel,j],W[sel,k]).statistic,obs,null,obs-null])
                delta=inout@ex
                if cap:continue
                rng=np.random.default_rng(20261219+lid+(sex=='W')*1000); sims=[]
                for _ in range(1999):
                    V=np.zeros_like(W)
                    for j in range(4):V[B[:,j],j]=rng.permutation(cols[j])
                    z=[np.minimum(V[s,j],V[s,k]).mean() for s,(j,k) in zip(common,ij)]
                    sims.append(delta+inout@(np.array(z)-np.array([row[-3] for row in pairs[-6:]])))
                test.append([year,sex,delta,np.mean(sims),np.std(sims,ddof=1),(1+np.sum(np.array(sims)>=delta))/2000])
    for name,data,head in [('sources',source,'year listid calculated rows sha256'),('flags',flags,'year sex event ranked at99999 star plus blank'),('summary',rows,'year sex m omit99999 registry n edges DH SG GS SL AC d1 d2 d3 d4 d5 S E minSD maxSD Z corrDegreeZ'),('profiles',prof,'year sex m omit99999 profile n mu sigma meanS meanZ'),('pairs',pairs,'year sex m omit99999 j k overlap rho obs null excess'),('contrast',test,'year sex delta nullmean nullsd pUpper')]:
        pd.DataFrame(data,columns=head.split()).to_csv(name+'.csv',index=False)
    long=[]
    for sex in ['M','W']:
        a,b,c=[history[y,sex] for y in range(2024,2027)]
        eligible=(~a.reindex(b.index,fill_value=False))&(~b)
        appear=c.reindex(b.index,fill_value=False)&eligible
        for j in range(4):long.append([sex,D[j],eligible.iloc[:,j].sum(),appear.iloc[:,j].sum()])
    pd.DataFrame(long,columns=['sex','event','atRisk2025','appearance2026']).to_csv('entries.csv',index=False)
if __name__=='__main__':run()
