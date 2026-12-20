"""Run from UCI. Each row id is local to one sex-year. No pooled permutation tests."""
import numpy as np, pandas as pd
from itertools import combinations, product
from scipy.special import gammaln
from scipy.stats import spearmanr
from functools import lru_cache
E=['RR','TT','CX','XC','IP']
B=1999

pairs=list(combinations(range(5),2))
def topology(N,d,rng):
    # Draw labelled multi-event rows independently. Accept in proportion to
    # the number of singleton completions divided by the proposal mass.
    m=len(N); pairs=list(combinations(range(m),2)); h=(d==1).sum()
    assert N.sum()==d.sum()
    # Mode of prod N_j^r_j/r_j! among allocations of h singleton rows.
    mode=np.zeros(m,int)
    for _ in range(h): mode[np.argmax(N/(mode+1))]+=1
    def logw(r):return (r*np.log(N)-gammaln(1+r)).sum(-1)
    result=[]; n=0; tries=0
    while n<B:
        size=2048
        used=np.zeros((size,m),int); O=np.zeros((size,len(pairs)),int)
        for k in sorted(set(d)-{1}):
            A=np.array([[int(j in c) for j in range(m)] for c in combinations(range(m),k)])
            prob=np.exp(A@np.log(N))
            z=rng.multinomial(int((d==k).sum()),prob/prob.sum(),size)
            used+=z@A
            O+=z@np.array([A[:,i]*A[:,j] for i,j in pairs]).T
        r=N-used
        ok=(r>=0).all(1)
        ratio=logw(r[ok])-logw(mode)
        assert np.max(ratio,initial=0)<1e-8
        keep=O[ok][np.log(rng.random(ok.sum()))<ratio]
        assert (keep.sum(1)==(d*(d-1)//2).sum()).all()
        result.append(keep); n+=len(keep);tries+=size
    return np.vstack(result)[:B],n/tries

@lru_cache(None)
def moments(sizes):
    # Exact for the observed untied lists. Summation over the full product.
    v=[np.arange(1,n+1)/n for n in sizes]
    s=score(np.stack(np.meshgrid(*v,indexing='ij'),axis=-1).reshape(-1,len(v)))
    return s.mean(),s.std()
def score(x):return np.sort(x,axis=-1)[...,::-1]@(.5**np.arange(x.shape[-1]))
