import pandas as pd
def write(name,rows):
    open(name+'.tex','w').writelines(' & '.join(map(str,row))+r'\\'+'\n' for row in rows)
s=pd.read_csv('summary.csv').query('omit99999==0 and m==4')
write('counts',([r.year,r.sex,r.n,r.DH,r.SG,r.GS,r.SL,r.d1,r.d2,r.d3,r.d4] for r in s.itertuples()))
write('scores',([r.year,r.sex]+[f'{x:.4f}' for x in [r.S,r.E,r.minSD,r.maxSD,r.Z,r.corrDegreeZ]] for r in s.itertuples()))
p=pd.read_csv('pairs.csv'); e=pd.read_csv('exploratory.csv')
rows=[]
for r in pd.read_csv('contrast.csv').itertuples():
 a=p[(p.year==r.year)&(p.sex==r.sex)]
 u=a.query('omit99999==1').excess
 v=e[(e.year==r.year)&(e.sex==r.sex)].iloc[0]
 rows.append([r.year,r.sex]+[f'{x:.4f}' for x in [r.delta,r.nullsd,u.iloc[[0,5]].mean()-u.iloc[1:5].mean(),v.profileNull,v.residual]])
write('contrasts',rows)
