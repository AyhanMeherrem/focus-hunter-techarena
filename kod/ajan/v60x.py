"""v60 ek yamaları (Write ile yazılır; kaçış sorunu olmasın)."""
NL = "\n"
EXTRA = {}

FG = '    def fgate(self, index, value, target):\n        """F-gate: skip a climb fill when the model is confident the true top is not here yet."""\n'
for k in (2, 4, 6, 10):
    EXTRA["pf%d" % k] = [(FG, FG + "        if index - self.best_index >= %d:\n            return False\n" % k, 1)]

DLR = "        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 0.8\n"
for t in ("0.7", "0.6", "0.5", "0.4"):
    EXTRA["dl" + t] = [(DLR, DLR.replace("> 0.8", "> " + t), 1)]
    EXTRA["dlo" + t] = [(DLR, "        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > (" + t + " if f[5] < 0.4 else 0.8)\n", 1)]
LS = "gbm_lsx(x))))) > 0.9\n"
for t in ("0.85", "0.8", "0.75", "0.7"):
    EXTRA["ls" + t] = [(LS, LS.replace("0.9", t), 1)]
for dd, t in ((100, "0.7"), (100, "0.5"), (60, "0.7"), (140, "0.5")):
    EXTRA["lsd%d_%s" % (dd, t)] = [(LS, "gbm_lsx(x))))) > (0.9 if index - self.best_index < %d else %s)\n" % (dd, t), 1)]
for a, dd, b in (("0.7", 140, "0.5"), ("0.7", 100, "0.5"), ("0.8", 100, "0.5"), ("0.75", 120, "0.5"), ("0.7", 140, "0.4")):
    EXTRA["lsc%s_%d_%s" % (a, dd, b)] = [(LS, "gbm_lsx(x))))) > (%s if index - self.best_index < %d else %s)\n" % (a, dd, b), 1)]
for lo in ("0.001", "0.05", "0.1"):
    EXTRA["flo" + lo] = [("        if not (-99.0 <= f[5] < 0.4):\n", "        if not (%s <= f[5] < 0.4):\n" % lo, 1)]
EXTRA["flo0.05h6"] = [("        if not (-99.0 <= f[5] < 0.6):\n", "        if not (0.05 <= f[5] < 0.6):\n", 1)]
for t in ("0.5", "0.4"):
    EXTRA["sx" + t] = [("gbm_sx(x))))) > 0.6", "gbm_sx(x))))) > " + t, 1)]
for t in ("0.6", "0.5"):
    EXTRA["es" + t] = [("gbm_es(x))))) > 0.7", "gbm_es(x))))) > " + t, 1)]
for t in ("0.8", "0.7"):
    EXTRA["as" + t] = [("            if pa > 0.9:\n", "            if pa > %s:\n" % t, 1)]
DL6 = "        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 0.6\n"
for t in ("0.5", "0.4", "0.3"):
    EXTRA["d6to" + t] = [(DL6, DL6.replace("> 0.6", "> " + t), 1)]
FL3 = "        if self.best_value - self.minimum < 0.3 * max(self.minimum, 1):\n            return False\n        used = len(self.fills)"
for r_ in ("0.15", "0.05", "0.0"):
    EXTRA["fl" + r_] = [(FL3, FL3.replace("0.3 *", r_ + " *"), 1)]
NM = "        if not meaningful:\n            return self.base_step\n"
EXTRA["nmmax"] = [(NM, "        if not meaningful:\n            return self.max_step\n", 1)]
EXTRA["nmmid"] = [(NM, "        if not meaningful:\n            return (self.base_step + self.max_step) // 2\n", 1)]
EXTRA["nmfar"] = [(NM, "        if not meaningful:\n            return self.max_step if self.current - self.best_index > 40 else self.base_step\n", 1)]
EXTRA["flm8"] = [("    FLOOR_MODE = 6\n", "    FLOOR_MODE = 8\n", 1)]
EXTRA["flm10"] = [("    FLOOR_MODE = 6\n", "    FLOOR_MODE = 10\n", 1)]
FB = "        if len(self.forward) < 4 or len(self.fills) + (target - index - 1) > 40:\n"
for k in (12, 18, 26):
    EXTRA["fb%d" % k] = [(FB, FB.replace("> 40", "> %d" % k), 1)]
for k in (55, 70):
    EXTRA["fb%d" % k] = [(FB, FB.replace("> 40", "> %d" % k), 1)]
NEED = "        need = -2.4423470353692043 if used < 16 else (-1.7346010553881064 if used < 28 else -0.8472978603872036)\n"
EXTRA["nd1"] = [(NEED, "        need = -2.4423470353692043 if used < 24 else (-1.7346010553881064 if used < 40 else -0.8472978603872036)\n", 1)]
EXTRA["nd2"] = [(NEED, "        need = -2.9 if used < 16 else (-2.2 if used < 28 else -1.3)\n", 1)]
LSC = "gbm_lsx(x))))) > (0.7 if index - self.best_index < 100 else 0.5)\n"
for a, b in (("0.6", "0.5"), ("0.65", "0.45"), ("0.7", "0.4"), ("0.6", "0.4")):
    EXTRA["l2_%s_%s" % (a, b)] = [(LSC, "gbm_lsx(x))))) > (%s if index - self.best_index < 100 else %s)\n" % (a, b), 1)]
EXTRA["lhi45"] = [("        if not (0.05 <= f[5] < 0.4):\n", "        if not (0.05 <= f[5] < 0.45):\n", 1)]
DLC = '            if distance >= 185 and getattr(self, "_dl_best", None) != self.best_index:\n                self._dl_best = self.best_index\n'
for d2 in (192, 195):
    EXTRA["dl2_%d" % d2] = [(DLC, '            if distance >= 185 and (getattr(self, "_dl_best", None) != self.best_index or (distance >= %d and getattr(self, "_dl2", None) != self.best_index)):\n'
                                  '                if getattr(self, "_dl_best", None) == self.best_index:\n                    self._dl2 = self.best_index\n'
                                  '                self._dl_best = self.best_index\n' % d2, 1)]
DLC = '            if distance >= 185 and getattr(self, "_dl_best", None) != self.best_index:\n                self._dl_best = self.best_index\n'
for d2 in (192, 195):
    EXTRA["dl2_%d" % d2] = [(DLC, '            if distance >= 185 and (getattr(self, "_dl_best", None) != self.best_index or (distance >= %d and getattr(self, "_dl2", None) != self.best_index)):\n'
                                  '                if getattr(self, "_dl_best", None) == self.best_index:\n                    self._dl2 = self.best_index\n'
                                  '                self._dl_best = self.best_index\n' % d2, 1)]
DLC = '            if distance >= 185 and getattr(self, "_dl_best", None) != self.best_index:\n                self._dl_best = self.best_index\n'
for d2 in (192, 195):
    EXTRA["dl2_%d" % d2] = [(DLC, '            if distance >= 185 and (getattr(self, "_dl_best", None) != self.best_index or (distance >= %d and getattr(self, "_dl2", None) != self.best_index)):\n'
                                  '                if getattr(self, "_dl_best", None) == self.best_index:\n                    self._dl2 = self.best_index\n'
                                  '                self._dl_best = self.best_index\n' % d2, 1)]
EXTRA["es07"] = [("gbm_es(x))))) > 0.6", "gbm_es(x))))) > 0.7", 1)]
FLOOP = "            if target - index > 1 and self.fgate(index, value, target):\n                for position in range(index + 1, target):\n                    self.measure(position, quiet=True)\n"
for g in ("0.03", "0.06", "0.1", "0.2"):
    EXTRA["fs" + g] = [(FLOOP,
        "            if target - index > 1 and self.fgate(index, value, target):\n"
        "                _h = max(self.best_value - self.minimum, 1)\n"
        "                _g = (value - self.forward[-2][1]) / _h if len(self.forward) >= 2 else 0.0\n"
        "                _st = 2 if _g > " + g + " else 1\n"
        "                for position in range(index + 1, target):\n"
        "                    if _st == 1 or (position - index) % 2 == 0 or position == target - 1:\n"
        "                        self.measure(position, quiet=True)\n", 1)]
NS = "    def next_step(self, slope, variation, meaningful):\n"
def _valley(frac, mult, dist):
    return [(NS, NS + "        if len(self.forward) >= 9 and self.current - self.best_index > %d:\n"
                       "            _h = self.best_value - self.minimum\n"
                       "            _last = [v for _, v in self.forward[-3:]]\n"
                       "            if _h > 0 and max(_last) < self.minimum + %s * _h and slope <= 0:\n"
                       "                return int(%s * self.max_step)\n" % (dist, frac, mult), 1)]
for frac, mult, dist in (("0.3", "2", 30), ("0.5", "2", 30), ("0.3", "1.5", 30), ("0.2", "2", 50)):
    EXTRA["val%s_%s_%d" % (frac, mult, dist)] = _valley(frac, mult, dist)
EXTRA["z1c08"] = [("gbm_z1c(x))))) > 0.9:", "gbm_z1c(x))))) > 0.8:", 1)]
