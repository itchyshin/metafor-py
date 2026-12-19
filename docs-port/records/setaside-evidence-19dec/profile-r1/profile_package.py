"""E2b (19 December 2026): the values of this package for the case psel/bcg-logistic/tau2=1 of the profile comparison (rma(yi, vi, method = "REML") of bcg, selmodel(type = "logistic"),
profile(tau2 = 1, steps = 6)), computed from data.json (the 15-digit inputs of the comparison).  Usage: PYTHONPATH=<repo>/src python profile_package.py <out.tsv>; prints the commit named in PORT_COMMIT."""
import json, os, sys, warnings
import numpy as np
import metafor as mp
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "data.json")))["bcg"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    fit = mp.rma(yi=d["yi"], vi=d["vi"], method="REML")
    sel = mp.selmodel(fit, type="logistic")
    pr = mp.profile(sel, tau2=1, steps=6, progbar=False, plot=False)
def get(o, k):
    v = o[k] if isinstance(o, dict) else getattr(o, k.replace(".", "_"), None) if not hasattr(o, k) else getattr(o, k)
    return np.asarray(v, float).ravel()
import numpy, scipy, platform
with open(sys.argv[1], "w") as fh:
    fh.write("key\ti\tvalue\n")
    for k in ("ll", "beta", "ci.lb", "ci.ub"):
        for i, v in enumerate(get(pr, k)):
            fh.write("%s\t%d\t%r\n" % (k, i + 1, float(v)))
    fh.write("#stack\t0\tPython %s, NumPy %s, SciPy %s, %s; port commit %s\n" % (platform.python_version(), numpy.__version__, scipy.__version__, platform.platform(), os.environ.get("PORT_COMMIT", "")))
