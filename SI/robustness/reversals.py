"""Run from robustness/ after run.py. Recreates the summaries for S4.5."""
import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from run import codes, data, key
G=pd.read_csv('data/grid.csv').set_index(key+['alpha','gamma','eta'])
D=pd.read_csv('data/dominance.csv').set_index(key+['min_degree'])
def coverage(A,B):
    # Vectorized injective matching of paired rows, padded with sentinels.
    free=A[:,:,0]<10**8
    feasible=np.ones(len(A),dtype=bool)
    for z in B.transpose(1,0,2):
        valid=(A[:,:,0]<=z[:,None,0])&(A[:,:,1]<=z[:,None,1])&free
        ok=valid.any(1)
        feasible &= ok|(z[:,0]==10**8)
        pick=np.where(valid,A[:,:,1],-1).argmax(1)
        free[np.arange(len(A)),pick]=False
    return feasible
summary=[];curves=[];cross=[]
for k,g in data.groupby(key):
    r=g.pivot(index='row',columns='event',values='rank2').fillna(0).to_numpy(int)
    N=(r>0).sum(0);d=(r>0).sum(1)
    rows=codes(r,N)
    p=np.full((len(r),max(d),2),10**8,dtype=int)
    for i,v in enumerate(rows):p[i,:len(v)]=v
    s=np.flatnonzero(d==1);a,b=np.triu_indices(len(s),1)
    i,j=s[a],s[b];same=r[i].argmax(1)==r[j].argmax(1)
    comp=coverage(p[i],p[j])|coverage(p[j],p[i])
    assert comp[same].all()
    allp,allc=D.loc[k+(1,),['pairs','comparable']]
    mp,mc=D.loc[k+(2,),['pairs','comparable']]
    for name,n,c in [('same',same.sum(),same.sum()),('different',(~same).sum(),comp[~same].sum()),('mixed',allp-mp-len(i),allc-mc-comp.sum()),('both_multi',mp,mc)]:
        cross.append([*k,name,n,c])
    if k[0]!='Swim':continue
    i,j=np.triu_indices(len(d),1)
    comp=coverage(p[i],p[j])|coverage(p[j],p[i])
    assert comp.sum()==allc
    lo=np.minimum(d[i],d[j]);hi=np.maximum(d[i],d[j])
    groups={'both_single':hi==1,'mixed':(lo==1)&(hi>1),'both_multi':lo>1}
    x=np.where(r>0,(2*N+2-r)/(2*N),0)
    def score(alpha,gamma,eta,scale):
        w=x**(gamma*(N/scale)**eta)
        return np.log(np.sort(w)[:,::-1]@(alpha**np.arange(len(N)))).round(12)
    base=score(.5,1,0,1000)
    geom=np.exp(np.log(N).mean())
    for name,alpha,gamma,eta,scale in [('fixed',.5,1,e,1000) for e in np.arange(5)/4]+[('centred',.5,1,e,geom) for e in np.arange(5)/4]+[('grid_min',.15,.25,1,1000)]:
        z=score(alpha,gamma,eta,scale)
        tau=kendalltau(base,z).statistic
        if name!='centred':assert abs(tau-G.loc[k+(alpha,gamma,eta),'tau'])<1e-10
        sign=np.sign(base[i]-base[j])*np.sign(z[i]-z[j])
        assert not ((sign<0)&comp).any()
        curves.append([*k,name,alpha,gamma,eta,scale,tau])
        for group,v in groups.items():
            summary.append([*k,name,eta,group,int(v.sum()),int(comp[v].sum()),int((sign[v]<0).sum()),int((sign[v]==0).sum())])
def save(rows,cols,name):
    f=pd.DataFrame(rows,columns=key+cols.split())
    f.to_csv('data/'+name+'.csv',index=False)
    return f
q=save(cross,'group pairs comparable','pair_types')
v=save(curves,'setting alpha gamma eta Nstar tau','swim_scale')
t=save(summary,'setting eta group pairs comparable reversed tied_either','swim_reversals')
a=q.groupby(['sport','group'])[['pairs','comparable']].sum()
print(a.assign(percent=100*a.comparable/a.pairs))
print(v.groupby(['setting','eta']).tau.median())
print(v.query('setting=="centred" and eta==1').Nstar)
c=t[t.eta==1].groupby(['setting','group'])[['pairs','comparable','reversed','tied_either']].sum()
print(c.assign(percent=100*c.reversed/c.pairs).to_string())
print(c.groupby(level=0).sum())
