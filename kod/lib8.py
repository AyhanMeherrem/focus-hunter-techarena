"""lib8: platform-signature regime (found by regime.py): a broad hump, then the real peak
120-220 samples later, on case15 texture. On these curves v41 wins while every early stop
probe that lost on the platform (v43b, v42a) zeroes the case."""
import random
import regime

def _fam(sep, w1):
    def f(r):
        p = regime.draw(r); p["sep"] = sep if sep else r.choice([120, 160, 220]); p["w1"] = w1 if w1 else r.choice([40, 80])
        return regime.curve(r, p)
    return f

FAMILIES = {
    "H_far120": _fam(120, None), "H_far160": _fam(160, None), "H_far220": _fam(220, None),
    "H_broad40": _fam(None, 40), "H_broad80": _fam(None, 80),
}

def make(family, seed, count):
    r = random.Random(f"lib8:{family}:{seed}")
    return [FAMILIES[family](r) for _ in range(count)]
