"""Audit from archived positions (main computation uses times)."""
import sqlite3,xml.etree.ElementTree as ET
import pandas as pd,numpy as np
from itertools import combinations,product
db=sqlite3.connect(':memory:')
db.execute('create table swims (year int,sex text,id text,stroke text,d int,p int,primary key(year,sex,id,stroke,d))')
for y in range(2023,2026):
 root=ET.parse(f'raw/{y}.lef')
 events={v.attrib['eventid']:(v.attrib['gender'],v[0].attrib['stroke'],int(v[0].attrib['distance'])) for v in root.iter('EVENT') if v.attrib['round']=='PRE' and v[0].attrib['relaycount']=='1'}
 for u in root.iter('ATHLETE'):
    for r in u.iter('RESULT'):
        e=r.attrib['eventid'];p=int(r.attrib['place'])
        if e in events and p>0:
            s,j,d=events[e]
            db.execute('insert into swims values (?,?,?,?,?,?)',(y,s,u.attrib['athleteid'],j,d,p))
q="""select *,stroke||'_'||d as event,1.0-(p-1+(count(*) over(partition by year,sex,stroke,d,p)-1)*0.5)/cast(count(*) over(partition by year,sex,stroke,d) as real) as w from swims"""
a=pd.read_sql(q,db)
def read(n):return pd.read_csv('data/'+n+'.csv')
s=read('summary').set_index(['year','sex'])
t=read('structural');pairs=read('pairs');f=read('performance')
assert a.shape[0]==5466 and len(pairs)==396
def moments(v):
    grid=sorted(set([0.,1.]+sum(v,[])));h=np.diff(grid)
    P=np.array([[sum(z>r for z in col)/len(col) for r in grid[:-1]] for col in v])
    m=h@np.prod(1-P/2,axis=0);q=0
    for bits in product([0,1],repeat=len(v)):
        F=np.prod([1-p/2 if not k else np.ones_like(p) for k,p in zip(bits,P)],axis=0)
        G=np.prod([-p/4 if k else np.ones_like(p) for k,p in zip(bits,P)],axis=0)
        q+=sum(h*G*(2*np.cumsum(h*F)-h*F))
    return 2*(1-m),2*np.sqrt(q-m*m)
for (y,c),g in a.groupby(['year','sex']):
 def sub(d):return d[(d.year==y)&(d.sex==c)]
 r=s.loc[y,c];b=g[(g.d<=200)&(g.stroke!='MEDLEY')]
 u={k:dict(zip(J.event,J.w)) for k,J in b.groupby('id')}
 assert len(u)==r.n and len(b)==r.edges and len(g)==r.edges17 and g.id.nunique()==r.n17
 assert list(np.bincount(list(map(len,u.values())),minlength=7)[1:])==list(r.iloc[4:10])
 W={k:list(J.w) for k,J in b.groupby('event')}
 prof={}
 for j,z in u.items():prof.setdefault(tuple(sorted(z)),[]).append(j)
 stats={p:moments([W[k] for k in p]) for p in prof}
 vals=[];hp=0
 for p,ids in prof.items():
    for j in ids:
        z=list(u[j].values());v=sorted({0.}|set(z))
        S=sum((hi-lo)*2*(1-.5**sum(x>=hi for x in z)) for lo,hi in zip(v,v[1:]))
        vals.append((S,*stats[p]))
    for l,m in combinations(p,2):
        hp+=sum(min(u[i][l],u[j][m]) for i in ids for j in ids)/len(ids)
 S,mu,sd=np.array(vals).T
 assert np.allclose([S.mean(),mu.mean(),sd.min(),sd.max(),np.mean((S-mu)/sd)],r[['S','mu','min_sd','max_sd','Z']],atol=1e-11,rtol=0)
 assert np.isclose(hp,sub(f).query("null=='profile'").expected.iloc[0])
 for z in sub(pairs).itertuples():
    xy=[(v[z.j],v[z.k]) for v in u.values() if z.j in v and z.k in v]
    def area(L,R):
        grid=sorted(set([0]+L+R))
        return sum((q-p)*sum(x>=q for x in L)*sum(y>=q for y in R) for p,q in zip(grid,grid[1:]))/(len(L)*len(R))
    assert len(xy)==z.O
    if xy:
        assert np.allclose([sum(map(min,xy)),len(xy)*area(W[z.j],W[z.k]),len(xy)*area(*map(list,zip(*xy)))],[z.H,z.H0,z.HI],rtol=0,atol=1e-11)
 for z in sub(t).itertuples():
    # Aggregate by cross-tab of two block degrees rather than swimmer probabilities.
    def pool(name):
        pos=1 if z.match=='stroke' else 0
        return [set(e.split('_')[1-pos] for e in U if e.split('_')[pos]==str(name)) for U in u.values()]
    L,R=pool(z.block1),pool(z.block2)
    assert sum(len(l&r) for l,r in zip(L,R))==z.observed
    assert sum(len(l)*len(r) for l,r in zip(L,R))==z.eligible
    exp=0
    for i,j in set((len(l),len(r)) for l,r in zip(L,R)):
        A=[l for l in L if len(l)==i];B=[r for r in R if len(r)==j]
        exp+=sum(len(l)==i and len(r)==j for l,r in zip(L,R))*sum(len(l&r) for l in A for r in B)/(len(A)*len(B))
    assert abs(exp-z.expected)<1e-9
 print('verified',y,c)
assert np.allclose(f.MC,np.load('data/joint.npz')['H'].mean(axis=1))
