import os, sys, numpy as np, importlib
sys.path.insert(0, "/Users/z3437171/metafor-work/metafor-py-m2/src")
sys.path.insert(0, "/Users/z3437171/metafor-work/metafor-py-m2/tests/port")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metafor, metafor.rma_uni; RU = sys.modules["metafor.rma_uni"]
from probe_drmnf import nlminb_f
import test_w2_rma as T
import w2_common as C
orig = RU.minimize_newton
def via_port(fun, x0, jac, **kw):
    x, f, code, it, nf = nlminb_f(lambda a: float(fun(a)), np.asarray(x0, float))
    return x, {"code": code}
cases = [c for c in T._O["cases"] if c["id"].startswith("ls-")] if "cases" in T._O else None
if cases is None:
    print(list(T._O)[:10]); sys.exit()
strict = {}
def run(patch):
    RU.minimize_newton = via_port if patch else orig
    C.OPT_GAP.clear()  # strict default tolerance (rtol 1e-8) for the measurement only
    res = {}
    for c in cases:
        p = T.check_case(c)
        res[c["id"]] = p
    return res
a = run(False); b = run(True)
for cid in a:
    def worst(ps):
        import re
        m = [float(x) for x in re.findall(r"maxrel ([0-9.e+-]+)", " ".join(ps))]
        return (max(m) if m else 0.0), len(ps)
    wa, na = worst(a[cid]); wb, nb = worst(b[cid])
    print("%-24s  current: %2d fail, worst rel %.2e   R-PORT drmnf: %2d fail, worst rel %.2e" % (cid, na, wa, nb, wb))
    if cid == "ls-norm": print("   current:", a[cid][:3], "\n   drmnf:", b[cid][:3])
print("---- remaining under drmnf")
for cid in ("ls-REML","ls-scale-only","ls-btt","ls-scale-2"):
    print(cid, [p.split(" got")[0] for p in b[cid]])
