"""Deney yamaları (mk.py EXTRA). Her biri (eski, yeni) metin çiftleri listesi."""

RG = "self.right_only = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_rgate(self.rfeat()))))) > 0.9"
FG_RET = "        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= "
LOCAL = "if b0 < self.current and all(x >= b0 - 2 * self.base_step - 3 for x in selected if x < b0):"
NL = "\n"

EXTRA = {
    # R1: sağ-yalnız rafine yalnızca tepenin hemen solu (b-3..b-1) okunmuşsa
    "rleft3": [(LOCAL, "if b0 < self.current and all(x in self.samples for x in range(max(0, b0 - 3), b0)) and all(x >= b0 - 2 * self.base_step - 3 for x in selected if x < b0):")],
    # R2: F-kapısı en az bir dolguyu atladıysa sağ-yalnız kapalı
    "rnoskip": [
        (FG_RET, "        keep = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= "),
        (NL + NL + "    def fill_here(",
         NL + "        if not keep:" + NL + "            self.fskipped = True" + NL + "        return keep" + NL + NL + "    def fill_here("),
        (RG, RG + " and not getattr(self, 'fskipped', False)"),
    ],
}

MARG = "margin = max(4 * local_sigma, 0.01 * (self.samples[b] - self.minimum))"
FLAG = [
    (FG_RET, "        keep = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= "),
    (NL + NL + "    def fill_here(",
     NL + "        if not keep:" + NL + "            self.fskipped = True" + NL + "        return keep" + NL + NL + "    def fill_here("),
]
for c in ("0.02", "0.03", "0.05"):
    EXTRA["dm" + c] = [(MARG, MARG.replace("0.01 *", c + " *"))]
    EXTRA["dmf" + c] = FLAG + [(MARG, MARG.replace("0.01 *", "(" + c + " if getattr(self, 'fskipped', False) else 0.01) *"))]

EXTRA["dmf0.08"] = FLAG + [(MARG, MARG.replace("0.01 *", "(0.08 if getattr(self, 'fskipped', False) else 0.01) *"))]
PG_SEL = "        if True:" + NL + "            selected = self.ppgate(selected)"
PG_POS = "if self.pscore_all([position]).get(position, 1.0) < 0.0007:"
for g in ("0.03", "0.05", "0.08"):
    EXTRA["pg" + g] = [
        (PG_SEL, "        self.pon = _sigma(self.forward) < " + g + " * max(self.best_value - self.minimum, 1)" + NL +
         "        if self.pon:" + NL + "            selected = self.ppgate(selected)"),
        (PG_POS, "if self.pon and self.pscore_all([position]).get(position, 1.0) < 0.0007:"),
    ]

# yeni sürüm (Z1/Z2 kapıları) ablasyonu
EXTRA["z1off"] = [("if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f))))) > 0.9:", "if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f))))) > 9:")]
EXTRA["z2off"] = [("return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 0.6", "return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 9")]
for t in ("0.7", "0.8", "0.9"):
    EXTRA["dl" + t] = [("return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 0.6", "return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > " + t)]
for t in ("0.8", "0.7", "0.6", "0.5"):
    EXTRA["rg" + t] = [(RG, RG.replace("> 0.9", "> " + t))]
for t in ("0.85",):
    EXTRA["dl8to" + t] = [("gbm_dl(f))))) > 0.8", "gbm_dl(f))))) > " + t)]

DOM5 = '''def _dom_left(s, x, b0, c):
    """x (b0'ın solunda planlı nokta) iki yanındaki okunmuş örnekler best'in max(4σ, c·h) altında mı?"""
    import bisect
    xs = sorted(s.samples)
    k = bisect.bisect_left(xs, x)
    if k == 0 or k >= len(xs):
        return False
    bv = s.samples[b0]
    margin = max(4 * _sigma(s.forward), c * (bv - s.minimum))
    return max(s.samples[xs[k - 1]], s.samples[xs[k]]) < bv - margin


class _Search:'''
for c in ("0.05", "0.03"):
    EXTRA["rdom" + c] = [("\nclass _Search:", "\n" + DOM5),
                         (LOCAL, LOCAL[:-1] + " and all(_dom_left(self, x, b0, " + c + ") for x in selected if x < b0):")]
for c in ("0.05", "0.03", "0.02"):
    EXTRA["rdomf" + c] = [("\nclass _Search:", "\n" + DOM5),
                          (LOCAL, LOCAL[:-1] + " and all(_dom_left(self, x, b0, " + c + ") for x in selected if x < b0 - 3):")]
Z1T = "gbm_z1(f))))) > 0.9:"
for t in ("0.8", "0.7", "0.6", "0.5"):
    EXTRA["z1t" + t] = [(Z1T, Z1T.replace("0.9", t))]
for w in ("100", "200"):
    EXTRA["z1w" + w] = [("self._gu = (index + 150, self.best_index)", "self._gu = (index + " + w + ", self.best_index)")]
EXTRA["st_init"] = [("            return min(4, self.max_step)", "            return self.base_step")]
EXTRA["st_nm"] = [("        if not meaningful:\n            return self.base_step", "        if not meaningful:\n            return self.max_step if len(self.forward) >= 9 else self.base_step")]
EXTRA["st_fl8"] = [("    FLOOR_MODE = 6", "    FLOOR_MODE = 8")]
FKEEP = "keep = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= 0.65"
for t in ("0.55", "0.6", "0.7", "0.75"):
    EXTRA["fk" + t] = [(FKEEP, FKEEP.replace("0.65", t))]
DMF = "(0.05 if getattr(self, 'fskipped', False) else 0.01)"
for c in ("0.03", "0.04", "0.07"):
    EXTRA["dmx" + c] = [(DMF, DMF.replace("0.05", c))]
PGX = "< 0.08 * max(self.best_value - self.minimum, 1)"
for g in ("0.06", "0.11", "0.15"):
    EXTRA["pgx" + g] = [(PGX, PGX.replace("0.08", g))]
DL8 = "gbm_dl(f))))) > 0.8"
for t in ("0.6", "0.7", "0.9"):
    EXTRA["dl51_" + t] = [(DL8, DL8.replace("0.8", t))]
EXTRA["poff2"] = [("        if self.pon:\n            selected = self.ppgate(selected)", "        if False:\n            selected = self.ppgate(selected)"),
                  ("if self.pon and self.pscore_all", "if False and self.pscore_all")]
# v53: fill46 bir tırmanış dolgusunu reddederse de baskınlık marjı koruması devreye girsin
EXTRA["f46flag"] = [("        return gbm_fill46(self.ffeat46(index, value, target)) > need",
                     "        ok = gbm_fill46(self.ffeat46(index, value, target)) > need\n        if not ok and index == self.best_index:\n            self.fskipped = True\n        return ok")]
EXTRA["funion"] = [("        if not self.fill46(index, value, target):", "        if not (self.fill46(index, value, target) or self.fill_here(index, value, target)):")]
EXTRA["finter"] = [("        if not self.fill46(index, value, target):", "        if not (self.fill_here(index, value, target) and self.fill46(index, value, target)):")]
EXTRA["foff53"] = [("        z = gbm_fill(self.ffeat(index, value, target))\n        keep = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))) <= 0.65",
                    "        keep = True")]
for t in ("0.5", "0.6", "0.7"):
    EXTRA["dlnew" + t] = [("gbm_dl(f))))) > 0.8", "gbm_dl(f))))) > " + t)]

# ---- Sınırlı Z1 penceresi (takımın v54 S2 mantığı, ajan uygulaması) ----
Z1OLD = """        if 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f))))) > 0.9:
            self._gu = (index + 150, self.best_index)
            return True
        return False"""
def z1bounded(lo, w, hi_bounded):
    hi = ("            self._gu = (min(index + %d, self.best_index + 185), self.best_index)\n            self._bw_best = self.best_index\n" % w) if hi_bounded \
        else "            self._gu = (index + 150, self.best_index)\n"
    return [(Z1OLD, """        p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f)))))
        if p > 0.9%s:
%s            return True
        if p > %s and getattr(self, "_bw_best", None) != self.best_index and min(index + %d, self.best_index + 185) > index:
            # sınırlı pencere: en fazla %d konum, asla best+185'i geçmez, her best için bir kez
            self._bw_best = self.best_index
            self._gu = (min(index + %d, self.best_index + 185), self.best_index)
            return True
        return False""" % (" and getattr(self, '_bw_best', None) != self.best_index" if hi_bounded else "", hi, lo, w, w, w))]
for lo in ("0.3", "0.4", "0.5", "0.6"):
    for w in ("70", "100", "130"):
        EXTRA["s2_%s_%s" % (lo, w)] = z1bounded(lo, int(w), False)
        EXTRA["s2b_%s_%s" % (lo, w)] = z1bounded(lo, int(w), True)
# S2 sızıntı düzeltmesi: aynı best için sınırlı pencere açıldıysa, 0.9 üstü pencere de best+185 ile sınırlı
EXTRA["s2fix"] = [("""        if p > 0.9:
            self._gu = (index + 150, self.best_index)
            return True""", """        if p > 0.9:
            if getattr(self, "_bw_best", None) == self.best_index:
                end = min(index + 150, self.best_index + 185)
                if end <= index:
                    return False
                self._gu = (end, self.best_index)
            else:
                self._gu = (index + 150, self.best_index)
            return True""")]
# daha sıkı: 0.9 üstü pencere her zaman best+185 ile sınırlı (aşım sıfırı hiç oluşmasın)
EXTRA["s2fixall"] = [("""        if p > 0.9:
            self._gu = (index + 150, self.best_index)
            return True""", """        if p > 0.9:
            end = min(index + 150, self.best_index + 185)
            if end <= index:
                return False
            self._gu = (end, self.best_index)
            return True""")]
