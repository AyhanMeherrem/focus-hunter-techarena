"""Round-2 early-stop expert: 16 seeds, platform-like libraries (t, h) get LW x weight on every event."""
import sys, numpy as np
from estrain import load, fit, SETS, proxy
from gbmexport import export
LOSS, LW, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
seeds = range(4001, 4017)
D = load([f"es{s}.npz" for s in seeds], LOSS)
D["sw"] = D["sw"] * np.where(np.isin(D["lib"], ["t", "h"]), LW, 1.0)
g = fit(D, SETS["perc"], nt=300)
open(out, "w").write(export(g, "gbm_es")); print("yazildi", out)
