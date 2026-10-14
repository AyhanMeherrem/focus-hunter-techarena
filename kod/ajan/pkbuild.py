"""PK kapısını bir çözüme ekle. python pkbuild.py base.py gbm_pk.py M T out.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pkfeat

base, gfile, M, T, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
s = open(base, encoding="utf-8").read()
g = open(gfile, encoding="utf-8").read().replace("def gbm_es(", "def gbm_pk(")
i = s.index("def gbm_sx2(x):")
s = s[:i] + g.rstrip("\n") + "\n\n\n" + s[i:]
GATE = '''
    def pkgate(self, index, value):
        """PK (additive): peak-identity expert trained on the true label 'the scan best is the target';
        stop once it is confident and the scan is a few positions past the best."""
        import math
        x = self.sfeat(index, value) + self.pkx(index, value)
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_pk(x))))) > %s
''' % T
j = s.index("    def sgate2(self, index, value):")
s = s[:j] + pkfeat.PKX_SRC.lstrip("\n") + GATE.lstrip("\n") + "\n" + s[j:]
HOOK = "        return self._hook0(index, value)\n"
assert s.count(HOOK) == 1
s = s.replace(HOOK, "        if index - self.best_index >= %d and len(self.forward) >= 9 and self.pkgate(index, value):\n            return \"stop\"\n" % M + HOOK)
open(out, "w", encoding="utf-8").write(s)
compile(s, out, "exec")
print("ok", out)
