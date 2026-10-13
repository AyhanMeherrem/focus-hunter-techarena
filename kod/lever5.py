"""Real-texture lever evaluation: calibrated on lib3 (difference NNLS, LOO ensemble) + old/realistic checks."""
import json, sys, types
import numpy as np
from multiprocessing import Pool
import gen, lib3, lib2, lib, sweep2
from fit import fit, PLATFORM, BASE
from sim import judge
from lever import A18
U=("uniq","uniqh","uniqnm","uniqlo","crestfill","cfsafe","cfprune","uexit")
B19=dict(A18,ARCH=U,UEXSIG=60,UEXRHO=0.7)
_M={}
def _load(p):
    if p not in _M:
        m=types.ModuleType(p); exec(compile(open(p).read(),p,"exec"),m.__dict__); _M[p]=m
    return _M[p]
def _job(a):
    path,ln,fam,seed,cnt=a
    L={"t":lib3,"r":lib2,"o":lib}[ln]; m=_load(path)
    return path,ln,fam,float(np.mean([judge(x,m)["score"] for x in L.make(fam,seed,cnt)]))
def weights_t():
    d=np.load("tcal.npz"); M=d["M"].mean(axis=2); Pth=list(d["paths"])
    order=list(PLATFORM); S=np.array([M[Pth.index(p)] for p in order]); S=np.hstack([S,np.zeros((len(order),1))])
    P=np.array([PLATFORM[p] for p in order]); bi=order.index(BASE); W=[]
    for lam in (0.0,1e-3,1e-2):
        W.append(fit(S,P,lam,bi))
        for i in range(len(order)):
            if i==bi: continue
            keep=[j for j in range(len(order)) if j!=i]; W.append(fit(S[keep],P[keep],lam,keep.index(bi)))
    return np.array(W)
def evaluate(variants, seed, label, base=None, cnt_t=50, cnt_r=30, cnt_o=20):
    base=base or B19
    W=weights_t()
    ref=gen.write(base,"cand/solution_ref19.py")
    params=[dict(base,**v) for v in variants]; paths=[ref]+[gen.write(p) for p in params]
    jobs=[(p,"t",f,seed,cnt_t) for p in paths for f in lib3.FAMILIES]+[(p,"r",f,seed,cnt_r) for p in paths for f in lib2.FAMILIES]+[(p,"o",f,seed,cnt_o) for p in paths for f in lib.FAMILIES]
    res={}
    with Pool(2) as pool:
        for p,ln,f,v in pool.imap_unordered(_job,jobs,chunksize=3): res[(p,ln,f)]=v
    T=lambda p: np.array([res[(p,"t",f)] for f in lib3.FAMILIES]+[0.0])
    R=lambda p: np.array([res[(p,"r",f)] for f in lib2.FAMILIES]); O=lambda p: np.array([res[(p,"o",f)] for f in lib.FAMILIES])
    print(f"== {label} (tohum {seed}) ref case15={sweep2.case15(ref)}")
    rows=[]
    for v,path in zip(variants,paths[1:]):
        d=W@(T(path)-T(ref)); dt=T(path)-T(ref)
        worst=sorted(zip(list(lib3.FAMILIES),dt[:-1]),key=lambda t:t[1])[:2]
        rows.append(dict(change=v,file=path,mean=float(d.mean()),p10=float(np.percentile(d,10)),p90=float(np.percentile(d,90)),
                         real=float((R(path)-R(ref)).mean()),old=float((O(path)-O(ref)).mean()),case15=sweep2.case15(path),worst=[(f,round(float(x))) for f,x in worst]))
    rows.sort(key=lambda r:-r["mean"])
    for r in rows:
        print(f"  {json.dumps(r['change'],default=list)[:70]:70s} doku-kal {r['mean']:+6.1f} [{r['p10']:+.0f},{r['p90']:+.0f}] gercekci {r['real']:+6.1f} eski {r['old']:+6.1f} c15 {r['case15']} | {r['worst']}")
    json.dump(rows,open(f"lever5_{label.split()[0]}_{seed}.json","w"),default=list)
    return rows
if __name__=="__main__":
    L=U+("lexit",)
    grid=[{"ARCH":L,"LEXFRAC":f} for f in (0.03,0.06,0.08,0.10,0.12)]+[{"ARCH":L,"LEXFRAC":f,"LEXCONSEC":1} for f in (0.03,0.06,0.08)]
    evaluate(grid,int(sys.argv[1]),"yerel_cikis")
