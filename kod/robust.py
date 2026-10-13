"""Robust multi-criterion evaluation vs a reference (paired, large samples)."""
import json, sys, types
import numpy as np
from multiprocessing import Pool
import gen, lib3, lib2, lib, sweep2
from fit import fit, PLATFORM, BASE
from sim import judge
import lever5
_M={}
def _load(p):
    if p not in _M:
        m=types.ModuleType(p); exec(compile(open(p).read(),p,"exec"),m.__dict__); _M[p]=m
    return _M[p]
def _job(a):
    path,ln,fam,seed,cnt=a
    L={"t":lib3,"r":lib2,"o":lib}[ln]; m=_load(path)
    return path,ln,fam,seed,np.array([judge(x,m)["score"] for x in L.make(fam,seed,cnt)],float)
def cal_weights():
    a=np.load("tcal.npz"); b=np.load("tcal2.npz")
    order=list(PLATFORM); P=np.array([PLATFORM[p] for p in order]); bi=order.index(BASE)
    Ma=a["M"].mean(axis=2); Mb=b["M"].mean(axis=2); Pa=list(a["paths"]); Pb=list(b["paths"])
    S=np.array([(Ma[Pa.index(p)]*40+Mb[Pb.index(p)]*100)/140 for p in order]); S=np.hstack([S,np.zeros((len(order),1))])
    W=[fit(S,P,lam,bi) for lam in (1e-2,3e-2,1e-1)]
    for lam in (1e-2,3e-2):
        for i in range(len(order)):
            if i==bi: continue
            keep=[j for j in range(len(order)) if j!=i]; W.append(fit(S[keep],P[keep],lam,keep.index(bi)))
    return np.array(W)
def evaluate(named, seeds, label, cnt_t=150, cnt_r=40, cnt_o=25):
    paths={k:(gen.write(p,f"cand/solution_rb_{k}.py") if isinstance(p,dict) else p) for k,p in named.items()}
    jobs=[]
    for k,p in paths.items():
        for s in seeds:
            jobs+= [(p,"t",f,s,cnt_t) for f in lib3.FAMILIES]
        jobs+= [(p,"r",f,seeds[0],cnt_r) for f in lib2.FAMILIES]+[(p,"o",f,seeds[0],cnt_o) for f in lib.FAMILIES]
    res={}
    with Pool(2) as pool:
        for p,ln,f,s,v in pool.imap_unordered(_job,jobs,chunksize=2): res[(p,ln,f,s)]=v
    W=cal_weights()
    ref=list(paths)[0]; rp=paths[ref]
    fam_t=list(lib3.FAMILIES)
    def tvec(p,s): return np.array([res[(p,"t",f,s)].mean() for f in fam_t])
    print(f"== {label}  (referans {ref}; gercek doku {len(seeds)} tohum x {cnt_t}/aile)")
    out=[]
    for k,p in paths.items():
        if k==ref: continue
        dts=[tvec(p,s)-tvec(rp,s) for s in seeds]
        uni=[d.mean() for d in dts]
        dt=np.mean(dts,axis=0)
        # paired SE over all texture curves (uniform family weights)
        diffs=np.concatenate([np.concatenate([res[(p,"t",f,s)]-res[(rp,"t",f,s)] for f in fam_t]) for s in seeds])
        se=diffs.std()/np.sqrt(len(diffs))
        cal=W@np.append(dt,0)
        dr=np.mean([res[(p,"r",f,seeds[0])].mean()-res[(rp,"r",f,seeds[0])].mean() for f in lib2.FAMILIES])
        do=np.mean([res[(p,"o",f,seeds[0])].mean()-res[(rp,"o",f,seeds[0])].mean() for f in lib.FAMILIES])
        c15=sweep2.case15(p); worst=sorted(zip(fam_t,dt),key=lambda t:t[1])[:2]
        robust = min(uni)>0 and dr>-5 and do>-5 and cal.min()>-10
        out.append(dict(name=k,file=p,uni=[float(u) for u in uni],se=float(se),cal_mean=float(cal.mean()),cal_min=float(cal.min()),real=float(dr),old=float(do),case15=c15,worst=[(f,round(float(x))) for f,x in worst],robust=bool(robust)))
        print(f"  {k:26s} doku-esit {' / '.join(f'{u:+.1f}' for u in uni)} (±{1.96*se:.1f}) | kalibre {cal.mean():+.1f} [min {cal.min():+.0f}] | gercekci {dr:+.1f} | eski {do:+.1f} | c15 {c15} | {'SAGLAM' if robust else '-'} | {[(f,round(float(x))) for f,x in worst]}")
    json.dump(out,open(f"robust_{label}.json","w"),default=list)
    return out
if __name__=="__main__":
    L=lever5.U+("lexit",)
    B19=lever5.B19
    named={"v19":"v19/solution_v19_sampiyon.py",
           "lexit":dict(B19,ARCH=L,LEXFRAC=0.03,LEXCONSEC=1),
           "lexit+g04":dict(B19,ARCH=L,LEXFRAC=0.03,LEXCONSEC=1,FILLCONC=0.0,FILLGAIN=0.04),
           "lexit+g06":dict(B19,ARCH=L,LEXFRAC=0.03,LEXCONSEC=1,FILLCONC=0.0,FILLGAIN=0.06),
           "g04":dict(B19,FILLCONC=0.0,FILLGAIN=0.04)}
    evaluate(named,[951,952],"r1")
