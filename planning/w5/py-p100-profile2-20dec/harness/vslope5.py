import json, numpy as np, sys
import metafor as mf
from metafor import _mv_optim as M
o = json.load(open(sys.argv[1]))
def num(z): return np.nan if z is None else float(z)
d = {k: np.array([num(z) for z in v]) for k, v in o["datasets"]["kon"].items()}
LOG = open(sys.argv[2], "w")
orig = M.nlminb
def wrapped(start, f, *a, **k):
    def g(x):
        v = f(x)
        LOG.write(" ".join(float(z).hex() for z in list(np.ravel(x)) + [v]) + "\n")
        return v
    return orig(start, g, *a, **k)
M.nlminb = wrapped
r = mf.rma_mv(d["yi"], d["vi"], data=d, random="~ year | district", struct="GEN")
LOG.close()
