"""Adım değişikliğinin vaka çalkantısını hangi durma kuralı yapıyor? why.py mantığıyla iki sürümü karşılaştırır."""
import sys, os, re, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "5_kod"))
import fhx, ev


def inst(path):
    src = open(path, encoding="utf-8").read()
    i = src.index("    def scan(self):"); j = src.index("\n    def ", i + 10)
    body = src[i:j].split("\n"); out = []
    for k, ln in enumerate(body):
        m = re.match(r"^(\s+)return\s*$", ln)
        if m:
            out.append(f"{m.group(1)}_W[0] = {k}"); out.append(ln)
        else:
            out.append(ln)
    s2 = src[:i] + "\n".join(out) + src[j:]
    s2 = s2.replace('            return "stop"\n        if index - self.best_index >= 2 and len(self.forward) >= 9 and self.lgate(index, value):',
                    '            _W[1] = "sx"\n            return "stop"\n        if index - self.best_index >= 2 and len(self.forward) >= 9 and self.lgate(index, value):')
    s2 = s2.replace('self.lgate(index, value):\n            return "stop"', 'self.lgate(index, value):\n            _W[1] = "lsx"\n            return "stop"')
    return fhx.load(path, "_W = [None, None]\n" + s2), body


A, bodyA = inst(sys.argv[1]); B, bodyB = inst(sys.argv[2])
C = collections.Counter()
for ln in sys.argv[3]:
    for f in fhx.LIBS[ln].FAMILIES:
        for s in ev.parse_seeds(sys.argv[4]):
            for arr in fhx.LIBS[ln].make(f, s, int(sys.argv[5])):
                A._W[:] = [None, None]; ra, _ = fhx.run(A, arr); ka = tuple(A._W)
                B._W[:] = [None, None]; rb, _ = fhx.run(B, arr); kb = tuple(B._W)
                if (ra[0] > 0) != (rb[0] > 0):
                    C[("KAYIP" if ra[0] > 0 else "KURT", ka, kb)] += 1
for k, v in C.most_common(25):
    print(v, k[0], "ref:", k[1], bodyA[k[1][0] - 1].strip()[:60] if k[1][0] else "-", "| yeni:", k[2], bodyB[k[2][0] - 1].strip()[:60] if k[2][0] else "-")
