"""v51+guard'a eski gbm_dl'yi (dl08'den) gbm_dl_old olarak ekler; dgate kararını birleştirir."""
import re, sys
old = open('../adaylar/solution_v47_yeniguard_dl08.py', encoding='utf-8').read()
import os
new = open(os.environ.get('DLBASE','../varyantlar/w_51g.py'), encoding='utf-8').read()
PFX = os.environ.get('DLPFX','x_dl')
m = re.search(r"\ndef gbm_dl\(x\):\n.*?\n    return s\n", old, re.S)
olddl = m.group(0).replace("def gbm_dl(x):", "def gbm_dl_old(x):")
LINE = "        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_dl(f))))) > 0.8"
assert new.count(LINE) == 1
sg = "1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, {}(f)))))"
modes = {
 "or":  f"        return {sg.format('gbm_dl')} > {{t}} or {sg.format('gbm_dl_old')} > {{t}}",
 "and": f"        return {sg.format('gbm_dl')} > {{t}} and {sg.format('gbm_dl_old')} > {{t}}",
 "avg": f"        return 0.5 * ({sg.format('gbm_dl')} + {sg.format('gbm_dl_old')}) > {{t}}",
}
for spec in sys.argv[1:]:
    mode, t = spec.split("_")
    s = new.replace(LINE, modes[mode].format(t=t)).replace("\nclass _Search:", "\n# ---- eski Z2 modeli (v47/vNEW gbm_dl) ----" + olddl + "\n\nclass _Search:", 1)
    out = f"../varyantlar/{PFX}{mode}{t}.py"; open(out, "w", encoding="utf-8", newline="\n").write(s); print(out)
