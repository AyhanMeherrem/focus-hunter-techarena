import sys, os, json, time
sys.path.insert(0, os.path.expanduser("~/mnt/focus-hunter-techarena/kod"))
os.environ["FH_CASE15"]=os.path.expanduser("~/mnt/focus-hunter-techarena/datasets/starter_kit_data/usecase/case15.txt")
import fhx
from multiprocessing import Pool
BASE=os.path.expanduser("~/mnt/focus-hunter-techarena/cozumler/solution_v77_sx2birlesik_06.py")
VARS=[None,("vreset",24,60),("plain",24,100),("plain",24,150),("plain",24,200),("vreset",24,150)]
MS=[]
def mk(v):
    m=fhx.load(BASE); m._T=0; m._fast=set()
    if v is None: return m
    mode,SS,D=v; S=m._Search; on=S.next_step; of=S.fgate; osc=S.scan
    def scan(self):
        m._fast.clear(); osc(self)
    def ns(self,a,b,c):
        gap=m._T-self.current
        if mode=="vreset" and gap<=D and not getattr(self,"_rs",False) and m._fast:
            self._rs=True; self.variation_history=self.variation_history[-1:]; self.initial_variation=None
        st=on(self,a,b,c)
        if gap>D:
            st2=max(st,min(SS,gap-D//2))
            if st2>st: m._fast.add(self.current+st2)
            st=st2
        return st
    def fg(self,i,v,t):
        if m._T-i>D: return False
        return of(self,i,v,t)
    S.next_step=ns; S.fgate=fg; S.scan=scan
    if mode=="sigfilt":
        osig=m._sigma
        def sig(points):
            if m._fast and len(points)>8:
                p2=[pv for pv in points if pv[0] not in m._fast]
                if len(p2)>=7: return osig(p2)
            return osig(points)
        m._sigma=sig
    return m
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
    with Pool(4,initializer=init) as p: res=sum(p.map(job,tasks),[])
    json.dump(res,open(f"orc3_{sys.argv[1]}.json","w")); print("DONE",len(res))
