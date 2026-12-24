import os, sys, numpy as np, json
sys.path.insert(0, "/Users/z3437171/metafor-work/metafor-py-m2/src")
sys.path.insert(0, "/Users/z3437171/metafor-work/metafor-py-m2/tests/port")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metafor, metafor._mv_optim as MO
from probe_drmnf import nlminb_f
import test_w5_mv as T
orig = MO.MVLik.optimise
def patched(self, par0, optimizer="nlminb", optmethod="BFGS", optcontrol=None, extra_starts=None):
    if optimizer != "nlminb" or (optcontrol and len(optcontrol)):
        return orig(self, par0, optimizer, optmethod, optcontrol, extra_starts)
    par0 = np.asarray(par0, float).copy(); fr = np.where(self.free)[0]
    if len(fr) == 0: return orig(self, par0, optimizer, optmethod, optcontrol, extra_starts)
    def fun(x):
        pp = par0.copy(); pp[fr] = x; v = self.negll(pp); return float(v) if np.isfinite(v) else np.inf
    x, f, code, it, nf = nlminb_f(fun, par0[fr])
    pp = par0.copy(); pp[fr] = x
    return pp, dict(converged=code in (3,4,5,6), gnorm=float("nan"), nfree=len(fr), optimizer="nlminb", engine="PORT drmnf (compiled R)", code=int(code))
ids = [i for i in T._NOERR if (T.CASES[i]["spec"].get("control") or {}).get("optimizer", "nlminb") in ("nlminb",)] if True else T._NOERR
def run(p):
    MO.MVLik.optimise = patched if p else orig; T._CACHE.clear()
    out = {}
    for cid in ids:
        rep = []
        try: T.compare_full(cid, rep)
        except Exception as e: out[cid] = ("ERR %s" % str(e)[:80], 0, 0); continue
        bad = [(nm, g[1]) for (_, nm, g, (rt, at)) in rep if not (g[0] <= at + rt * 0 or g[1] <= T.RTOL or g[0] <= T.ATOL)]
        out[cid] = (max([b[1] for b in bad], default=0.0), len(bad), len(rep))
    return out
a = run(False); b = run(True)
n_a = sum(1 for c in ids if isinstance(a[c][0], float) and a[c][1] == 0); n_b = sum(1 for c in ids if isinstance(b[c][0], float) and b[c][1] == 0)
print("cases", len(ids), "strict-clean current", n_a, "strict-clean drmnf", n_b)
for c in ids:
    if a[c][1] or b[c][1] or isinstance(a[c][0], str) or isinstance(b[c][0], str):
        fa = a[c][0] if isinstance(a[c][0], str) else "%2d bad, worst %.1e" % (a[c][1], a[c][0])
        fb = b[c][0] if isinstance(b[c][0], str) else "%2d bad, worst %.1e" % (b[c][1], b[c][0])
        print("%-28s current: %-22s drmnf: %s" % (c, fa, fb))
