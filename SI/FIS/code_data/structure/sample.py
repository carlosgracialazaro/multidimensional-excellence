import pandas as pd, numpy as np,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
events=['DH','SG','GS','SL']
pairs=['-'.join(z) for z in combinations(events,2)]
def run(item):
 s,((year,sex),g)=item
 full=int(g.loc[g['mask']==15,'n'].sum())
 a=g[g['mask']!=15]
 rows=np.repeat(a['mask'],a.n)
 n=len(rows)
 text=''.join(f'{n} 4 {901000+32*s+h} '+' '.join(map(str,rows))+'\n' for h in range(16))
 v=np.fromstring(subprocess.check_output([exe],input=text.encode()),sep=' ',dtype=int).reshape(16,1000,6)+full
 assert np.all(v.sum(2)==sum(x.bit_count()*(x.bit_count()-1)//2 for x in rows)+6*full)
 return year,sex,v
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as t:
  exe=t+'/curve'
  subprocess.run(['g++','-std=c++17','-O3','curve.cpp','-o',exe],check=True)
  a=pd.read_csv('data/patterns.csv');res=[];traces={}
  with ThreadPoolExecutor(4) as pool:
   for y,s,v in pool.map(run,enumerate(a.groupby(['year','sex']))):
    traces[str(y)+s]=v.astype('int16')
    for p,x in zip(pairs,v.transpose(2,0,1)):
     m=x.mean(1);w=x.var(1,ddof=1).mean();b=m.var(ddof=1);u=x-m[:,None]
     res.append([y,s,p,x.mean(),x.std(ddof=1),np.sqrt(b/16),np.sqrt(.999+b/w),(u[:,1:]*u[:,:-1]).sum()/(u*u).sum()])
    print(y,s,flush=True)
 np.savez_compressed('data/trades.npz',**traces)
 pd.DataFrame(res,columns='year sex pair mc_mean mc_sd mcse Rhat lag1'.split()).to_csv('data/curve.csv',index=False)
