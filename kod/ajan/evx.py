"""Beklenen platform değeri (gerçek dokulu kütüphaneler): EV = 1.2*Es_real - 2500*kayıp_real/n_real*1 + 2500*0.15*kurt_real/n_real (100 vakalık ölçek)."""
import sys, ev, numpy as np, fhx
def evx(ref, cand, seeds, cnt=30, libs='orxtpsgh'):
    F, A = ev.table(ref, libs, seeds, cnt); _, B = ev.table(cand, libs, seeds, cnt)
    lib = np.array([k[0] for k in F]); multi = np.array([fhx.is_multi(k.split(':')[1]) for k in F])
    r = np.isin(lib, list('tpsgh')); a, b = A[r, 0], B[r, 0]
    both = (a > 0) & (b > 0); sm = ~multi[r]
    Es = float((b - a)[both & sm].mean()) if (both & sm).any() else 0.0
    E = float((b - a)[both].mean())
    lost = int(((a > 0) & (b == 0)).sum()); won = int(((a == 0) & (b > 0)).sum()); n = int(r.sum())
    EV = 1.2 * E - 2500 * lost / n + 2500 * 0.15 * won / n
    th = np.isin(lib, list('th'))
    return dict(E=E, Es=Es, lost=lost, won=won, EV=EV, R=float(B[r, 3][b > 0].mean() - A[r, 3][a > 0].mean()),
                Q=float(B[r, 1][b > 0].mean() - A[r, 1][a > 0].mean()))
if __name__ == '__main__':
    seeds = ev.parse_seeds(sys.argv[1]); ref = sys.argv[2]
    ev.ensure([ref] + sys.argv[3:], 'orxtpsgh', seeds, 30, 14)
    for c in sys.argv[3:]:
        d = evx(ref, c, seeds)
        print(f"{c.split('/')[-1]:34s} EV {d['EV']:+6.2f}  E {d['E']:+6.2f} Es {d['Es']:+6.2f}  kayıp {d['lost']:3d} kurt {d['won']:3d}  dR {d['R']:+.3f} dQ {d['Q']:+.2f}")
