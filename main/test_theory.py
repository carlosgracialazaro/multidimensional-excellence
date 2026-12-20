"""Small exact-enumeration checks of the rank-null moments and filtration."""
import itertools
import numpy as np
from analysis import rank_weights, score, exact_mean

def moments(supports, alpha):
    t = np.unique(np.concatenate(([0.,1.],*supports)))
    mid = (t[:-1]+t[1:])/2
    dt = np.diff(t)
    p = [(np.asarray(w)[:,None]>mid).mean(axis=0) for w in supports]
    P = np.prod([1-(1-alpha)*q for q in p],axis=0)
    Q = np.prod([1-(1-alpha)*np.maximum(q[:,None],q[None,:])
                  -alpha*(1-alpha)*np.minimum(q[:,None],q[None,:]) for q in p],axis=0)
    mu = dt @ (1-P)/(1-alpha)
    var = dt @ (Q-np.outer(P,P)) @ dt/(1-alpha)**2
    return mu,var

def main():
    supports=[np.array([.25,1.]),np.array([.1,.4,1.]),np.array([.3,.7,.9,1.])]
    for a in [0.,.2,.5,.95]:
        x = np.array(list(itertools.product(*supports)))
        vals = score(x,a)
        mu,var=moments(supports,a)
        assert np.isclose(mu,vals.mean()) and np.isclose(var,vals.var())
        for row,val in zip(x,vals):
            t=np.unique(np.r_[0.,row,1.])
            C=(row[:,None]>(t[1:]+t[:-1])/2).sum(0)
            assert np.isclose(val,np.diff(t) @ ((1-a**C)/(1-a)))
        print(f'alpha={a}: exact enumerated mean {mu:.8f}, variance {var:.8f}; filtration verified')
    R=np.array([[1,0,2],[2,1,1],[0,2,0]])
    W=rank_weights(R)
    for i,mu in enumerate(exact_mean(W,R>0)):
        supports=[W[R[:,j]>0,j] for j in np.flatnonzero(R[i]>0)]
        assert np.isclose(mu,moments(supports,.5)[0])
    print('Heterogeneous network exact conditional means verified.')
if __name__=='__main__': main()
