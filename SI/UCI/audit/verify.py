from exact import read,E,combinations
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd, subprocess,io,tempfile
from pathlib import Path
def run(item):
 z,(year,sex,g,drop)=item
 ev=[x for x in E if x!=drop]
 rows=[sum(1<<j for j,u in enumerate(ev) if u in v) for v in g.values()]
 rows=[v for v in rows if v]
 pairs=['-'.join(q) for q in combinations(ev,2)]
 data=''.join(f'{len(rows)} {len(ev)} {20261220+8*z+h+528*(h//8)} '+' '.join(map(str,rows))+'\n' for h in range(32))
 y=np.loadtxt(io.BytesIO(subprocess.check_output([exe],input=data.encode()))).reshape(32,1000,-1)
 assert np.all(y.sum(2)==sum(x.bit_count()*(x.bit_count()-1)//2 for x in rows))
 return (year,sex,drop,pairs,y.astype('int16'))
def audit(label,series,e):
 w=series.var(1,ddof=1).mean();avg=series.mean(1)
 b=avg.var(ddof=1)
 centered=series-series.mean(1,keepdims=True)
 ac=(centered[:,:-1]*centered[:,1:]).sum()/(w*999*32) if w else np.nan
 return [*label,e,avg.mean(),avg.mean()-e,np.sqrt(b/32),ac,np.sqrt(.999+b/w) if w else np.nan]
if __name__=='__main__':
 exact=pd.read_csv('exact.csv').set_index(['year','sex','drop','pair']).expectation
 items=[(y,s,g,d) for (y,s),g in sorted(read().items()) for d in ['none','TT','RR']]
 out=[];totals={};traces={}
 with tempfile.TemporaryDirectory() as tmp:
  exe=tmp+'/curve'
  subprocess.run(['g++','-std=c++17','-O3','curve.cpp','-o',exe],check=True)
  with ThreadPoolExecutor(4) as pool:
   for y,s,d,pairs,v in pool.map(run,enumerate(items)):
    for i,p in enumerate(pairs):
     a=(y,s,d,p);x=v[:,:,i];traces['_'.join(map(str,a))]=x
     out.append(audit(a,x,exact[a]))
     totals[d,p]=totals.get((d,p),0)+x.astype(int)
 sums=exact.groupby(level=[2,3]).sum()
 cols=['drop','pair','exact','curveball','difference','chain_mcse','lag1','Rhat']
 pd.DataFrame(out,columns=['year','sex']+cols).to_csv('cells.csv',index=False)
 df=pd.DataFrame([audit(k,v,sums[k]) for k,v in totals.items()],columns=cols)
 df.to_csv('totals.csv',index=False);np.savez_compressed('draws_curve.npz',**traces)
 print(df.round(5).to_string(index=False))
