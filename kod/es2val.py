"""Held-out check for round 2 settings: train 4001-4014, test 4015-4016."""
import numpy as np
from estrain import load, fit, SETS, proxy
for LOSS, LW in ((5.0, 1.0), (5.0, 2.0), (8.0, 2.0)):
    Dtr = load([f"es{s}.npz" for s in range(4001, 4015)], LOSS); Dte = load(["es4015.npz", "es4016.npz"], LOSS)
    Dtr["sw"] = Dtr["sw"] * np.where(np.isin(Dtr["lib"], ["t", "h"]), LW, 1.0)
    g = fit(Dtr, SETS["perc"], nt=300); p = g.predict_proba(Dte["X"])[:, 1]
    print(f"LOSS {LOSS} LW {LW}: " + " | ".join(f"T{T}: {e:+7.0f} k{l} r{r}" for T in (0.8, 0.85, 0.9) for e, l, r, n in [proxy(p, Dte, T)]),
          "|| t+h " + " | ".join(f"T{T}: {e:+6.0f} k{l} r{r}" for T in (0.8, 0.85, 0.9) for e, l, r, n in [proxy(p, Dte, T, "th")]), flush=True)
