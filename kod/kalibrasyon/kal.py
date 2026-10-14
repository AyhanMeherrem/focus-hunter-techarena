import json, numpy as np, sys
import os
_D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"datasets","platform_havuzu")
P={"solution_v43a_rafinekapisi":2244.0,"solution_v44_lib8topluluk":2244.0,"solution_v46_43aFPguard":2256.0,"solution_v46_45guard_pg05":2256.2,
"solution_v47_yeniguard":2273.7,"solution_v47_yeniguard_dl08":2276.7,"solution_v51a_kurtarma":2298.3,"solution_v53a_ogrenilmisdolgu_istif":2301.5,
"solution_v54_final_birlesik":2300.6,"solution_v54_yedek_dl08Z2or":2297.8,"solution_v54s2_z1_modelbandi":2313.1,"solution_v56b_erkendurma_algi70":2317.8,
"solution_v56_z1w_09":2293.0,"solution_v57b_tepesonrasi70":2320.9,"solution_v58a_tepesonrasi60":2321.3,"solution_v58_F2b_agresif":2322.0,
"solution_v61_lsx09":2365.0,"solution_v62_lsxc_dl06":2370.7,"solution_v64_z204":2290.0,"solution_v67_dusukdolgu":2373.4,"solution_v68_ince":2345.5,
"solution_v78_sayac20_SONDA":2353.9}
meta=json.load(open(os.path.join(_D,"meta.json"))); fams=sorted({(m[0],m[1]) for m in meta}); fi={f:k for k,f in enumerate(fams)}
cf=np.array([fi[(m[0],m[1])] for m in meta]); F=len(fams)
V=list(P); S=np.array([[r[0] for r in json.load(open(os.path.join(_D,f"{v}.json")))] for v in V],float)
cnt=np.bincount(cf,minlength=F)
M=np.stack([np.bincount(cf,weights=S[k],minlength=F)/cnt for k in range(len(V))])          # V x F
Z67=np.bincount(cf,weights=(S[V.index("solution_v67_dusukdolgu")]==0),minlength=F)/cnt
y=np.array([P[v] for v in V])
def fit(idx,lam,prior,zc=0.025,zw=2e6,it=4000,lr=0.5):
    w=prior.copy(); A=M[idx]; b=y[idx]
    for t in range(it):
        r=A@w-b; g=2*A.T@r/len(idx) + lam*(np.log(w/prior)+1) + zw*2*(Z67@w-zc)*Z67
        w=w*np.exp(-lr*g/ (np.abs(g).max()+1e-9)); w/=w.sum()
    return w
def loo(lam,prior):
    err=[]
    for k in range(len(V)):
        idx=[j for j in range(len(V)) if j!=k]; w=fit(idx,lam,prior); err.append(M[k]@w-y[k])
    return np.array(err)
uni=np.ones(F)/F
libw=np.array([1.0 for f in fams]); 
if __name__=="__main__":
    print("uniform tahmin hatası (sabit kaydırmalı):", end=" ")
    e=M@uni-y; e-=e.mean(); print(round(float(np.sqrt((e**2).mean())),1))
    for lam in [3.0,1.0,0.3,0.1,0.03]:
        e=loo(lam,uni); w=fit(list(range(len(V))),lam,uni)
        print(f"lam {lam:5}: LOO-RMSE {np.sqrt((e**2).mean()):6.1f} | maks {np.abs(e).max():5.1f} | tam fit RMSE {np.sqrt(((M@w-y)**2).mean()):5.1f} | v67 sıfır {Z67@w:.3f} | etkin aile {np.exp(-(w*np.log(w)).sum()):5.1f}")
