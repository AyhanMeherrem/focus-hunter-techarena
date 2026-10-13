import types, random, subprocess, sys, time, tracemalloc
from sim import judge, curve
def load(f):
    m=types.ModuleType(f); exec(compile(open(f).read(),f,"exec"),m.__dict__); return m
for fname in sys.argv[1:]:
    B=load(fname)
    cmin=min(judge([137]*n,B)['score'] for n in range(400,1001))
    rng=random.Random(5); err=0; worst=0; maxq=0; tracemalloc.start()
    for _ in range(800):
        n=rng.randint(400,1000); k=rng.randrange(6)
        a=([rng.randint(0,10**6) for _ in range(n)] if k==0 else [0]*n if k==1 else
           [10**12+rng.randint(0,3) for _ in range(n)] if k==2 else [max(0,int(rng.gauss(50,9))) for _ in range(n)] if k==3
           else [(i%7)*100 for i in range(n)] if k==4 else curve(rng,rng.choice([3,8,30,100]),rng.random()<.5))
        t=time.perf_counter(); r=judge(a,B); worst=max(worst,time.perf_counter()-t)
        err+= r['cause'] in ('error','Q/R'); maxq=max(maxq,r['Q'])
    mem=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    bad=0
    for n in list(range(1,60))+[399]:
        a=[rng.randint(0,40) for _ in range(n)]; B.RunMotor=lambda i:a[i]
        try: B.find_peak(n)
        except Exception: bad+=1
    st=[]
    for a in (curve(random.Random(1),100,False), [max(0,int(random.Random(2).gauss(500,30))) for _ in range(900)]):
        p=subprocess.Popen([sys.executable,fname],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        p.stdin.write(f"{len(a)}\n"); p.stdin.flush(); q=0
        while True:
            l=p.stdout.readline().strip()
            if l=="DONE": break
            q+=1; p.stdin.write(f"{a[int(l)]}\n"); p.stdin.flush()
        st.append((q,p.wait()))
    imp=subprocess.run([sys.executable,"-c",f"import {fname[:-3]} as s;print(callable(s.find_peak),callable(s.FindPeak))"],capture_output=True,text=True).stdout.strip()
    print(f"SONUC {fname}: sabit min {cmin} | 800 dusmanca: ihlal {err}, maxQ {maxq}, en yavas {worst:.3f}s, bellek {mem//1024} KB | kucuk n hata {bad} | standalone {st} | import {imp}")
