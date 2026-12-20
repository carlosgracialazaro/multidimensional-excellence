"""Rebuild anonymized pattern counts from three local FIS list exports."""
import pandas as pd,sys
from pathlib import Path
out=[]
for y in (2024,2025,2026):
 a=pd.read_csv(Path(sys.argv[1])/f'{y}.csv',low_memory=False)
 assert a.Fiscode.is_unique
 for sex,g in a.groupby('Gender'):
  masks=g[['DHpos','SGpos','GSpos','SLpos']].notna()@[1,2,4,8]
  for u,n in masks.value_counts().sort_index().items():
   if u:out.append([y,sex,u,n])
pd.DataFrame(out,columns=['year','sex','mask','n']).to_csv('data/patterns.csv',index=False)
