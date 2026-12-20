from audit import *
from scipy.stats import rankdata
out=[]
for y in (2024,2025,2026):
 for sex,b in pd.read_csv(f'raw/{y}.csv',encoding='latin1',low_memory=False).groupby('Gender'):
    x=b[[j+'points' for j in D[:4]]].dropna(how='all')
    W=(1-(x.rank()-1)/x.count()).fillna(0).to_numpy()
    idx=np.unique(W>0,axis=0,return_inverse=True)[1].ravel()
    groups=[(np.flatnonzero(idx==k),np.flatnonzero(W[idx==k][0])) for k in set(idx)]
    pairs=list(it.combinations(range(4),2)); coef=np.array([.5,-.25,-.25,-.25,-.25,.5])
    sel=[np.where((W[:,j]>0)&(W[:,k]>0))[0] for j,k in pairs]
    def stat(A):return coef@[np.minimum(A[s,j],A[s,k]).mean() for s,(j,k) in zip(sel,pairs)]
    rng=np.random.default_rng(y*100+ord(sex));vals=[]; V=W.copy();obs=stat(W)
    for _ in range(999):
        for sub,js in groups:
            for j in js:V[sub,j]=rng.permutation(W[sub,j])
        vals.append(stat(V))
    out.append([y,sex,obs,np.mean(vals),obs-np.mean(vals),np.std(vals,ddof=1),(1+sum(v>=obs for v in vals))/1000])
pd.DataFrame(out,columns=['year','sex','uncentered','profileNull','residual','sd','pUpper']).to_csv('exploratory.csv',index=False)
