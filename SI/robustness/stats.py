import pandas as pd,numpy as np
G,B,D,H,C=[pd.read_csv('data/'+p+'.csv') for p in ['grid','bench','dominance','degree','cycling']]
A=G.groupby(['sport','alpha','gamma','eta'])[['tau','top']].median().reset_index()
P=D.groupby(['sport','min_degree'])[['n','pairs','comparable','mutual','undominated']].sum()
P['fraction']=P.comparable/P.pairs
T=B.groupby(['sport','metric'])[['tau','top']].median()
Y=H.assign(s=H.S*H.n,u=H.mu*H.n).groupby(['sport','d'])[['n','s','u']].sum()
Y['S']=Y.s/Y.n;Y['mu']=Y.u/Y.n
O=C.groupby(['drop','pair'])[['observed','expectation']].sum()
if __name__=='__main__':
 print(P.to_string(),T,Y[['n','S','mu']],O,sep='\n')
 print(A.groupby('sport')[['tau','top']].agg(['min','median','max']))
 for col in ['tau','top']:print(A.loc[A.groupby('sport')[col].idxmin()])
 print(A.groupby(['sport','eta'])[['tau','top']].median())
 print(B.isna().sum())
