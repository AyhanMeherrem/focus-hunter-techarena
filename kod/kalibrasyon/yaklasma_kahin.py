import sys, os, json, time
sys.path.insert(0, os.path.expanduser("~/mnt/focus-hunter-techarena/kod"))
os.environ["FH_CASE15"]=os.path.expanduser("~/mnt/focus-hunter-techarena/datasets/starter_kit_data/usecase/case15.txt")
import fhx
from multiprocessing import Pool
BASE=os.path.expanduser("~/mnt/focus-hunter-techarena/cozumler/solution_v77_sx2birlesik_06.py")
VARS=[None,(60,16),(60,24),(60,32),(60,64)]
MS=[]
def mk(v):
    m=fhx.load(BASE); m._T=0
    if v is None: return m
    D,SS=v; S=m._Search; on=S.next_step; of=S.fgate
    def ns(self,a,b,c):
        st=on(self,a,b,c); gap=m._T-self.current
        if gap>D: st=max(st,min(SS,gap-D//2))
        return st
    def fg(self,i,v,t):
        if m._T-i>D: return False
        return of(self,i,v,t)
    S.next_step=ns; S.fgate=fg; return m
def init():
    for v in VARS: MS.append(mk(v))
def job(t):
    ln,f,s=t; out=[]
    for a in fhx.LIBS[ln].make(f,s,20):
        tg=fhx.target_of(a); r=[]
        for m in MS: m._T=tg; r.append(list(fhx.run(m,a)[0]))
        out.append((ln,f,r))
    return out
if __name__=="__main__":
    tasks=[(ln,f,s) for ln in sys.argv[1] for f in fhx.LIBS[ln].FAMILIES for s in [9601,9602]]
    t0=time.time()
    with Pool(4,initializer=init) as p: res=sum(p.map(job,tasks),[])
    json.dump(res,open(f"orc_{sys.argv[1]}.json","w")); print("DONE",len(res),round(time.time()-t0))
