"""ev karşılaştırması ama yapay t<15 vakaları (başlangıç eğimi = hedef) hariç. python evt.py SEEDS ref cand..."""
import sys, numpy as np, ev, fhx
seeds = ev.parse_seeds(sys.argv[1]); ref = sys.argv[2]
for c in sys.argv[3:]:
    out = []
    for L in ["r", "t", "p", "s", "g", "h", "rtpsgh"]:
        F, A = ev.table(ref, L, seeds, 30); _, B = ev.table(c, L, seeds, 30)
        m = A[:, 7] >= 15
        multi = np.array([fhx.is_multi(k.split(":")[1]) for k in F])
        a, b = A[m, 0], B[m, 0]; mu = multi[m]
        both = (a > 0) & (b > 0)
        lost = ((a > 0) & (b == 0)); won = ((a == 0) & (b > 0))
        out.append(f"{L}: {np.mean(b - a):+6.2f} (E {np.mean((b - a)[both]):+5.2f}, k{lost.sum()}[{(lost & ~mu).sum()}t] r{won.sum()})")
    print(c.split("/")[-1][:34].ljust(34), " | ".join(out))
