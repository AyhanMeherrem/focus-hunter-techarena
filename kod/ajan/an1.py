import numpy as np, ev, sys
G='../../1_gonderim/'
seeds=list(range(101,110)); libs='orxtpsgh'
F,A=ev.table(G+'solution_v44_lib8topluluk.py',libs,seeds,30)
_,B=ev.table(G+'solution_v45_fgate_pgate.py',libs,seeds,30)
d=np.load('../sonuclar/feat_v45_dev.npz')
idx={k:i for i,k in enumerate(d['id'])}
o=np.array([idx[k] for k in F])
X={k:d[k][o] for k in d.files}
print("eşleşme", (X['sc']==B[:,0]).mean())
lost=(A[:,0]>0)&(B[:,0]==0); both=(A[:,0]>0)&(B[:,0]>0)
dd=B[:,0]-A[:,0]
for i in np.where(lost)[0]:
    print(F[i], {k:round(float(X[k][i]),4) for k in ['nskip','sk_sigh','sk_lc','sk_pmin','Pdrop','Pmin','Psigh']})
print("both: mean dd", dd[both].mean())
for k in ['Psigh','sk_sigh','sk_lc']:
    print(k,np.quantile(X[k][both],[.5,.9,.95,.99]))
np.save('../sonuclar/_an1.npy',0)
print(X['sk_lc'].dtype, (X['nskip'][both]>0).mean(), np.sort(X['sk_lc'][both])[:10], (X['sk_lc'][both]<9).mean())
sk=both&(X['nskip']>0); nsk=both&(X['nskip']==0)
print("skip olan both vakalar: n", sk.sum(), "dd", dd[sk].mean(), " skip olmayan:", nsk.sum(), dd[nsk].mean())
pd=both&(X['Pdrop']>0); print("Pdrop>0 both", pd.sum(), dd[pd].mean())
# threshold scan for guards on F: lost cases with skip
for th in [0.05,0.1,0.15,0.2,0.3]:
    g=X['sk_sigh']>th
    print("sk_sigh>",th," both etkilenen",(sk&g).sum()," dd toplam",dd[sk&g].sum()," kayıp etkilenen",(lost&g&(X['nskip']>0)).sum())
for th in [0.3,0.4,0.5,0.7,1.0]:
    g=X['sk_lc']<th
    print("sk_lc<",th," both etkilenen",(sk&g).sum()," dd toplam",dd[sk&g].sum()," kayıp etkilenen",(lost&g).sum())
