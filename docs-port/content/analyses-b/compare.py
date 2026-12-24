# Compares the three results files of each item; prints the largest absolute difference per quantity.
import json, sys
import numpy as np
def flat(x):
    return np.array(x, dtype=float).ravel() if x is not None else None
out = {}
for item in ["binary", "multilevel", "multivariate"]:
    R, P, J = (json.load(open(f"{item}/results_{l}.json")) for l in ("R", "Python", "Julia"))
    rows = []
    def cmp(path, a, b, c):
        try:
            fa, fb, fc = flat(a), flat(b), flat(c)
            if fa.shape != fb.shape or fa.shape != fc.shape:
                rows.append((path, "SHAPE", fa.shape, fb.shape, fc.shape)); return
            rows.append((path, float(np.max(np.abs(fa - fb))), float(np.max(np.abs(fa - fc))), float(np.max(np.abs(fb - fc)))))
        except Exception as e:
            rows.append((path, "ERR", str(e), None, None))
    for mname, mr in R["models"].items():
        for key, val in mr.items():
            if key in ("converged",): continue
            if val is None: continue
            cmp(f"{mname}.{key}", val, P["models"][mname].get(key), J["models"][mname].get(key))
    for key in ("V_diag_sum", "V_dim"):
        if key in R: cmp(key, R[key], P[key], J[key])
    if "lrt_cs_vs_un" in R:
        for k in R["lrt_cs_vs_un"]: cmp("lrt." + k, R["lrt_cs_vs_un"][k], P["lrt_cs_vs_un"][k], J["lrt_cs_vs_un"][k])
    print("==", item)
    for r in rows:
        flag = "" if isinstance(r[1], str) or max(r[1:4]) <= 1e-6 else "   <-- over 1e-6"
        print(r, flag)
