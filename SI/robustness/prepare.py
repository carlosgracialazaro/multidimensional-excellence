"""Optional rebuild from the audited S1--S3 working directories."""
import pandas as pd,numpy as np,sys,os
from pathlib import Path
root=Path.cwd()
os.chdir('../swim/SWIM')
sys.path.insert(0,str(Path.cwd()))
from analyse import source,E
s=source(False);s=s[s.event.isin(E)]
os.chdir(root)
c=pd.read_csv('../swim/UCI/data/edges.csv').rename(columns={'gender':'sex'})
f=pd.concat([pd.read_csv('../pilot/raw/%s.csv'%y,low_memory=False).assign(year=y) for y in (2024,2025,2026)]).rename(columns={'Gender':'sex','Fiscode':'id'}).melt(['year','sex','id'],['DHpos','SGpos','GSpos','SLpos'],var_name='event',value_name='rank').dropna()
f.event=f.event.str[:2]
out=[];ref=[]
for sport,a,file in [('Ski',f,'../pilot/summary.csv'),('Cycle',c,'../swim/UCI/data/summary.csv'),('Swim',s,'../swim/SWIM/data/summary.csv')]:
 t=pd.read_csv(file)
 if sport=='Ski':t=t.query('m==4 and omit99999==0').rename(columns={'E':'mu'})
 for (year,sex),g in a.groupby(['year','sex']):
    x=g.pivot(index='id',columns='event',values='rank').rank().sample(frac=1,random_state=year).reset_index(drop=True)
    r=(2*x).stack().astype(int).rename('rank2').reset_index()
    r.columns=['row','event','rank2']
    out.append(r.assign(sport=sport,year=year,sex=sex))
    ref.append(t.query('year==@year and sex==@sex')[['year','sex','S','mu']].assign(sport=sport))
pd.concat(out).to_csv('data/ranks.csv.gz',index=False)
pd.concat(ref).to_csv('data/reference.csv',index=False)
