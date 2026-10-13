"""Parametric candidate generator around solution_v14_h05e.py (platform 1643.3)
and a fast calibrated evaluator."""
import hashlib, json, sys, types
import numpy as np
from multiprocessing import Pool
import lib2
from sim import judge

BASE_FILE = "solution_v14_h05e.py"
DEFAULTS = dict(HDOM=0.5, EDOM=0.5, EXTH=1.0, EXRHO=0.5, EXSIG=20, ENV=184,
                LHMIN=80, LHMAX=104, FLOORMULT=2, DECL=0.12, SCANLIM=175, ARCH=(), UNIQ=2.0, UNIQSIG=8, UNIQCAP=None, HDOMHI=1.0, FILLDOM=0.3, FILLCONC=0.85, FILLBAND=0.35, FILLCAP=40, R1K=2, FILLGAIN=0.12, PRUNESIG=6, PRUNEFRAC=0.02, FILLMINLEN=5, FILLGUARD=0, FILLCLIMBMAX=0, POSTFILL=1, UEXSIG=20, UEXRHO=0.5, LEXSIG=10, LEXFRAC=0.03, LEXMIN=5, LEXCONSEC=0, FLOORQ=0.0, FLOORMODE=0, FLOOREXCL=0, ROBEXITKEEP=0)

INJECT = '''def RunMotor(idx):
    # Use the harness-injected run_motor (starter-kit main.py) when present;
    # otherwise speak the stdin/stdout protocol directly.
    injected = globals().get("run_motor")
    if callable(injected):
        return int(injected(idx))
    print(idx, flush=True)'''


def _rep(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def source(p):
    q = dict(DEFAULTS); q.update(p)
    s = open(BASE_FILE).read()
    s = _rep(s, '''def RunMotor(idx):
    print(idx, flush=True)''', INJECT)
    s = _rep(s, "    SCAN_LIMIT = 175\n", f"    SCAN_LIMIT = {q['SCANLIM']}\n")
    s = _rep(s, "    LOOKAHEAD_MIN = 80\n", f"    LOOKAHEAD_MIN = {q['LHMIN']}\n")
    s = _rep(s, "    LOOKAHEAD_MAX = 104\n", f"    LOOKAHEAD_MAX = {q['LHMAX']}\n")
    s = _rep(s, "                return int(2*self.max_step)", f"                return int({q['FLOORMULT']}*self.max_step)")
    s = _rep(s, "if meaningful and (self.best_value - self.minimum >= 0.5 * max(self.minimum, 1)) and distance >= self.horizon() and not_rising:",
             f"if meaningful and (self.best_value - self.minimum >= {q['HDOM']} * max(self.minimum, 1)) and distance >= self.horizon() and not_rising:")
    s = _rep(s, "decline >= max(0.12, 3 * relative_variation)", f"decline >= max({q['DECL']}, 3 * relative_variation)")
    s = _rep(s, "                    and height >= 1.0 * max(floor_ref, 1)", f"                    and height >= {q['EXTH']} * max(floor_ref, 1)")
    s = _rep(s, "                    and height >= 20 * _sigma(self.forward)", f"                    and height >= {q['EXSIG']} * _sigma(self.forward)")
    s = _rep(s, "                    and value <= floor_ref + 0.5 * height):", f"                    and value <= floor_ref + {q['EXRHO']} * height):")
    s = _rep(s, "if meaningful and (self.best_value - self.minimum >= 0.5 * max(self.minimum, 1)) and index + step - self.best_index > 184:",
             f"if meaningful and (self.best_value - self.minimum >= {q['EDOM']} * max(self.minimum, 1)) and index + step - self.best_index > {q['ENV']}:")
    for arch in q["ARCH"]:
        fn = ARCHS[arch]
        s = fn(s, q) if fn.__code__.co_argcount == 2 else fn(s)
    tag = json.dumps({k: q[k] for k in sorted(q) if q[k] != DEFAULTS[k]}, default=list)
    i = s.index('"""Focus Hunter'); j = s.index('\n', i)
    s = s[:i] + f'"""Focus Hunter candidate (v14_h05e + {tag})' + s[j:]
    return s


ARCHS = {}


def _arch_leftrise(s):
    """Dominance measured by the rise on the LEFT of the best: a decaying
    start or a boundary maximum has no left rise and is not a peak."""
    import re
    s, k = re.subn(r"\(self\.best_value - self\.minimum >= ([0-9.]+) \* max\(self\.minimum, 1\)\)",
                   r"self.dominant(\1)", s)
    assert k == 2, k
    s, k = re.subn(r"                    and height >= ([0-9.]+) \* max\(floor_ref, 1\)",
                   r"                    and min(height, self.left_rise()) >= \1 * max(floor_ref, 1)", s)
    assert k == 1, k
    s = _rep(s, """    def features(self):""", """    def left_rise(self):
        left = [v for x, v in self.forward if x < self.best_index]
        return self.best_value - min(left) if left else 0

    def dominant(self, level):
        floor = max(self.minimum, 1)
        return (self.best_value - self.minimum >= level * floor
                and self.left_rise() >= level * floor)

    def features(self):""")
    return s


ARCHS["leftrise"] = _arch_leftrise


def _arch_uniq(s, q):
    """Envelope also stops for a unique, left-risen peak that is not dominant
    over the floor: low-contrast main peaks stand out from texture bumps."""
    import re
    m = re.search(r"            if meaningful and (.+?) and index \+ step - self\.best_index > (\d+):", s)
    assert m, "envelope line"
    line = m.group(0)
    new = f"            if meaningful and ({m.group(1)} or self.unique_peak()) and index + step - self.best_index > {m.group(2)}:"
    s = _rep(s, line, new)
    s = _rep(s, """    def features(self):""", f"""    def unique_peak(self, use_cap=True):
        \"\"\"Best has a real left rise and dwarfs every other local maximum.\"\"\"
        left = [v for x, v in self.forward if x < self.best_index]
        if not left:
            return False
        sigma = _sigma(self.forward)
        if self.best_value - min(left) < {q['UNIQSIG']} * sigma:
            return False
        pts = self.forward
        guard = 3 * self.max_step
        second = self.minimum
        for k in range(1, len(pts) - 1):
            x, v = pts[k]
            if abs(x - self.best_index) > guard and v >= pts[k - 1][1] and v >= pts[k + 1][1]:
                second = max(second, v)
        cap = {q['UNIQCAP']}
        if use_cap and cap is not None and self.best_value - self.minimum >= cap * max(self.minimum, 1):
            return False
        return self.best_value - self.minimum >= {q['UNIQ']} * max(second - self.minimum, 1)

    def features(self):""")
    return s


ARCHS["uniq"] = _arch_uniq


def _arch_bstart(s):
    """A best still sitting on the very first sample is a boundary maximum
    (decaying start), not a peak: no horizon, envelope or dominant exit."""
    import re
    s, k = re.subn(r"            if meaningful and \(", "            if meaningful and self.best_index > 0 and (", s)
    assert k == 2, k
    s = _rep(s, "            if (distance > 0 and len(self.forward) >= 9\n",
             "            if (distance > 0 and len(self.forward) >= 9 and self.best_index > 0\n")
    return s


ARCHS["bstart"] = _arch_bstart


def _arch_uniqh(s, q):
    """Horizon stop only for a clearly dominant peak, or a moderately
    dominant one that is also unique (texture bumps and decaying starts are
    neither). Requires the uniq architecture for unique_peak()."""
    import re
    m = re.search(r"            if meaningful and \(self\.best_value - self\.minimum >= ([0-9.]+) \* max\(self\.minimum, 1\)\) and distance >= self\.horizon\(\) and not_rising:", s)
    assert m, "horizon line"
    h = m.group(1)
    new = ("            if meaningful and ((self.best_value - self.minimum >= " + str(q["HDOMHI"]) + " * max(self.minimum, 1))"
           " or ((self.best_value - self.minimum >= " + h + " * max(self.minimum, 1)) and self.unique_peak(False)))"
           " and distance >= self.horizon() and not_rising:")
    return _rep(s, m.group(0), new)


ARCHS["uniqh"] = _arch_uniqh


def _arch_bsafe(s):
    """Boundary safety: while the best is still the very first sample (a
    decaying start or a target at the near end), horizon and envelope keep
    the platform-proven v14_h05e rule (0.5 floor). New gates apply only to
    real local maxima."""
    import re
    old_rule = "(self.best_index == 0 and self.best_value - self.minimum >= 0.5 * max(self.minimum, 1))"
    m = re.search(r"            if meaningful and (.+) and distance >= self\.horizon\(\) and not_rising:", s)
    assert m
    s = _rep(s, m.group(0), f"            if meaningful and ({old_rule} or ({m.group(1)})) and distance >= self.horizon() and not_rising:")
    m = re.search(r"            if meaningful and (.+) and index \+ step - self\.best_index > (\d+):", s)
    assert m
    s = _rep(s, m.group(0), f"            if meaningful and ({old_rule} or ({m.group(1)})) and index + step - self.best_index > {m.group(2)}:")
    return s


ARCHS["bsafe"] = _arch_bsafe


def _arch_bsafe2(s):
    """Boundary safety by left rise: a best whose rise from its left side is
    below half a floor (decaying start, monotone decline, flat boundary) keeps
    the platform-proven v14_h05e rule; new gates only for real peaks."""
    s = _arch_bsafe(s)
    s = s.replace("(self.best_index == 0 and self.best_value - self.minimum >= 0.5 * max(self.minimum, 1))",
                  "(self.small_left_rise() and self.best_value - self.minimum >= 0.5 * max(self.minimum, 1))")
    s = _rep(s, """    def features(self):""", """    def small_left_rise(self):
        left = [v for x, v in self.forward if x < self.best_index]
        rise = self.best_value - min(left) if left else 0
        return rise < 0.5 * max(self.minimum, 1)

    def features(self):""")
    return s


ARCHS["bsafe2"] = _arch_bsafe2


def _arch_uniqnm(s):
    """Envelope for unique peaks even when the trend is not 'meaningful'
    (very low contrast: relative variation stays high, so no stop rule ever
    fired and the scan ran past the peak by 200+)."""
    import re
    m = re.search(r"            if meaningful and (.+) and index \+ step - self\.best_index > (\d+):", s)
    assert m
    new = (f"            if ((meaningful and {m.group(1)}) or (not meaningful and self.unique_peak()))"
           f" and index + step - self.best_index > {m.group(2)}:")
    return _rep(s, m.group(0), new)


ARCHS["uniqnm"] = _arch_uniqnm


def _arch_uniqlo(s):
    """Horizon also for unique peaks below the 0.5-floor dominance (requires
    uniqh): a unique low-contrast peak is stopped at the horizon, not at
    best+184."""
    s = _rep(s, " or ((self.best_value - self.minimum >= 0.5 * max(self.minimum, 1)) and self.unique_peak(False)))",
             " or self.unique_peak(False))")
    return s


ARCHS["uniqlo"] = _arch_uniqlo


def _arch_crestfill(s, q):
    """Crest fill on the way out + one-reversal park.

    While climbing a substantial peak that has started to decelerate, and just
    past its top, the indices between coarse samples are measured as the motor
    passes over them (no extra travel). Fill values never enter the scan
    statistics, so every stop decision is unchanged. At the end, if the overall
    raw maximum has its +-R1K neighbourhood fully measured, the motor moves
    straight left to it: one reversal, no left verification sweep."""
    s = _rep(s, "    def measure(self, index, force=False):", "    def measure(self, index, force=False, quiet=False):")
    s = _rep(s, "        self.samples[index] = value\n        self.minimum = value if",
             "        self.samples[index] = value\n        if quiet:\n            self.fills[index] = value\n            return value\n        self.minimum = value if")
    s = _rep(s, "        self.samples = {}\n", "        self.samples = {}\n        self.fills = {}\n")
    s = _rep(s, "            if index == self.length - 1 or self.queries >= self.SCAN_LIMIT:",
             "            if (index == self.length - 1 or self.queries - len(self.fills) >= self.SCAN_LIMIT\n                    or self.queries >= self.QUERY_LIMIT - 12):")
    s = _rep(s, "            index = min(self.length - 1, index + step)\n\n    def candidates",
             """            target = min(self.length - 1, index + step)
            if target - index > 1 and self.fill_here(index, value, target):
                for position in range(index + 1, target):
                    self.measure(position, quiet=True)
            index = target

    def fill_here(self, index, value, target):
        if len(self.forward) < """ + str(q["FILLMINLEN"]) + """ or len(self.fills) + (target - index - 1) > """ + str(q["FILLCAP"]) + """:
            return False
        if self.queries + (target - index - 1) > self.QUERY_LIMIT - 14:
            return False
        if """ + str(q["FILLGUARD"]) + """ == 1:
            # never let fills starve the coarse scan of the rest of the array
            rest = (self.length - 1 - target) // max(1, self.base_step) + 1
            if self.queries + (target - index - 1) + rest + 20 > self.QUERY_LIMIT:
                return False
        if """ + str(q["FILLGUARD"]) + """ == 3:
            # keep enough queries to finish the array at the coarse pace so far
            pace = max(1.0, index / max(1, len(self.forward) - 1))
            rest = (self.length - 1 - target) / pace
            if self.queries + (target - index - 1) + rest + 20 > self.QUERY_LIMIT:
                return False
        if """ + str(q["FILLGUARD"]) + """ == 2:
            # progress-proportional budget: queries may not run ahead of the
            # share of the array already covered
            share = target / max(1, self.length - 1)
            if self.queries + (target - index - 1) > 0.85 * self.QUERY_LIMIT * share + 10:
                return False
        floor = max(self.minimum, 1)
        height = self.best_value - self.minimum
        if height < """ + str(q["FILLDOM"]) + """ * floor:
            return False
        if index == self.best_index:
            climb_max = """ + str(q["FILLCLIMBMAX"]) + """
            if climb_max and getattr(self, "climb_fills", 0) >= climb_max:
                return False
            a, b, c = self.forward[-3:]
            if not (a[0] < b[0] < c[0]):
                return False
            s1 = (b[1] - a[1]) / (b[0] - a[0])
            s2 = (c[1] - b[1]) / (c[0] - b[0])
            gain = (c[1] - b[1]) / max(height, 1)
            ok = s1 > 0 and (s2 < """ + str(q["FILLCONC"]) + """ * s1 or gain < """ + str(q["FILLGAIN"]) + """)
            if ok:
                self.climb_fills = getattr(self, "climb_fills", 0) + 1
            return ok
        self.climb_fills = 0
        if not """ + str(q["POSTFILL"]) + """:
            return False
        return index > self.best_index and value >= self.best_value - """ + str(q["FILLBAND"]) + """ * height

    def r1_park(self):
        b = max(self.samples, key=lambda x: (self.samples[x], tuple(-v for v in self.preference(x))))
        if b >= self.current or abs(b - self.best_index) > 3 * self.max_step:
            return False
        k = """ + str(q["R1K"]) + """
        for x in range(max(0, b - k), min(self.length - 1, b + k) + 1):
            if x not in self.samples:
                return False
        self.measure(b, force=True)
        return True

    def candidates""")
    s = _rep(s, "    def refine(self):\n", "    def refine(self):\n        if self.fills and self.r1_park():\n            return\n")
    s = _rep(s, "        # Descending visits share a single reversal; final choice is raw.\n        for position in sorted(selected, reverse=True):\n            self.measure(position)\n        if self.current != self.best_index:",
             "        # Descending visits share a single reversal; final choice is raw.\n        for position in sorted(selected, reverse=True):\n            self.measure(position)\n        for position, value in self.fills.items():\n            if value > self.best_value or (value == self.best_value and self.preference(position) < self.preference(self.best_index)):\n                self.best_index, self.best_value = position, value\n        if self.current != self.best_index:")
    return s


ARCHS["crestfill"] = _arch_crestfill


def _arch_localfinish(s, q):
    """Replace the one-reversal park by a minimal local verification: measure
    only the missing +-R1K neighbours of the running raw maximum (right side
    first, on the way left), repeat until the maximum's neighbourhood is
    complete, then park. Requires crestfill."""
    i = s.index("    def r1_park(self):"); j = s.index("    def candidates", i)
    body = """    def r1_park(self):
        def top():
            return max(self.samples, key=lambda x: (self.samples[x], tuple(-v for v in self.preference(x))))
        b = top()
        if abs(b - self.best_index) > 3 * self.max_step:
            return False
        k = """ + str(q["R1K"]) + """
        for _ in range(6):
            b = top()
            miss = [x for x in range(max(0, b - k), min(self.length - 1, b + k) + 1) if x not in self.samples]
            if not miss or self.queries + len(miss) > self.QUERY_LIMIT - 2:
                break
            for x in sorted(miss, reverse=True):
                self.measure(x)
        b = top()
        if self.current != b:
            self.measure(b, force=True)
        return True

"""
    return s[:i] + body + s[j:]


ARCHS["localfinish"] = _arch_localfinish


def _arch_cfsafe(s):
    """Safe one-reversal park (requires crestfill): always compute the full v15
    verification plan; take the one-reversal path only when, thanks to the
    fills, no planned point lies left of the overall raw maximum."""
    s = _rep(s, "    def refine(self):\n        if self.fills and self.r1_park():\n            return\n", "    def refine(self):\n")
    s = _rep(s, "        # Descending visits share a single reversal; final choice is raw.\n",
             """        if self.fills:
            b = max(self.samples, key=lambda x: (self.samples[x], tuple(-v for v in self.preference(x))))
            if b < self.current and all(x > b for x in selected):
                for position in sorted(selected, reverse=True):
                    self.measure(position)
                b = max(self.samples, key=lambda x: (self.samples[x], tuple(-v for v in self.preference(x))))
                self.measure(b, force=True)
                return
        # Descending visits share a single reversal; final choice is raw.
""")
    return s


ARCHS["cfsafe"] = _arch_cfsafe


def _arch_cfprune(s, q):
    """Safe one-reversal park with dominance pruning (requires crestfill and
    cfsafe): a planned point left of the raw maximum is dropped when both its
    nearest measured neighbours lie clearly below the maximum (by
    max(6 sigma, 2% of the height)); noisy curves keep the full plan."""
    s = _rep(s, "            if b < self.current and all(x > b for x in selected):",
             """            import bisect
            xs = sorted(self.samples)
            d2 = []
            for x in xs:
                if x - 1 in self.samples and x + 1 in self.samples:
                    d2.append(self.samples[x + 1] - 2 * self.samples[x] + self.samples[x - 1])
            if len(d2) >= 5:
                c = _median(d2)
                local_sigma = 1.4826 * _median([abs(t - c) for t in d2]) / 6 ** 0.5
            else:
                local_sigma = _sigma(self.forward)
            margin = max(__PRUNESIG__ * local_sigma, __PRUNEFRAC__ * (self.samples[b] - self.minimum))
            def dominated(x):
                k = bisect.bisect_left(xs, x)
                if k == 0 or k >= len(xs):
                    return False
                return max(self.samples[xs[k - 1]], self.samples[xs[k]]) < self.samples[b] - margin
            kept = {x for x in selected if x > b or not dominated(x)}
            if b < self.current and all(x > b for x in kept):
                selected = kept""")
    return s.replace("__PRUNESIG__", str(q["PRUNESIG"])).replace("__PRUNEFRAC__", str(q["PRUNEFRAC"]))


ARCHS["cfprune"] = _arch_cfprune


def _arch_uexit(s, q):
    """Unique-peak exit (requires uniq): the dominant-peak exit generalised
    to peaks that are not tall against the floor but dwarf every other bump.
    Once such a peak is behind the scan and the curve has fallen back to
    min + UEXRHO * height, stop instead of waiting for the horizon."""
    s = _rep(s, "            if contrast == 0 and distance >= 160:\n",
             "            if (distance > 0 and len(self.forward) >= 9 and self.unique_peak(False)\n"
             "                    and height >= " + str(q["UEXSIG"]) + " * _sigma(self.forward)\n"
             "                    and value <= floor_ref + " + str(q["UEXRHO"]) + " * height):\n"
             "                return\n"
             "            if contrast == 0 and distance >= 160:\n")
    return s


ARCHS["uexit"] = _arch_uexit


def _arch_lexit(s, q):
    """Local-noise exit (requires crestfill, uniq): once the crest has been
    sampled densely, the true pixel noise is known from unit-spaced triples.
    For a dominant or unique peak, a drop of max(LEXSIG * local sigma,
    LEXFRAC * height) below the best is conclusive evidence that the top is
    behind: stop at once instead of waiting for the ratio fall-back."""
    s = _rep(s, "    def fill_here(self, index, value, target):",
             """    def local_sigma(self, around, radius=40):
        d2 = []
        for x in range(around - radius, around + radius + 1):
            if x - 1 in self.samples and x in self.samples and x + 1 in self.samples:
                d2.append(self.samples[x + 1] - 2 * self.samples[x] + self.samples[x - 1])
        if len(d2) < """ + str(q["LEXMIN"]) + """:
            return None
        c = _median(d2)
        return 1.4826 * _median([abs(t - c) for t in d2]) / 6 ** 0.5

    def fill_here(self, index, value, target):""")
    s = _rep(s, "            if contrast == 0 and distance >= 160:\n",
             "            if distance > 0 and self.fills and len(self.forward) >= 9:\n"
             "                lsig = self.local_sigma(self.best_index)\n"
             "                if (lsig is not None and height >= 20 * _sigma(self.forward)\n"
             "                        and (height >= 1.0 * max(floor_ref, 1) or self.unique_peak(False))\n"
             "                        and self.best_value - value >= max(" + str(q["LEXSIG"]) + " * lsig, " + str(q["LEXFRAC"]) + " * height)\n"
             "                        and (not " + str(q["LEXCONSEC"]) + " or (len(self.forward) >= 2 and self.forward[-2][0] > self.best_index\n"
             "                             and self.best_value - self.forward[-2][1] >= max(" + str(q["LEXSIG"]) + " * lsig, " + str(q["LEXFRAC"]) + " * height)\n"
             "                             and value <= self.forward[-2][1]))):\n"
             "                    return\n"
             "            if contrast == 0 and distance >= 160:\n")
    return s


ARCHS["lexit"] = _arch_lexit


def _arch_robfloor(s, q):
    """Robust floor for stop decisions: dominance, uniqueness and the
    dominant-exit fall-back use a low quantile of the coarse samples instead
    of the single lowest one (real texture has deep narrow dips that make a
    texture bump look dominant). Apply after the other architectures."""
    lines = s.split("\n")
    out = []
    in_unique = False
    for ln in lines:
        st = ln.strip()
        if st.startswith("def unique_peak"):
            in_unique = True
        elif st.startswith("def ") and in_unique:
            in_unique = False
        if in_unique:
            ln = ln.replace("second = self.minimum", "second = self.floor_level()")
            ln = ln.replace("self.best_value - self.minimum", "self.best_value - self.floor_level()")
            ln = ln.replace("max(self.minimum, 1)", "max(self.floor_level(), 1)")
            ln = ln.replace("max(second - self.minimum, 1)", "max(second - self.floor_level(), 1)")
        if ("distance >= self.horizon()" in ln or "index + step - self.best_index >" in ln) and "self.minimum" in ln:
            ln = ln.replace("self.best_value - self.minimum", "self.best_value - self.floor_level()").replace("max(self.minimum, 1)", "max(self.floor_level(), 1)")
        if st == "floor_ref = self.minimum" and not q["ROBEXITKEEP"]:
            ln = ln.replace("self.minimum", "self.floor_level()")
        if q["ROBEXITKEEP"] and st.startswith("and height >= ") and "max(floor_ref, 1)" in st:
            ln = ln.replace("and height >= ", "and self.best_value - self.floor_level() >= ").replace("max(floor_ref, 1)", "max(self.floor_level(), 1)")
        out.append(ln)
    s = "\n".join(out)
    s = _rep(s, "    def unique_peak(self", """    def floor_level(self):
        mode = """ + str(q["FLOORMODE"]) + """
        excl = """ + str(q["FLOOREXCL"]) + """
        pts = self.forward
        if excl:
            far = [(x, v) for x, v in pts if abs(x - self.best_index) > excl * self.max_step]
            if len(far) >= 5:
                pts = far
        if len(pts) < 5:
            return self.minimum
        if mode == 1:
            vals = [v for _, v in pts]
            med3 = [sorted(vals[k - 1:k + 2])[1] for k in range(1, len(vals) - 1)]
            return min(med3) if med3 else self.minimum
        ys = sorted(v for _, v in pts)
        return ys[min(len(ys) - 1, int(len(ys) * """ + str(q["FLOORQ"]) + """))]

    def unique_peak(self""")
    return s


ARCHS["robfloor"] = _arch_robfloor


def name_of(p):
    q = dict(DEFAULTS); q.update(p)
    return "g_" + hashlib.md5(json.dumps({k: q[k] for k in sorted(q)}, default=list).encode()).hexdigest()[:8]


def write(p, path=None):
    path = path or f"cand/solution_{name_of(p)}.py"
    open(path, "w").write(source(p))
    return path


_MODS = {}


def _load(path):
    if path not in _MODS:
        m = types.ModuleType(path); exec(compile(open(path).read(), path, "exec"), m.__dict__); _MODS[path] = m
    return _MODS[path]


def _job(args):
    path, fam, seed, count = args
    m = _load(path)
    return path, fam, [judge(a, m)["score"] for a in lib2.make(fam, seed, count)]


def score_matrix(paths, seed=77, count=40, procs=2):
    fams = list(lib2.FAMILIES)
    M = np.zeros((len(paths), len(fams)))
    with Pool(procs) as pool:
        for p, f, sc in pool.imap_unordered(_job, [(p, f, seed, count) for p in paths for f in fams], chunksize=2):
            M[paths.index(p), fams.index(f)] = np.mean(sc)
    return M, fams
