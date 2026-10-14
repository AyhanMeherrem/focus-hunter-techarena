"""Rafine dalı teşhisi: hangi dal (salvage / dominated / tam), hedef seçildi mi, budandı mı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diag, fhx
sol = sys.argv[1]
for cid in sys.argv[2:]:
    arr = diag.get_case(cid, 30); t = fhx.target_of(arr)
    m = fhx.load(sol, open(sol, encoding="utf-8").read())
    S = m._Search; info = {}
    om = S.measure
    def meas(self, index, force=False, quiet=False):
        if getattr(self, "_inref", False):
            info.setdefault("ref", []).append(index)
        return om(self, index, force, quiet)
    oref = S.refine
    def ref(self):
        self._inref = True
        info["b_scan"] = self.best_index; info["fills"] = len(self.fills); info["t_known_before"] = t in self.samples
        info["nbr"] = [(x, self.samples[x]) for x in sorted(self.samples) if abs(x - t) <= 12]
        return oref(self)
    S.measure, S.refine = meas, ref
    (sc, Q, D, R, O, d), p = fhx.run(m, arr)
    r = info.get("ref", [])
    print(f"{cid} t={t} v={arr[t]} | sc {sc} park {p[-1]} d{d} R{R} | b_scan {info.get('b_scan')} fills {info.get('fills')} t_bilinen {info.get('t_known_before')}")
    print("   rafine okumaları:", r[:40])
    print("   hedef çevresi bilinen:", info.get("nbr"))
