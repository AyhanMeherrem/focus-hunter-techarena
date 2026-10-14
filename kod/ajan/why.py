"""Taramayı hangi kuralın bitirdiğini say (O>=90 kuyruğu ve genel). python why.py sol.py LIBS SEEDS CNT"""
import sys, os, re, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "5_kod"))
import fhx, ev
src = open(sys.argv[1], encoding="utf-8").read()
i = src.index("    def scan(self):"); j = src.index("\n    def ", i + 10)
body = src[i:j].split("\n")
out = []
for k, ln in enumerate(body):
    m = re.match(r"^(\s+)return\s*$", ln)
    if m:
        out.append(f"{m.group(1)}_W[0] = {k}"); out.append(ln)
    else:
        out.append(ln)
# hook stop sources
src2 = src[:i] + "\n".join(out) + src[j:]
src2 = src2.replace("            return \"stop\"\n        return self._hook0(index, value)", "            _W[1] = 'sx'\n            return \"stop\"\n        return self._hook0(index, value)")
src2 = "_W = [None, None]\n" + src2
m = fhx.load("w", src2)
libs = sys.argv[2]; seeds = ev.parse_seeds(sys.argv[3]); cnt = int(sys.argv[4])
C = collections.Counter(); CO = collections.Counter(); OS = collections.defaultdict(float)
for ln_ in libs:
    for f in fhx.LIBS[ln_].FAMILIES:
        for s in seeds:
            for arr in fhx.LIBS[ln_].make(f, s, cnt):
                m._W[0] = None; m._W[1] = None
                r, path = fhx.run(m, arr)
                key = (m._W[0], m._W[1])
                C[key] += 1
                if r[0] > 0:
                    OS[key] += r[4]
                    if r[4] >= 90:
                        CO[key] += 1
for k, v in C.most_common():
    line = body[k[0] - 1].strip()[:90] if k[0] else "-"
    print(f"{str(k):14s} n {v:6d}  O>=90 {CO[k]:5d}  ortO {OS[k] / max(1, v):6.1f}   önceki satır: {line}")
