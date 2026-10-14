import numpy as np
from scipy.optimize import minimize
from kal import M, y, V, Z67, fams, F
def fit(idx,lam,prior,zw=1e6,zc=0.025):
    A=M[idx]; b=y[idx]; lp=np.log(prior)
    def f(th):
        w=np.exp(th-th.max()); w/=w.sum()
        r=A@w-b; kl=(w*(np.log(w)-lp)).sum(); zd=Z67@w-zc
        L=(r@r)/len(b)+lam*kl+zw*zd*zd
        gw=2*A.T@r/len(b)+lam*(np.log(w)-lp+1)+2*zw*zd*Z67
        g=w*(gw-(w@gw))
        return L,g
    res=minimize(f,lp.copy(),jac=True,method="L-BFGS-B",options={"maxiter":3000})
    w=np.exp(res.x-res.x.max()); return w/w.sum()
def loo(lam,prior):
    return np.array([M[k]@fit([j for j in range(len(V)) if j!=k],lam,prior)-y[k] for k in range(len(V))])
uni=np.ones(F)/F
if __name__=="__main__":
    for lam in [3000,1000,300,100,30,10]:
        e=loo(lam,uni); w=fit(list(range(len(V))),lam,uni)
        print(f"lam {lam:5}: LOO-RMSE {np.sqrt((e**2).mean()):5.1f} maks {np.abs(e).max():5.1f} | tam fit {np.sqrt(((M@w-y)**2).mean()):5.1f} | v67 sıfır {Z67@w:.3f} | etkin aile {np.exp(-(w*np.log(w)).sum()):5.1f}")
