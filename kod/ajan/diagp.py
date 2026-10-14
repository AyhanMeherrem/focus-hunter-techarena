"""P-kapısı teşhisi: düşürülen noktalar, olasılıkları, hedefin durumu."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diag, fhx
sol = sys.argv[1]
for cid in sys.argv[2:]:
    arr = diag.get_case(cid, 30); t = fhx.target_of(arr)
    m = fhx.load(sol, open(sol, encoding="utf-8").read())
    S = m._Search; orig = S.ppgate; info = {}
    def pp(self, selected):
        keep = orig(self, selected)
        sc = self.pscore_all(list(selected))
        drop = sorted(x for x in selected if x not in keep)
        b = max(self.samples, key=lambda x: self.samples[x])
        info.update(b=b, bv=self.samples[b], nsel=len(selected), ndrop=len(drop),
                    tgt_in_sel=t in selected, tgt_read=t in self.samples, tgt_p=round(sc.get(t, -1), 5),
                    near=[(x, round(sc[x], 5)) for x in drop if abs(x - t) <= 5],
                    sel_range=(min(selected), max(selected)) if selected else None)
        return keep
    S.ppgate = pp
    (sc, Q, D, R, O, d), p = fhx.run(m, arr)
    print(cid, f"n={len(arr)} t={t} arr[t]={arr[t]} | sc {sc} Q{Q} park {p[-1]} d{d}", info)
    print("   değerler t-6..t+6:", arr[max(0,t-6):t+7], " park değeri", arr[p[-1]])
