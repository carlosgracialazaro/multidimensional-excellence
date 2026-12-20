from nulls import *
a=pd.read_csv('data/edges.csv')
out=[]
for (year,sex),g in a[a.event!='RR'].groupby(['year','gender']):
    t=g.pivot(index='id',columns='event',values='rank')[E[1:]]
    d=t.count(axis=1).to_numpy()
    O,_=topology(t.count().to_numpy(),d,np.random.default_rng(60000+2*year+int(sex=='M')))
    for p,(i,j) in enumerate(combinations(E[1:],2)):
        out.append([year,sex,i+'-'+j,len(t),sum(d>1),len(t[[i,j]].dropna()),O[:,p].mean()])
b=pd.DataFrame(out,columns='year sex pair n multi O E_O'.split())
b.to_csv('data/without_RR.csv',index=False)
print(b.groupby('pair')[['n','multi','O','E_O']].sum())
