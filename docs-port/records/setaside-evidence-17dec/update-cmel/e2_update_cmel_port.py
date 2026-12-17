"""CM.EL R2 evidence, port side (E2, 17 December 2026; copy of py-cmel-16dec/evidence/cmel-port-values.py restricted to the update() data set usD, ML): the same fits as cmel-r2-evidence.R, with the package at the E2 build (local git commit named in NOTES.md),
default call (no hessianCtrl, no hesspack).  Output cmel-r2-evidence-port.tsv (data, method, setting = port, quantity, value).
Usage: PYTHONPATH=<export>/src PYTHONHASHSEED=0 python cmel-port-values.py <out.tsv>"""
import sys, warnings
import numpy as np
from metafor.rma_glmm import rma_glmm
import metafor
D = {
 "pcT": ([10, 8, 15, 3, 12, 7, 9, 20], [90, 92, 85, 97, 88, 93, 91, 80], [5, 9, 6, 7, 4, 10, 8, 12], [95, 91, 94, 93, 96, 90, 92, 88]),
 "rtT": ([12, 9, 16, 4, 13, 8, 10, 21], [88, 91, 84, 96, 87, 92, 90, 79], [6, 10, 7, 8, 5, 11, 9, 13], [94, 90, 93, 92, 95, 89, 91, 87]),
 "usD": ([20, 5, 30, 8, 25, 9, 12, 6, 28, 4], [40, 35, 40, 27, 40, 36, 38, 24, 47, 21], [10, 9, 12, 15, 10, 13, 19, 12, 8, 10], [50, 32, 57, 18, 52, 33, 29, 17, 66, 14])}
bcg = metafor.load_dataset("dat.bcg")
D["bcg"] = tuple(list(np.asarray(bcg[c], float)) for c in ("tpos", "tneg", "cpos", "cneg"))
rows = []
for dn, m in (("usD", "ML"),):
    a, b, c, d = [np.array(x, float) for x in D[dn]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = rma_glmm(measure="OR", ai=a, bi=b, ci=c, di=d, model="CM.EL", method=m)
    g = lambda x: float(np.ravel(x)[0])
    q = dict(beta=g(f.beta), se=g(f.se), vb=float(np.asarray(f.vb).reshape(-1)[0]), zval=g(f.zval), pval=g(f.pval), **{"ci.lb": g(f.ci_lb), "ci.ub": g(f.ci_ub)},
             **{"se.tau2": (np.nan if getattr(f, "se_tau2", None) is None else g(f.se_tau2)), "QE.Wld": g(f.QE_Wld), "QEp.Wld": g(f.QEp_Wld), "QM": g(f.QM), "QMp": g(f.QMp)})
    for k, v in q.items():
        rows.append("%s\t%s\tport\t%s\t%s" % (dn, m, k, repr(float(v))))
open(sys.argv[1], "w").write("data\tmethod\tsetting\tquantity\tvalue\n" + "\n".join(rows) + "\n")
print(len(rows), "rows")
