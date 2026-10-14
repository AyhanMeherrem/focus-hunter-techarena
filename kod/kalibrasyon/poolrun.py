import sys, os, json, time
import os
_D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"datasets","platform_havuzu")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(_D)),"kod"))
os.environ["FH_CASE15"]=os.path.join(os.path.dirname(_D),"starter_kit_data","usecase","case15.txt")
import fhx
from multiprocessing import Pool
SEEDS=[9501,9502]; CNT=20
TASKS=[(ln,f,s) for ln in "orxtpsgh" for f in fhx.LIBS[ln].FAMILIES for s in SEEDS]
m=None
def init(p):
    global m; m=fhx.load(p)
def job(t):
    ln,f,s=t; return [list(fhx.run(m,a)[0]) for a in fhx.LIBS[ln].make(f,s,CNT)]
if __name__=="__main__":
    if sys.argv[1]=="meta":
        meta=[]
        for ln,f,s in TASKS:
            for i,a in enumerate(fhx.LIBS[ln].make(f,s,CNT)): meta.append([ln,f,s,i,len(a),fhx.target_of(a)])
        json.dump(meta,open(os.path.join(_D,"meta.json"),"w")); print(len(meta)); sys.exit()
    for p in sys.argv[1:]:
        name=os.path.basename(p).replace(".py","")
        if os.path.exists(os.path.join(_D,f"{name}.json")): continue
        t0=time.time()
        with Pool(4,initializer=init,initargs=(p,)) as pl: res=sum(pl.map(job,TASKS),[])
        json.dump(res,open(os.path.join(_D,f"{name}.json"),"w")); print(name,len(res),round(time.time()-t0),flush=True)
