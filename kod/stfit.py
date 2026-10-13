import sys
from sttrain import load, fit, cat
from gbmexport import export
LOSS, nt, dp, out = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
D = cat([load(f, LOSS) for f in ("st2001.npz", "st2002.npz", "st2003.npz", "st2004.npz")]); g = fit(D, nt, dp)
open(out, "w").write(export(g, "gbm_stk")); print("yazildi", out)
