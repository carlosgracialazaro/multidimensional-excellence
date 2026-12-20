"""Integrated shared-excellence projection, Eq. (L_jk), for complete untied ranks."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from analysis import import_csv, rank_weights

def main():
    root=Path(__file__).parent
    path=sys.argv[1] if len(sys.argv)>1 else root/'synthetic_rankings.csv'
    R,labels=import_csv(path)
    W=rank_weights(R); B=R>0; pairs=[]
    for j in range(len(labels)):
        for k in range(j+1,len(labels)):
            common=B[:,j]&B[:,k]; n=common.sum()
            if not n: continue
            marginal_j=W[B[:,j],j]; marginal_k=W[B[:,k],k]
            # E min(X,Y) = integral of survival_j(t)*survival_k(t).
            t=np.unique(np.r_[0.,marginal_j,marginal_k,1.])
            mid=(t[1:]+t[:-1])/2
            expected=np.diff(t) @ ((marginal_j[:,None]>mid).mean(0)*(marginal_k[:,None]>mid).mean(0))
            observed=np.minimum(W[common,j],W[common,k]).mean()
            pairs.append((labels[j],labels[k],n,observed,expected,observed-expected))
    df=pd.DataFrame(pairs,columns=['discipline_j','discipline_k','overlap','observed_mean_min','null_mean_min','excess_per_shared_participant'])
    df.to_csv(root/'excellence_projection.csv',index=False)
    if len(sys.argv)==1:
        groups={f'D{i+1}':i//4 for i in range(12)}
        same=df.discipline_j.map(groups)==df.discipline_k.map(groups)
        print(df.groupby(same)['excess_per_shared_participant'].mean())
if __name__=='__main__': main()
