import sys
from sxtrain import load, fit
from gbmexport import export
LOSS, out = float(sys.argv[1]), sys.argv[2]
D = load([f"sx{s}.npz" for s in range(4301, 4311)], LOSS); g = fit(D)
open(out, "w").write(export(g, "gbm_es")); print("yazildi", out)
