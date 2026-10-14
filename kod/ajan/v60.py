"""v60 kaynak üretici: takımın v58a'sı + ajan yamaları. python v60.py OUT yama1 yama2 ..."""
import sys, os
K = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("V60BASE") or os.path.join(K, "..", "takim", "solution_v58a_tepesonrasi60.py")
P = {
    "f1": [("radius = 2*self.base_step if index == self.best_index", "radius = self.base_step + 2 if index == self.best_index", 1),
           ("1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= 0.0007:", "1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= 0.0008:", 2),
           ("if self.pscore_all([position]).get(position, 1.0) < 0.0007:", "if self.pscore_all([position]).get(position, 1.0) < 0.0008:", 2),
           ("margin = max(4 * local_sigma, 0.01 * (self.samples[b] - self.minimum))", "margin = max(4 * local_sigma, 0.005 * (self.samples[b] - self.minimum))", 1)],
    "rad": [("radius = 2*self.base_step if index == self.best_index", "radius = self.base_step + 2 if index == self.best_index", 1)],
    "p8": [("1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= 0.0007:", "1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= 0.0008:", 2),
           ("if self.pscore_all([position]).get(position, 1.0) < 0.0007:", "if self.pscore_all([position]).get(position, 1.0) < 0.0008:", 2)],
    "mg": [("margin = max(4 * local_sigma, 0.01 * (self.samples[b] - self.minimum))", "margin = max(4 * local_sigma, 0.005 * (self.samples[b] - self.minimum))", 1)],
}


def build(names, base=BASE, extra=None):
    s = open(base, encoding="utf-8").read().replace("\r\n", "\n")
    for n in names:
        for old, new, cnt in (P[n] if n in P else extra[n]):
            assert s.count(old) == cnt, (n, old, s.count(old))
            s = s.replace(old, new)
    return s


LT_CALL = ("        if True:\n            selected = self.ppgate(selected)\n",
           "        if True:\n            selected = self.ppgate(selected)\n        selected = self.ltrim(selected)\n", 1)
LT_DEF = '''    def ltrim(self, selected):
        """Cost-aware left trim: reading refine points left of the best costs a second reversal (30)
        plus the round trip; keep only the nearest left points whose miss risk outweighs that cost."""
        smp = self.samples
        b = max(smp, key=lambda x: (smp[x], tuple(-v for v in self.preference(x))))
        if b >= self.current:
            return selected
        left = sorted([x for x in selected if x < b], reverse=True)
        if not left:
            return selected
        ps = self.pscore_all(left)
        pen = lambda k: 200.0 * k if k <= 3 else %(Z)r
        risk = [ps[x] * pen(b - x) * %(K)r for x in left]
        best_j, best_c = len(left), None
        tail = sum(risk)
        for j in range(len(left) + 1):
            cost = (30 + 2 * (b - left[j - 1]) + j) if j else 0
            c = cost + tail
            if best_c is None or c < best_c:
                best_j, best_c = j, c
            if j < len(left):
                tail -= risk[j]
        return {x for x in selected if x >= b} | set(left[:best_j])

    def pscore_all(self, cands):'''


def ltrim(K, Z=2600.0):
    return [LT_CALL, ("    def pscore_all(self, cands):", LT_DEF % {"K": K, "Z": Z}, 1)]


for k in (1.0, 3.0, 10.0, 30.0):
    P["lt%g" % k] = ltrim(k)



NL = chr(10)
for lo, hi, add in [(80, 100, 64), (70, 90, 54), (60, 80, 44), (50, 70, 34), (90, 112, 44)]:
    P["hz%d_%d_%d" % (lo, hi, add)] = [("    LOOKAHEAD_MIN = 90" + NL + "    LOOKAHEAD_MAX = 112", "    LOOKAHEAD_MIN = %d" % lo + NL + "    LOOKAHEAD_MAX = %d" % hi, 1),
                                       ("min(self.LOOKAHEAD_MAX, width + 64))", "min(self.LOOKAHEAD_MAX, width + %d))" % add, 1)]

for t in ("0.001", "0.0013", "0.0018", "0.0025"):
    P["p" + t] = [("1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= 0.0007:", "1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) >= " + t + ":", 2),
                  ("if self.pscore_all([position]).get(position, 1.0) < 0.0007:", "if self.pscore_all([position]).get(position, 1.0) < " + t + ":", 2)]

try:
    from v60x import EXTRA as _X
    P.update(_X)
except ImportError:
    pass

if __name__ == "__main__":
    out = sys.argv[1]
    open(out, "w", encoding="utf-8", newline="\n").write(build(sys.argv[2:]))
    print("yazıldı", out)


