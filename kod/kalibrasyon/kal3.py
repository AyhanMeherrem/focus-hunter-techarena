import numpy as np, json
from scipy.optimize import minimize
from kal import S, y, V, cf, F, fams
C=S                                   # V x Ncase
Z=(S[V.index("solution_v67_dusukdolgu")]==0).astype(float)
N=C.shape[1]
def fit(idx,lam,prior,zw=1e8,zc=0.025):
    A=C[idx]; b=y[idx]; lp=np.log(prior)
    def f(th):
        w=np.exp(th-th.max()); w/=w.sum()
        r=A@w-b; kl=(w*(np.log(w)-lp)).sum(); zd=Z@w-zc
        gw=2*A.T@r/len(b)+lam*(np.log(w)-lp+1)+2*zw*zd*Z
        return (r@r)/len(b)+lam*kl+zw*zd*zd, w*(gw-(w@gw))
    res=minimize(f,lp.copy(),jac=True,method="L-BFGS-B",options={"maxiter":4000})
    w=np.exp(res.x-res.x.max()); return w/w.sum()
uni=np.ones(N)/N
if __name__=="__main__":
    for lam in [1000,300,100,30,10]:
        e=np.array([C[k]@fit([j for j in range(len(V)) if j!=k],lam,uni)-y[k] for k in range(len(V))])
        w=fit(list(range(len(V))),lam,uni)
        print(f"lam {lam:5}: LOO-RMSE {np.sqrt((e**2).mean()):5.1f} maks {np.abs(e).max():5.1f} (v64 {e[V.index('solution_v64_z204')]:+.0f}, v61 {e[V.index('solution_v61_lsx09')]:+.0f}, v67 {e[V.index('solution_v67_dusukdolgu')]:+.0f}) | tam fit {np.sqrt(((C@w-y)**2).mean()):5.1f} | v67 sıfır {Z@w:.3f} | etkin vaka {np.exp(-(w*np.log(w)).sum()):6.0f}",flush=True)
