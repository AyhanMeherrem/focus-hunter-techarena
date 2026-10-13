"""Background pipeline (v58): step-policy variant + retrain the stop experts (es, sx) under it, then evaluate
against v57b. Unattended; writes one summary line per variant to pipe58_ozet.txt.
usage: nohup python3 pipe58.py > pipe58.log 2>&1 &"""
import os, re, subprocess, sys, numpy as np
BASE = "solution_v57b_tepesonrasi70.py"
REF = "solution_v57b_tepesonrasi70.py"
STEPS = {
    "snm": ("        if not meaningful:\n            return self.base_step\n",
            "        if not meaningful:\n            return self.max_step if len(self.forward) >= 9 else self.base_step\n"),
    "sinit": ("        if len(self.forward) < 7:\n            return min(4, self.max_step)\n",
              "        if len(self.forward) < 7:\n            return self.base_step\n"),
}
SEEDS_ES = range(5001, 5009); SEEDS_SX = range(5101, 5109); EVAL = (5201, 5202)


def sh(cmd):
    print(">>", cmd, flush=True); subprocess.run(cmd, shell=True, check=True)


def splice(src, name, code):
    i = src.index(f"def {name}(x):")
    j = min(k for k in (src.find("\ndef ", i + 5), src.find("\nclass ", i + 5), src.find("\n# ----", i + 5)) if k > 0)
    return src[:i] + code.strip("\n") + "\n" + src[j:]


def train(kind, files, out):
    if kind == "es":
        from estrain import load, fit, SETS
        D = load(files, 5.0); D["sw"] = D["sw"] * np.where(np.isin(D["lib"], ["t", "h"]), 2.0, 1.0)
        g = fit(D, SETS["perc"], nt=300)
    else:
        from sxtrain import load, fit
        g = fit(load(files, 5.0))
    from gbmexport import export
    open(out, "w").write(export(g, "gbm_es" if kind == "es" else "gbm_sx"))


def summary(log):
    out = []
    for line in open(log):
        if line.startswith("=="): out.append(line.split()[1])
        elif line.startswith(("  all", "  t ", "  h ")):
            f = line.split(); out.append(f"{f[0]} {f[2]} E{f[5]} k{f[9]} r{f[11]}")
    return " | ".join(out)


if __name__ == "__main__":
    base = open(BASE).read()
    for name, (old, new) in STEPS.items():
        assert base.count(old) == 1
        b0 = f"p58_{name}_0.py"; open(b0, "w").write(base.replace(old, new))
        for s in SEEDS_ES:
            if not os.path.exists(f"p58{name}_es{s}.npz"):
                sh(f"ESSRC={b0} python3 escollect.py {s} 40 p58{name}_es{s}.npz")
        train("es", [f"p58{name}_es{s}.npz" for s in SEEDS_ES], f"p58_{name}_gbm_es.py")
        b1 = f"p58_{name}_1.py"
        open(b1, "w").write(splice(open(b0).read(), "gbm_es", open(f"p58_{name}_gbm_es.py").read()))
        for s in SEEDS_SX:
            if not os.path.exists(f"p58{name}_sx{s}.npz"):
                sh(f"SXSRC={b1} python3 sxcollect.py {s} 40 p58{name}_sx{s}.npz")
        train("sx", [f"p58{name}_sx{s}.npz" for s in SEEDS_SX], f"p58_{name}_gbm_sx.py")
        b2 = f"cand58_{name}.py"
        open(b2, "w").write(splice(open(b1).read(), "gbm_sx", open(f"p58_{name}_gbm_sx.py").read()))
        for s in EVAL:
            sh(f"LIBS=orxtpsgh python3 eval42.py {s} 40 {REF} {b0} {b2} > ev58{name}_{s}.log 2>&1")
            with open("pipe58_ozet.txt", "a") as f:
                f.write(f"{name} tohum {s}: {summary(f'ev58{name}_{s}.log')}\n")
    with open("pipe58_ozet.txt", "a") as f:
        f.write("BITTI\n")
