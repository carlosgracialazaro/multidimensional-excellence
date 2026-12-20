from exact import *
from collections import defaultdict
import pandas as pd,numpy as np
# All binary 4 by 4 arrays, including zero and forced rows.
cases={}
for r in product(range(16),repeat=4):
 key=(tuple(u.bit_count() for u in r),tuple(sum((u>>j)&1 for u in r) for j in range(4)))
 if key not in cases:cases[key]=[Counter(r),[[0,0,0] for p in pairs]]
 for (i,j),t in zip(pairs,cases[key][1]):
  v=sum(bool(u&(1<<i) and u&(1<<j)) for u in r)
  t[0]+=1;t[1]+=v;t[2]+=v*(v-1)
for freq,res in cases.values():assert np.array_equal(res,moments(freq))
print('65536 matrices,',len(cases),'distinct margin pairs,',6*len(cases),'integer triple checks passed')
a=pd.read_csv('data/exact.csv').merge(pd.read_csv('data/curve.csv'),validate='1:1',on=['year','sex','pair'])
assert len(a)==36
a['error']=a.mc_mean-a.expectation;a['sd_ratio']=a.mc_sd/a.sd
a['residual']=a.observed-a.expectation
print(a.round(4).to_string(index=False))
print(a[['error','sd_ratio','lag1','Rhat','mcse']].agg(['min','max']))
print('max abs diff / chain MCSE',abs(a.error/a.mcse).max())
print(a.groupby('pair')[['T','residual']].agg(['min','max']))
assert np.allclose(a.groupby(['year','sex']).residual.sum(),0)
a.to_csv('data/comparison.csv',index=False)
