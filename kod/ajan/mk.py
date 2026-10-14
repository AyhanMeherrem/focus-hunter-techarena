"""Varyant üreteci: v45 kaynağına adlandırılmış metin yamaları uygular.

python mk.py ad yama1 yama2 ...   -> ../varyantlar/ad.py
Yamalar: PATCHES sözlüğü; 'fth=0.75' gibi parametreli olanlar da var.
"""
import os, sys

KOD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(KOD))
SRC = os.environ.get("MKSRC") or os.path.join(ROOT, "1_gonderim", "solution_v45_fgate_pgate.py")
OUTD = os.path.join(os.path.dirname(KOD), "varyantlar")
os.makedirs(OUTD, exist_ok=True)

FG_CALL = "if target - index > 1 and self.fgate(index, value, target):"
PG_SEL = "        if True:\n            selected = self.ppgate(selected)"
PG_POS = "if self.pscore_all([position]).get(position, 1.0) < 0.0007:"
AST = "if 1 and d >= 2 and d <= 999 and f[5] >= 0.4:"
FTH = "return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= 0.65"


def sub(src, a, b, count=None):
    n = src.count(a)
    assert n > 0, f"yama bulunamadı: {a[:60]!r}"
    if count is not None:
        assert n == count, (a[:60], n)
    return src.replace(a, b)


def apply(src, p):
    if p == "foff":            # F-kapısı kapalı: v44 dolgu kuralı
        return sub(src, FG_CALL, "if target - index > 1 and self.fill_here(index, value, target):", 1)
    if p == "poff":            # P-kapısı kapalı
        src = sub(src, PG_SEL, "        if False:\n            selected = self.ppgate(selected)", 1)
        return sub(src, PG_POS, "if False:", 2)
    if p == "astoff":          # v44 erken durma topluluğu kapalı (v43a tabanı)
        return sub(src, AST, "if 0 and d >= 2 and d <= 999 and f[5] >= 0.4:", 1)
    if p.startswith("fth="):   # F-kapısı eşiği
        return sub(src, FTH, FTH.replace("0.65", p[4:]), 1)
    if p.startswith("pth="):   # P-kapısı eşiği
        src = sub(src, ">= 0.0007:", ">= " + p[4:] + ":")
        return sub(src, "< 0.0007:", "< " + p[4:] + ":")
    if p in EXTRA:
        for a, b in EXTRA[p]:
            src = sub(src, a, b)
        return src
    raise KeyError(p)


EXTRA = {}  # deney yamaları (aşağıda diğer modüllerden eklenir)


def build(name, patches, src=None):
    src = src if src is not None else open(SRC, encoding="utf-8").read()
    for p in patches:
        src = apply(src, p)
    out = os.path.join(OUTD, name + ".py")
    open(out, "w", encoding="utf-8", newline="\n").write(src)
    return out


if __name__ == "__main__":
    try:
        from patches import EXTRA as _E
        EXTRA.update(_E)
    except ImportError:
        pass
    print(build(sys.argv[1], sys.argv[2:]))
