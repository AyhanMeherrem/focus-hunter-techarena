"""Patch generator on top of the v20 champion (platform 2036.4).

Patches (all off by default -> byte-identical v20):
  MEDK   : median-dominance guard. Value-based stops (horizon, dominant exit,
           unique exit, envelope) additionally need best - median >= MEDK*median,
           the median being taken over coarse samples away from the best. A low
           tail (dropouts, dark start, deep dips) can no longer make a bump that
           barely clears the typical background look dominant.
  MEDKU  : the same guard for the uniqueness-based stops (usually much smaller).
  DROPF  : dropout guard. A coarse sample below DROPF * median(last 5 samples)
           is suspicious: it may not trigger a fall-back stop on its own.
  DROPMIN: suspicious samples do not lower the running minimum either.
"""
import json, hashlib

BASE = "solution_v20_sampiyon.py"
DEF = dict(SAB="", DOMOFF=0, UEXOFF=0, NORISE=0, PRFRAC=0.0, LOGFILL=0, LOGFB=0, LOGFL=0, RHOQ=0.5, RHOSIG=0.0, RHOMED=0, RHOCONS=1, TEXFAR=0, TFZL=9, TFRT=2.3, TFSTEP=1.0, EBSIG=0.0, EBX=0.0, EBPOS=120, EBD=3, EBN=2, SIGSKIP=0, SIGSK="", SIGBG="", SIGBGX=3, DEADTOL=0.0, DEADFAST=0.0, PRUNERIGHT=0, PRUNEALL=0, PRUNEFIT=0.0, PRUNEFITW=2.0, FILLV=0.0, FILLVMODE=0, PACEMODE=1, DEAD=0, PACE=0, PACEMAX=2.0, ASYM=0.0, ASYMD=60, HZL=0.0, HRT=2.0, RHOHI=0.0, DOMHI=3.0, RHOLO=0.0, DOMLO=1.5, FX=0.0, FXPOS=1.0, FXK=0.6, FXN=5, FXCONS=1, TEXDIST=0, TEXWK=0.0, TEXWIDE=0, TEXLOC=0.0, TEXZL=0.0, TEXRT=2.1, TEXRULES="d", TEXLW=8, MEDSHAPEL=0.0, LHMIN=80, LHMAX=104, SIGNIF=4, FLOORMK=6, NEARTOP=2, FLOORQ=0.05, FLOOREXCL=3, NEARZONE=20, HWADD=64, DECL=0.12, RHO=0.8, ENV=184, FILLCAP=40, FILLGAIN=0.12, FILLCONC=0.95, PRUNESIG=4, PRUNEFRAC=0.01, MEDSHAPE=0, MEDSHAPEF=0.85, DROPP=None, MEDOR=0, EARLYK=0, EARLYSIG=4, EARLYFRAC=0.0, FAILSAFE=0, MEDKE=None, MEDMONO=0, MEDW=0, DEXSIG=20, UXSIG=60, UXRHO=0.7, FAST=0, FASTM=6, FASTK=5, FASTD=2, FASTMULT=2, DROPMODE=0, DEXTH=1.0, MEDKX=None, MEDK=0.0, MEDKU=0.0, MEDEXCL=3, MEDMODE=0, MEDREG=0.25, MEDQ=0.5, DROPF=0.0, DROPMIN=0)


def _rep(s, a, b, cnt=1):
    assert s.count(a) == cnt, (a, s.count(a))
    return s.replace(a, b)


H = "            if meaningful and ((self.best_value - self.floor_level() >= 1.0 * max(self.floor_level(), 1)) or self.unique_peak(False)) and distance >= self.horizon() and not_rising:\n"
D = "            if (distance > 0 and len(self.forward) >= 9\n                    and self.best_value - self.floor_level() >= 1.0 * max(self.floor_level(), 1)\n"
UX = "            if (distance > 0 and len(self.forward) >= 9 and self.unique_peak(False)\n"
E = "            if ((meaningful and ((self.best_value - self.floor_level() >= 1.0 * max(self.floor_level(), 1)) or self.unique_peak())) or (not meaningful and self.unique_peak())) and index + step - self.best_index > 184:\n"


def source(p):
    q = dict(DEF); q.update(p)
    s = open(BASE).read()
    if q["DROPF"]:
        s = _rep(s, "            value = self.measure(index)\n            self.forward.append((index, value))\n",
                 f"""            previous_minimum = self.minimum
            value = self.measure(index)
            if {q['DROPMODE']} == 2:
                drop = len(self.forward) >= 9 and value < {q['DROPF']} * self.floor_level() and value < {q['DROPF'] if q['DROPP'] is None else q['DROPP']} * self.forward[-1][1]
            elif {q['DROPMODE']}:
                drop = len(self.forward) >= 9 and value < {q['DROPF']} * self.floor_level()
            else:
                drop = len(self.forward) >= 5 and value < {q['DROPF']} * _median([v for _, v in self.forward[-5:]])
            if drop and {q['DROPMIN']} and previous_minimum is not None:
                self.minimum = previous_minimum
            self.forward.append((index, value))
""")
        s = _rep(s, H, H.replace("            if meaningful and", "            if not drop and meaningful and"))
        s = _rep(s, D, D.replace("            if (distance > 0", "            if (not drop and distance > 0"))
        s = _rep(s, UX, UX.replace("            if (distance > 0", "            if (not drop and distance > 0"))
    if q["MEDK"] or q["MEDKU"]:
        s = _rep(s, "    def unique_peak(self, use_cap=True):", f"""    def med_ok(self, k={q['MEDK']}):
        \"\"\"Best stands k above the typical background (median away from the best).\"\"\"
        if k <= 0:
            return True
        if {q['MEDSHAPE']}:
            # a long, mostly monotone fall right of the best is a real peak flank
            right = [v for x, v in self.forward if x >= self.best_index]
            if len(right) > {q['MEDSHAPE']}:
                down = sum(right[i] >= right[i + 1] for i in range(len(right) - 1))
                left = [v for x, v in self.forward if x < self.best_index]
                rise_ok = {q['MEDSHAPEL']} <= 0 or (left and min(left) <= self.best_value - {q['MEDSHAPEL']} * (self.best_value - self.minimum))
                if rise_ok and down >= {q['MEDSHAPEF']} * (len(right) - 1) and right[-1] <= self.best_value - 0.5 * (self.best_value - self.minimum):
                    return True
        if {q['MEDMODE']}:
            # background = samples outside the contiguous peak region around the best
            fl = self.floor_level()
            cut = fl + {q['MEDREG']} * (self.best_value - fl)
            b = next(i for i, (x, _) in enumerate(self.forward) if x == self.best_index)
            lo = hi = b
            reach = {q['MEDW']} * self.max_step if {q['MEDW']} else self.length
            while lo > 0 and self.forward[lo - 1][1] >= cut and self.best_index - self.forward[lo - 1][0] <= reach:
                lo -= 1
            while hi + 1 < len(self.forward) and self.forward[hi + 1][1] >= cut and self.forward[hi + 1][0] - self.best_index <= reach:
                hi += 1
            if {q['MEDMONO']} and hi - lo >= 4:
                ys = [v for _, v in self.forward[lo:hi + 1]]
                bb = b - lo
                good = sum(ys[i] <= ys[i + 1] for i in range(bb)) + sum(ys[i] >= ys[i + 1] for i in range(bb, len(ys) - 1))
                if good >= {q['MEDMONO']} * (len(ys) - 1):
                    # smooth broad peak, not a flat background: exclude its whole region
                    while lo > 0 and self.forward[lo - 1][1] >= cut:
                        lo -= 1
                    while hi + 1 < len(self.forward) and self.forward[hi + 1][1] >= cut:
                        hi += 1
            pts = [v for i, (x, v) in enumerate(self.forward) if (i < lo - 1 or i > hi + 1)
                   and ({q['MEDMODE']} == 1 or abs(x - self.best_index) > {q['MEDEXCL']} * self.max_step)]
            if len(pts) < 5:
                return True
        else:
            pts = [v for x, v in self.forward if abs(x - self.best_index) > {q['MEDEXCL']} * self.max_step]
            if len(pts) < 5:
                pts = [v for _, v in self.forward]
        pts.sort()
        m = pts[int(len(pts) * {q['MEDQ']})]
        self.bg = m
        return self.best_value - m >= k * max(m, 1)

    def unique_peak(self, use_cap=True):""")
        DOM = "self.best_value - self.floor_level() >= 1.0 * max(self.floor_level(), 1)"
        KU = q["MEDKU"]
        s = _rep(s, f"(({DOM}) or self.unique_peak(False)) and distance >= self.horizon()",
                 f"(({DOM} and self.med_ok()) or (self.unique_peak(False) and self.med_ok({KU}))) and distance >= self.horizon()")
        KX = q["MEDK"] if q["MEDKX"] is None else q["MEDKX"]
        s = _rep(s, f"len(self.forward) >= 9\n                    and {DOM}", f"len(self.forward) >= 9 and self.med_ok({KX})\n                    and {DOM}")
        s = _rep(s, "len(self.forward) >= 9 and self.unique_peak(False)\n", f"len(self.forward) >= 9 and self.unique_peak(False) and self.med_ok({KU})\n")
        KE = q["MEDK"] if q["MEDKE"] is None else q["MEDKE"]
        KUE = min(KU, KE)
        s = _rep(s, f"if ((meaningful and (({DOM}) or self.unique_peak())) or (not meaningful and self.unique_peak()))",
                 f"if ((meaningful and (({DOM} and self.med_ok({KE})) or (self.unique_peak() and self.med_ok({KUE})))) or (not meaningful and self.unique_peak() and self.med_ok({KUE})))")
    if q["DEXTH"] != 1.0:
        s = _rep(s, "                    and self.best_value - self.floor_level() >= 1.0 * max(self.floor_level(), 1)\n",
                 f"                    and self.best_value - self.floor_level() >= {q['DEXTH']} * max(self.floor_level(), 1)\n")
    if q["FAST"]:
        s = _rep(s, "                return int(2*self.max_step)\n        if len(self.forward) < 7:",
                 f"""                return int(2*self.max_step)
            if self.current - self.best_index >= {q['FASTD']} * self.max_step:
                recent = max(v for _, v in self.forward[-{q['FASTK']}:])
                if recent - self._floor() < {q['FASTM']} * _sigma(self.forward):
                    return int({q['FASTMULT']}*self.max_step)
        if len(self.forward) < 7:""")
    if q["DEXSIG"] != 20:
        s = _rep(s, "                    and height >= 20 * _sigma(self.forward)\n", f"                    and height >= {q['DEXSIG']} * _sigma(self.forward)\n")
    if q["UXSIG"] != 60 or q["UXRHO"] != 0.7:
        s = _rep(s, "                    and height >= 60 * _sigma(self.forward)\n                    and value <= floor_ref + 0.7 * height):",
                 f"                    and height >= {q['UXSIG']} * _sigma(self.forward)\n                    and value <= floor_ref + {q['UXRHO']} * height):")
    if q["MEDOR"]:
        # dominance stops pass the median guard also for a unique peak
        KX = q["MEDK"] if q["MEDKX"] is None else q["MEDKX"]
        KE = q["MEDK"] if q["MEDKE"] is None else q["MEDKE"]
        KU = q["MEDKU"]
        s = _rep(s, f"len(self.forward) >= 9 and self.med_ok({KX})\n", f"len(self.forward) >= 9 and (self.med_ok({KX}) or (self.unique_peak(False) and self.med_ok({KU})))\n")
        s = _rep(s, f"max(self.floor_level(), 1) and self.med_ok()) or (self.unique_peak(False) and self.med_ok({KU}))) and distance >= self.horizon()",
                 f"max(self.floor_level(), 1) and (self.med_ok() or self.unique_peak(False))) or (self.unique_peak(False) and self.med_ok({KU}))) and distance >= self.horizon()")
        s = _rep(s, f"max(self.floor_level(), 1) and self.med_ok({KE})) or (self.unique_peak() and",
                 f"max(self.floor_level(), 1) and (self.med_ok({KE}) or (self.unique_peak(False) and self.med_ok({KU})))) or (self.unique_peak() and")
    if q["FAILSAFE"]:
        KE = q["MEDK"] if q["MEDKE"] is None else q["MEDKE"]
        old = f" and self.med_ok({KE})) or (self.unique_peak() and self.med_ok("
        assert s.count(old) == 1, old
        s = s.replace(old, f" and (self.med_ok({KE}) or value <= self.bg - {q['FAILSAFE']} * (self.best_value - self.bg))) or (self.unique_peak() and self.med_ok(")
    if q["EARLYK"]:
        s = _rep(s, "    def salvage(self):", f"""    def descend(self, positions, sigma_hint):
        \"\"\"Measure planned points right-to-left, but stop once the last
        EARLYK points left of the raw argmax all sit clearly below it.\"\"\"
        d2 = []
        for x in sorted(self.samples):
            if x - 1 in self.samples and x + 1 in self.samples:
                d2.append(self.samples[x + 1] - 2 * self.samples[x] + self.samples[x - 1])
        sig = sigma_hint
        if len(d2) >= 5:
            c = _median(d2)
            sig = 1.4826 * _median([abs(t - c) for t in d2]) / 6 ** 0.5
        run = 0
        for position in sorted(positions, reverse=True):
            if position in self.samples:
                continue
            v = self.measure(position)
            b = max(self.samples, key=lambda x: (self.samples[x], tuple(-u for u in self.preference(x))))
            height = self.samples[b] - self.minimum
            if position < b - 1 and v < self.samples[b] - max({q['EARLYSIG']} * sig, {q['EARLYFRAC']} * height):
                run += 1
                if run >= {q['EARLYK']}:
                    return
            else:
                run = 0

    def salvage(self):""")
        s = _rep(s, """                selected = kept
                for position in sorted(selected, reverse=True):
                    self.measure(position)
""", """                selected = kept
                self.descend(selected, local_sigma)
""")
        s = _rep(s, """        # Descending visits share a single reversal; final choice is raw.
        for position in sorted(selected, reverse=True):
            self.measure(position)
""", """        # Descending visits share a single reversal; final choice is raw.
        self.descend(selected, _sigma(self.forward))
""")
    if q["TEXZL"]:
        s = _rep(s, "    def unique_peak(self, use_cap=True):", f"""    def tex_ok(self, zl={q['TEXZL']}, rt={q['TEXRT']}, limit=True):
        \"\"\"Best is not texture-like: tall above its left base in units of the
        background spread, or clearly above the background level.\"\"\"
        b = self.best_index
        ms = self.max_step
        if limit and {q['TEXDIST']} and self.current - b >= {q['TEXDIST']}:
            return True                # blocked long enough: the next real peak would have shown
        bg = [v for x, v in self.forward if abs(x - b) > 3 * ms]
        if len(bg) < 5:
            return True
        bgs = sorted(bg)
        med = bgs[len(bgs) // 2]
        mad = 1.4826 * sorted(abs(v - med) for v in bg)[len(bg) // 2] or 1.0
        reach = {q['TEXLW']} * ms
        if {q['TEXWK']} or {q['TEXWIDE']}:
            # half-height width of the best (same construction as horizon())
            contrast = self.best_value - self.minimum
            k = next(i for i, (x, _) in enumerate(self.forward) if x == b)
            lo = hi = k
            while lo > 0 and (self.forward[lo - 1][1] - self.minimum) >= 0.5 * contrast:
                lo -= 1
            while hi + 1 < len(self.forward) and (self.forward[hi + 1][1] - self.minimum) >= 0.5 * contrast:
                hi += 1
            width = self.forward[hi][0] - self.forward[lo][0]
            if {q['TEXWIDE']} and width >= {q['TEXWIDE']}:
                return True            # broad peak regime: gate off
            reach = max(reach, {q['TEXWK']} * width)
        lw = [v for x, v in self.forward if b - reach <= x < b]
        lbase = min(lw) if lw else self.best_value
        if {q['TEXLOC']} and self.best_value - self.minimum < {q['TEXLOC']} * max(self.minimum, 1):
            return True                # low-contrast regime: gate off
        return (self.best_value - lbase) / mad >= zl or self.best_value >= rt * max(med, 1)

    def unique_peak(self, use_cap=True):""")
        R = q["TEXRULES"]
        if "d" in R:
            s = _rep(s, "            if (not drop and distance > 0 and len(self.forward) >= 9 and self.med_ok(", "            if (not drop and distance > 0 and len(self.forward) >= 9 and self.tex_ok() and self.med_ok(")
        if "u" in R:
            s = _rep(s, "len(self.forward) >= 9 and self.unique_peak(False) and self.med_ok(", "len(self.forward) >= 9 and self.tex_ok() and self.unique_peak(False) and self.med_ok(")
        if "h" in R:
            s = _rep(s, " and distance >= self.horizon() and not_rising:", " and distance >= self.horizon() and not_rising and self.tex_ok():")
        if q["HZL"]:
            s = _rep(s, " and distance >= self.horizon() and not_rising:", f" and distance >= self.horizon() and not_rising and self.tex_ok({q['HZL']}, {q['HRT']}, False):")
    if q["FX"]:
        # fall-back exit for peaks whose dominance cannot be read off the floor (early / drifting background):
        # the curve has fallen by FX of the full contrast, on FXCONS consecutive samples, and the best is
        # clearly above the background (median guard FXK + texture gate).
        s = _rep(s, "            if contrast == 0 and distance >= 160:\n", f"""            if (not drop and distance > 0 and len(self.forward) >= 9 and self.best_index <= {q['FXPOS']} * self.length
                    and sum(1 for x, _ in self.forward if x > self.best_index) >= {q['FXN']}
                    and min([v for x, v in self.forward if x < self.best_index] or [self.best_value]) <= self.best_value - {q['FX']} * (self.best_value - self.minimum)
                    and all(v <= self.best_value - {q['FX']} * (self.best_value - self.minimum) for _, v in self.forward[-{q['FXCONS']}:])
                    and all(x > self.best_index for x, _ in self.forward[-{q['FXCONS']}:])
                    and self.med_ok({q['FXK']}) and {'self.tex_ok()' if q['TEXZL'] else 'True'}):
                return
            if contrast == 0 and distance >= 160:
""")
    if q["LOGFILL"]:
        # crest fill targeted at the log-parabola vertex: a Gaussian top is an exact parabola in
        # log(y - floor); only the gap points within LOGFILL of the predicted vertex are filled
        s = _rep(s, "            if ok:\n                self.climb_fills = getattr(self, \"climb_fills\", 0) + 1\n            return ok\n",
                 f"""            self.fill_window = None
            if ok:
                fl = {'self.floor_level()' if q['LOGFL'] else 'self.minimum'}
                import math
                pts = [(x, math.log(max(v - fl, 1.0))) for x, v in (a, b, c)]
                (x1, y1), (x2, y2), (x3, y3) = pts
                den = (x1 - x2) * (x1 - x3) * (x2 - x3)
                A = (x3 * (y2 - y1) + x2 * (y1 - y3) + x1 * (y3 - y2)) / den if den else 0.0
                if A < 0:
                    B = (x3 * x3 * (y1 - y2) + x2 * x2 * (y3 - y1) + x1 * x1 * (y2 - y3)) / den
                    vtx = -B / (2 * A)
                    self.fill_window = (vtx - {q['LOGFILL']}, vtx + {q['LOGFILL']})
                elif {q['LOGFB']}:
                    ok = False
            if ok:
                self.climb_fills = getattr(self, "climb_fills", 0) + 1
            return ok
""")
        s = _rep(s, "                for position in range(index + 1, target):\n                    self.measure(position, quiet=True)\n",
                 """                win = getattr(self, "fill_window", None)
                for position in range(index + 1, target):
                    if win is None or win[0] <= position <= win[1]:
                        self.measure(position, quiet=True)
                self.fill_window = None
""")
        s = _rep(s, "        self.climb_fills = 0\n        if not 0:", "        self.climb_fills = 0\n        self.fill_window = None\n        if not 0:")
    if q["RHOMED"] and q["RHOHI"]:
        # earlier exit (rho RHOHI) only for peaks that stand (1+DOMHI)x above the background
        # median, confirmed by RHOCONS consecutive samples below the threshold
        s = _rep(s, "    def unique_peak(self, use_cap=True):", f"""    def hi_exit(self, floor_ref, height):
        b = self.best_index
        bg = sorted(v for x, v in self.forward if abs(x - b) > 3 * self.max_step)
        if len(bg) < 5:
            return False
        med = bg[min(len(bg) - 1, int(len(bg) * {q['RHOQ']}))]
        if self.best_value < (1 + {q['DOMHI']}) * max(med, 1):
            return False
        tail = self.forward[-{q['RHOCONS']}:]
        if not all(x > b and v <= floor_ref + {q['RHOHI']} * height for x, v in tail):
            return False
        if {q['RHOSIG']}:
            d2 = [self.samples[x + 1] - 2 * self.samples[x] + self.samples[x - 1]
                  for x in range(b - 25, b + 26) if x - 1 in self.samples and x in self.samples and x + 1 in self.samples]
            if len(d2) >= 5:
                c = _median(d2)
                sig = 1.4826 * _median([abs(t - c) for t in d2]) / 6 ** 0.5
            else:
                sig = _sigma(self.forward)
            if self.best_value - tail[-1][1] < {q['RHOSIG']} * sig:
                return False
        return True

    def unique_peak(self, use_cap=True):""")
        s = _rep(s, "                    and value <= floor_ref + 0.8 * height):", "                    and (value <= floor_ref + 0.8 * height or self.hi_exit(floor_ref, height))):")
        q = dict(q, RHOHI=0.0)
    if q["RHOHI"] or q["RHOLO"]:
        rho = q["RHO"]
        expr = "(" + (f"{q['RHOHI']} if self.best_value - self.floor_level() >= {q['DOMHI']} * max(self.floor_level(), 1) else " if q["RHOHI"] else "") \
               + (f"{q['RHOLO']} if self.best_value - self.floor_level() < {q['DOMLO']} * max(self.floor_level(), 1) else " if q["RHOLO"] else "") + f"{rho})"
        s = _rep(s, "value <= floor_ref + 0.8 * height):", f"value <= floor_ref + {expr} * height):")
        q = dict(q, RHO=DEF["RHO"])
    if q["ASYM"]:
        s = _rep(s, "    def unique_peak(self, use_cap=True):", """    def asym_ok(self, index, value):
        \"\"\"False while the right side stands clearly above the mirrored left side
        (another peak rising on the right).\"\"\"
        b = self.best_index
        d = index - b
        if d <= 0 or d >= """ + str(q["ASYMD"]) + """:
            return True
        xm = b - d
        left = [(x, v) for x, v in self.forward if x < b]
        if not left or xm < left[0][0]:
            return True
        lo = max((p for p in left if p[0] <= xm), key=lambda p: p[0])
        hi = min((p for p in self.forward if p[0] >= xm), key=lambda p: p[0])
        mv = lo[1] if hi[0] == lo[0] else lo[1] + (hi[1] - lo[1]) * (xm - lo[0]) / (hi[0] - lo[0])
        return value - mv < """ + str(q["ASYM"]) + """ * max(self.best_value - self.minimum, 1)

    def unique_peak(self, use_cap=True):""")
        s = _rep(s, "            if (not drop and distance > 0 and len(self.forward) >= 9 and self.tex_ok() and self.med_ok(",
                 "            if (not drop and distance > 0 and len(self.forward) >= 9 and self.asym_ok(index, value) and self.tex_ok() and self.med_ok(")
    if q["DEAD"]:
        # past the overshoot limit the best can no longer be scored: never stop on it
        s = _rep(s, "            distance = index - self.best_index\n", f"""            distance = index - self.best_index
            dead = distance >= {q['DEAD']}
            if dead and {q['DEADTOL']}:
                # a competitive sample still inside the live window keeps the stop rules alive
                live = [v for x, v in self.forward if x >= index - {q['DEAD']}] + [v for x, v in self.fills.items() if x >= index - {q['DEAD']}]
                if live and max(live) >= self.best_value - {q['DEADTOL']} * (self.best_value - self.minimum):
                    dead = False
""")
        s = _rep(s, "            if not drop and meaningful and", "            if not drop and not dead and meaningful and")
        s = _rep(s, "            if (not drop and distance > 0 and len(self.forward) >= 9 and", "            if (not drop and not dead and distance > 0 and len(self.forward) >= 9 and", 2)
        s = _rep(s, "            if ((meaningful and", "            if not dead and ((meaningful and")
    if q["DEAD"] and q["DEADFAST"]:
        # while the best is dead, sweep fast (no fills) towards the unseen part of the array
        s = _rep(s, "            target = min(self.length - 1, index + step)\n", f"            if dead:\n                step = max(step, int({q['DEADFAST']} * self.max_step))\n            target = min(self.length - 1, index + step)\n")
        s = _rep(s, "            if target - index > 1 and self.fill_here(index, value, target):", "            if not dead and target - index > 1 and self.fill_here(index, value, target):")
    if q["PACE"]:
        # keep enough queries to reach the end of the array (+PACE reserve for the refine)
        s = _rep(s, "    def next_step(self, slope, variation, meaningful):\n", f"""    def next_step(self, slope, variation, meaningful):
        step = self.next_step0(slope, variation, meaningful)
        left = self.length - 1 - self.current
        budget = self.QUERY_LIMIT - {q['PACE']} - self.queries
        if left > 0:
            need = -(-left // budget) if budget > 0 else 10 ** 6
            used = max(1, self.queries - len(self.fills))
            projected = left * used / max(1, self.current)
            if {q['PACEMODE']} == 1 or (len(self.forward) >= 9 and projected > budget):
                step = max(step, min(need, int({q['PACEMAX']} * self.max_step)))
        return step

    def next_step0(self, slope, variation, meaningful):
""")
    if q["FILLV"]:
        # climb fills only when the parabola through the last three coarse points puts the
        # vertex within FILLV coarse steps ahead (wide peaks: no dense fill over the whole flank)
        s = _rep(s, "            if ok:\n                self.climb_fills = getattr(self, \"climb_fills\", 0) + 1\n",
                 f"""            if ok:
                h1, h2 = b[0] - a[0], c[0] - b[0]
                curv = (s2 - s1) / ((h1 + h2) / 2.0)
                if curv < 0:
                    vertex = a[0] + h1 / 2.0 - s1 / curv
                    ahead = (vertex - c[0]) / max(1, h2)
                    ok = ahead <= {q['FILLV']}
                elif {q['FILLVMODE']}:
                    ok = False
            if ok:
                self.climb_fills = getattr(self, "climb_fills", 0) + 1
""")
    if q["PRUNERIGHT"] or q["PRUNEALL"] or q["PRUNEFIT"]:
        if q["PRUNEFIT"]:
            s = _rep(s, """            def dominated(x):
                k = bisect.bisect_left(xs, x)
                if k == 0 or k >= len(xs):
                    return False
                return max(self.samples[xs[k - 1]], self.samples[xs[k]]) < self.samples[b] - margin
""", f"""            fit = None
            near = [(x - b, self.samples[x]) for x in xs if abs(x - b) <= {q['PRUNEFITW']} * self.max_step]
            if len(near) >= 5:
                n0 = len(near)
                S = [sum(u ** p for u, _ in near) for p in range(5)]
                T = [sum(v * u ** p for u, v in near) for p in range(3)]
                M = [[S[i + j] for j in range(3)] + [T[i]] for i in range(3)]
                try:
                    for c in range(3):
                        pv = max(range(c, 3), key=lambda r: abs(M[r][c]))
                        M[c], M[pv] = M[pv], M[c]
                        if abs(M[c][c]) < 1e-9:
                            raise ZeroDivisionError
                        M[c] = [t / M[c][c] for t in M[c]]
                        for r in range(3):
                            if r != c:
                                M[r] = [t - M[r][c] * w for t, w in zip(M[r], M[c])]
                    c0, c1, c2 = M[0][3], M[1][3], M[2][3]
                    resid = sorted(abs(v - (c0 + c1 * u + c2 * u * u)) for u, v in near)
                    if c2 < 0:
                        fit = (c0, c1, c2, 1.4826 * resid[len(resid) // 2])
                except ZeroDivisionError:
                    fit = None
            def dominated(x):
                k = bisect.bisect_left(xs, x)
                if k == 0 or k >= len(xs):
                    return False
                if max(self.samples[xs[k - 1]], self.samples[xs[k]]) < self.samples[b] - margin:
                    return True
                if fit is not None and abs(x - b) <= {q['PRUNEFITW']} * self.max_step:
                    u = x - b
                    pred = fit[0] + fit[1] * u + fit[2] * u * u
                    return pred < self.samples[b] - max(margin, {q['PRUNEFIT']} * fit[3])
                return False
""")
        if q["PRUNERIGHT"]:
            if q["PRFRAC"]:
                s = _rep(s, "            kept = {x for x in selected if x > b or not dominated(x)}\n",
                         f"""            def dominated_r(x):
                k = bisect.bisect_left(xs, x)
                if k == 0 or k >= len(xs):
                    return False
                return max(self.samples[xs[k - 1]], self.samples[xs[k]]) < self.samples[b] - max(margin, {q['PRFRAC']} * (self.samples[b] - self.minimum))
            kept = {{x for x in selected if (dominated_r(x) is False) if x > b}} | {{x for x in selected if x < b and not dominated(x)}}
""")
            else:
                s = _rep(s, "            kept = {x for x in selected if x > b or not dominated(x)}\n", "            kept = {x for x in selected if not dominated(x)}\n")
        if q["PRUNEALL"]:
            s = _rep(s, "            if b < self.current and all(x > b for x in kept):\n", "            pruned_plan = kept\n            if b < self.current and all(x > b for x in kept):\n")
            s = _rep(s, "        # Descending visits share a single reversal; final choice is raw.\n        for position in sorted(selected, reverse=True):\n",
                     "        # Descending visits share a single reversal; final choice is raw.\n        if self.fills and 'pruned_plan' in locals():\n            selected = pruned_plan\n        for position in sorted(selected, reverse=True):\n")
    if q["TEXFAR"]:
        # far field: while the best so far is only a texture bump, an unclear trend is
        # crossed with the coarse step instead of the base step
        s = _rep(s, "        if not meaningful:\n            return self.base_step\n",
                 f"        if not meaningful:\n            if self.current - self.best_index >= {q['TEXFAR']} * self.max_step and not self.tex_ok({q['TFZL']}, {q['TFRT']}, False):\n                return max(self.base_step, int({q['TFSTEP']} * self.max_step))\n            return self.base_step\n")
    if q["EBX"]:
        # early-peak exit: a peak riding on the decaying start is over once the curve has
        # fallen below everything seen to its left (EBN consecutive samples), provided the
        # peak clearly stands above that left minimum
        s = _rep(s, "            if contrast == 0 and distance >= 160:\n", f"""            if (not drop and distance >= {q['EBD']} * self.max_step and 0 < self.best_index <= {q['EBPOS']} and len(self.forward) >= 9):
                lmin = min([v for x, v in self.forward if x < self.best_index] or [self.best_value])
                tail = self.forward[-{q['EBN']}:]
                if (self.best_value >= {q['EBX']} * max(lmin, 1) and self.best_value - lmin >= {q['EBSIG']} * _sigma(self.forward)
                        and all(x > self.best_index and v < lmin for x, v in tail)):
                    return
            if contrast == 0 and distance >= 160:
""")
    if q["SIGSKIP"]:
        # the decaying start of real curves carries jumpy texture: keep it out of the noise scale
        s = _rep(s, "    def unique_peak(self, use_cap=True):", f"""    def st_sigma(self):
        pts = [(x, v) for x, v in self.forward if x >= {q['SIGSKIP']}]
        return _sigma(pts) if len(pts) >= 9 else _sigma(self.forward)

    def unique_peak(self, use_cap=True):""")
        R = q["SIGSK"]
        if "x" in R: s = _rep(s, "                    and height >= 20 * _sigma(self.forward)\n", "                    and height >= 20 * self.st_sigma()\n")
        if "u" in R: s = _rep(s, "                    and height >= 60 * _sigma(self.forward)\n", "                    and height >= 60 * self.st_sigma()\n")
        if "s" in R: s = _rep(s, "self.SIGNIFICANCE * _sigma(self.forward):", "self.SIGNIFICANCE * self.st_sigma():")
        if "f" in R: s = _rep(s, "self.FLOOR_MODE * _sigma(self.forward):", "self.FLOOR_MODE * self.st_sigma():")
        if "q" in R: s = _rep(s, "        sigma = _sigma(self.forward)\n        if self.best_value - min(left) < ", "        sigma = self.st_sigma()\n        if self.best_value - min(left) < ")
    if q["SIGBG"]:
        # noise scale from coarse samples away from the best: the peak's own curvature
        # no longer inflates sigma in the exit/noise guards
        s = _rep(s, "    def unique_peak(self, use_cap=True):", f"""    def bg_sigma(self):
        pts = [(x, v) for x, v in self.forward if abs(x - self.best_index) > {q['SIGBGX']} * self.max_step]
        return _sigma(pts) if len(pts) >= 9 else _sigma(self.forward)

    def unique_peak(self, use_cap=True):""")
        R = q["SIGBG"]
        if "x" in R: s = _rep(s, "                    and height >= 20 * _sigma(self.forward)\n", "                    and height >= 20 * self.bg_sigma()\n")
        if "u" in R: s = _rep(s, "                    and height >= 60 * _sigma(self.forward)\n", "                    and height >= 60 * self.bg_sigma()\n")
        if "s" in R: s = _rep(s, "self.SIGNIFICANCE * _sigma(self.forward):", "self.SIGNIFICANCE * self.bg_sigma():")
        if "f" in R: s = _rep(s, "self.FLOOR_MODE * _sigma(self.forward):", "self.FLOOR_MODE * self.bg_sigma():")
        if "q" in R: s = _rep(s, "        sigma = _sigma(self.forward)\n        if self.best_value - min(left) < ", "        sigma = self.bg_sigma()\n        if self.best_value - min(left) < ")
    CONST = [("LHMIN", "    LOOKAHEAD_MIN = 80\n", "    LOOKAHEAD_MIN = {}\n"), ("LHMAX", "    LOOKAHEAD_MAX = 104\n", "    LOOKAHEAD_MAX = {}\n"),
             ("SIGNIF", "    SIGNIFICANCE = 4\n", "    SIGNIFICANCE = {}\n"), ("FLOORMK", "    FLOOR_MODE = 6\n", "    FLOOR_MODE = {}\n"),
             ("NEARTOP", "    NEAR_TOP = 2\n", "    NEAR_TOP = {}\n"), ("FLOOREXCL", "        excl = 3\n", "        excl = {}\n"),
             ("FLOORQ", "int(len(ys) * 0.05))]", "int(len(ys) * {}))]"), ("NEARZONE", "if self.current - self.best_index <= 20:", "if self.current - self.best_index <= {}:"),
             ("HWADD", "width + 64))", "width + {}))"), ("DECL", "decline >= max(0.12, 3 * relative_variation)", "decline >= max({}, 3 * relative_variation)"),
             ("RHO", "value <= floor_ref + 0.8 * height):", "value <= floor_ref + {} * height):"), ("ENV", " - self.best_index > 184", " - self.best_index > {}"),
             ("FILLCAP", "(target - index - 1) > 40:", "(target - index - 1) > {}:"), ("FILLGAIN", "or gain < 0.12)", "or gain < {})"),
             ("FILLCONC", "(s2 < 0.95 * s1", "(s2 < {} * s1"), ("PRUNESIG", "margin = max(4 * local_sigma, 0.01 *", "margin = max({} * local_sigma, 0.01 *"),
             ("PRUNEFRAC", "* local_sigma, 0.01 * (self.samples[b]", "* local_sigma, {} * (self.samples[b]")]
    for key, a, b in CONST:
        if q[key] != DEF[key]:
            s = _rep(s, a, b.format(q[key]))
    if q["NORISE"]:
        # never take a fall-back exit on a sample that is rising again (a second peak may start)
        import re as _re
        s, n1 = _re.subn(r"value <= floor_ref \+ ([0-9.]+) \* height\):", r"value <= floor_ref + \1 * height and value <= self.forward[-2][1]):", s)
        assert n1 >= 1, n1
    if q["DOMOFF"]:
        s = _rep(s, "            if (not drop and not dead and distance > 0 and len(self.forward) >= 9 and self.tex_ok() and self.med_ok(",
                 "            if (False and not drop and not dead and distance > 0 and len(self.forward) >= 9 and self.tex_ok() and self.med_ok(")
    if q["UEXOFF"]:
        s = _rep(s, "            if (not drop and not dead and distance > 0 and len(self.forward) >= 9 and self.unique_peak(False)",
                 "            if (False and not drop and not dead and distance > 0 and len(self.forward) >= 9 and self.unique_peak(False)")
    if q["SAB"]:
        # SONDA: tag the scan stop rule; when the probe condition holds, park far from the best
        # (a deliberate zero). Every other case behaves exactly like the base version.
        i = s.index("    def scan(self):"); j = s.index("    def fill_here", i)
        out = []; k = 0
        for ln in s[i:j].split("\n"):
            if ln.strip() == "return":
                ind = ln[:len(ln) - len(ln.lstrip())]; k += 1
                out.append(f"{ind}self.stop_rule = {k}")
            out.append(ln)
        s = s[:i] + "\n".join(out) + s[j:]
        cond = {"R1": "self.stop_rule == 1", "R2": "self.stop_rule == 2", "R3": "self.stop_rule == 3", "R4": "self.stop_rule == 4",
                "R7": "self.stop_rule == 7", "R5": "self.stop_rule == 5",
                "N700": "self.length >= 700", "POS50": "self.best_index >= 0.5 * self.length",
                "LOC2": "self.best_value < 2 * _median([v for _, v in self.forward])",
                "EARLY100": "self.best_index < 100"}[q["SAB"]]
        s = _rep(s, "    def refine(self):\n", f"""    def refine(self):
        if getattr(self, "stop_rule", 0) is not None and ({cond}):
            far = 0 if self.best_index > 10 else min(self.length - 1, self.best_index + 40)
            self.measure(far, force=True)
            return
""")
    tag = json.dumps({k: q[k] for k in sorted(q) if q[k] != DEF[k]})
    if tag != "{}":
        i = s.index('"""Focus Hunter'); j = s.index('\n', i)
        s = s[:i] + f'"""Focus Hunter candidate (v20_sampiyon + {tag})' + s[j:]
    return s


def write(p, path=None):
    q = dict(DEF); q.update(p)
    path = path or "cand/solution_p_" + hashlib.md5(json.dumps(q, sort_keys=True).encode()).hexdigest()[:8] + ".py"
    open(path, "w").write(source(p))
    return path
