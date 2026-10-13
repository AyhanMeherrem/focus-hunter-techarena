"""Hookable v26: every post-peak scan step asks self.hook(index, value) for an action
("stop" = stop now, "go" = veto any stop rule this step, None = default v26 behaviour).
pfeat() computes the online feature vector used by the learned perception policy."""
import types
import gen2, sweep22

BASE = dict(sweep22.X5, RHO=0.7)

FEAT_CODE = '''
    def hook(self, index, value):
        return None

    def pfeat(self, index, value):
        import math
        fw = self.forward
        b = self.best_index; bv = self.best_value
        fl = self.floor_level()
        height = max(bv - fl, 1.0)
        right = [v for x, v in fw if x > b]
        left = [v for x, v in fw if x < b]
        vmin_r = min(right) if right else bv
        # half-height width of the best (relative to robust floor)
        k = next(i for i, (x, _) in enumerate(fw) if x == b)
        lo = hi = k
        while lo > 0 and fw[lo - 1][1] - fl >= 0.5 * height:
            lo -= 1
        while hi + 1 < len(fw) and fw[hi + 1][1] - fl >= 0.5 * height:
            hi += 1
        width = max(fw[hi][0] - fw[lo][0], self.base_step)
        bg = sorted(v for x, v in fw if abs(x - b) > 3 * self.max_step) or sorted(v for _, v in fw)
        med = bg[len(bg) // 2]
        mad = 1.4826 * sorted(abs(v - med) for v in bg)[len(bg) // 2] or 1.0
        sig = _sigma(fw) or 1.0
        d = index - b
        # bumps after the best: local maxima in the right part
        rp = [(x, v) for x, v in fw if x > b]
        bumps = sum(1 for i in range(1, len(rp) - 1) if rp[i][1] > rp[i - 1][1] and rp[i][1] >= rp[i + 1][1])
        slope3 = (fw[-1][1] - fw[-3][1]) / height if len(fw) >= 3 else 0.0
        return [1.0,
                d / width, min(d / 100.0, 3.0),
                (bv - value) / height, (value - vmin_r) / height,
                math.log1p(max(bv - fl, 0) / max(fl, 1)), math.log(max(bv, 1) / max(med, 1)),
                math.log1p((bv - (min(left) if left else bv)) / mad), 1.0 if self.unique_peak(False) else 0.0,
                index / self.length, (self.length - 1 - index) / self.length,
                min(sig / height, 2.0), slope3, float(bumps), (bv - (min(left) if left else bv)) / height,
                min(width / 50.0, 4.0)]
'''
FEAT_NAMES = ["bias", "d_w", "d100", "fall", "rebound", "logdom", "logmed", "logzl", "uniq", "pos", "remain",
              "sig_h", "slope3", "bumps", "leftrise", "width50"]


def hooked_source(p=None, policy_code=None):
    s = gen2.source(p or BASE)
    s = gen2._rep(s, "    def unique_peak(self, use_cap=True):", FEAT_CODE + "\n    def unique_peak(self, use_cap=True):")
    anchor = "            contrast = self.best_value - self.minimum\n"
    i = s.index("    def scan(self):"); j = s.index("    def fill_here", i)
    body = s[i:j]
    assert body.count(anchor) == 1
    body = body.replace(anchor, anchor + "            act = self.hook(index, value) if (distance > 0 and len(self.forward) >= 9) else None\n"
                                         "            if act == \"stop\":\n                return\n")
    out = []; seen = 0
    for ln in body.split("\n"):
        if ln.strip() == "return":
            seen += 1
            ind = ln[:len(ln) - len(ln.lstrip())]
            if seen >= 2 and not out[-1].strip().startswith('if act == "stop"'):
                out.append(f'{ind}if act != "go":')
                out.append(f"{ind}    return")
                continue
        out.append(ln)
    s = s[:i] + "\n".join(out) + s[j:]
    if policy_code:
        s = gen2._rep(s, "    def hook(self, index, value):\n        return None\n", policy_code)
    return s


def load(src, name="m"):
    m = types.ModuleType(name); exec(compile(src, name, "exec"), m.__dict__); return m
