import json, sys, types, collections
import numpy as np
import gen, ens3, sweep2, lib2
from sim import target_of
REF17 = dict(ARCH=("uniq","uniqh","uniqnm","uniqlo","crestfill","cfsafe","cfprune"), UNIQ=3.0, HDOMHI=1.0, EDOM=1.0, EXRHO=0.8, FILLBAND=0.2)
def r1rate(path):
    m=types.ModuleType("x"); exec(compile(open(path).read(),"x","exec"),m.__dict__)
    c=collections.Counter()
    for fam in ("R_hi_early","R_hi_tlo","R_mid_early","R_hi_late","R_wide","R_hi_mid"):
        for a in lib2.make(fam,913,15):
            p=[]; m.RunMotor=lambda i:(p.append(i),a[i])[1]; m.find_peak(len(a))
            xs=[0]+p; R=0; last=0
            for k in range(1,len(xs)):
                s=(xs[k]>xs[k-1])-(xs[k]<xs[k-1])
                if s:
                    if last and s!=last: R+=1
                    last=s
            c[R]+=1
    n=sum(c.values()); return c[1]/n
def evaluate(variants, seed, count, label):
    W, fams, *_ = ens3.weights("rcal7.npz")
    ref = gen.write(REF17, "cand/solution_ref17.py")
    params=[dict(REF17, **v) for v in variants]
    paths=[ref]+[gen.write(p) for p in params]
    M,_=gen.score_matrix(paths, seed, count); M=np.hstack([M,np.zeros((len(paths),1))])
    print(f"== {label}  ref case15={sweep2.case15(ref)} R1orani={r1rate(ref):.2f}")
    rows=[]
    for k,(v,p) in enumerate(zip(variants,params),start=1):
        d=W@(M[k]-M[0])
        rows.append((d.mean(),np.percentile(d,10),v,sweep2.case15(paths[k]),r1rate(paths[k]),paths[k]))
    rows.sort(key=lambda r:-r[0])
    for m,p10,v,c,r1,_ in rows:
        print(f"  {json.dumps(v):40s} Δ {m:+6.1f} p10 {p10:+6.1f} | case15 {c} | R1 orani {r1:.2f}")
    json.dump([dict(change=v,mean=m,p10=p10,case15=c,r1=r1,file=f) for m,p10,v,c,r1,f in rows],open(f"sweep10_{seed}.json","w"))
if __name__=="__main__":
    grid=[{"FILLGAIN":0.2},{"FILLGAIN":0.3},{"FILLCONC":0.95},{"PRUNESIG":4},{"PRUNEFRAC":0.01},{"PRUNESIG":4,"PRUNEFRAC":0.01},
          {"FILLBAND":0.35},{"EXRHO":0.85},{"EXRHO":0.9},{"FILLCAP":60},{"FILLDOM":0.15}]
    evaluate(grid,int(sys.argv[1]),60,"v17 etrafinda")
