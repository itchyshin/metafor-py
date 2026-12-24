"""negexp (17 Dec 2026): the port side of negexp_R1.R: the four pd cases of plot_selmodel on the tree of py-e2-16dec (c3c1d959).
Writes negexp-package.tsv (variant, case, key, i, value).  Variants: "lane" = the 15-digit inputs.json of the pd lane (the gap the lane records), "r17" = the 17-digit data of live R.
Usage: PYTHONPATH=<export>/src OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg python negexp_package.py   (from this folder)"""
import json
import warnings
import numpy as np
import metafor as mf
warnings.simplefilter("ignore")
D = json.load(open("data.json"))
KEY = {"wald": "ys.ub", "boot-seed": "ys.lb"}
with open("negexp-package.tsv", "w") as fh:
    fh.write("variant\tcase\tkey\ti\tvalue\n")
    for var, src in (("lane", "hk_lane_15digits"), ("r17", "hk_live_R_17digits")):
        hk = {"yi": np.array(D[src]["yi"], float), "vi": np.array(D[src]["vi"], float)}
        res = mf.fit_call(mf.rma_uni, "yi", "vi", data=hk)
        for t in ("negexp", "negexp1"):
            s = mf.selmodel(res, type=t)
            for m, k in KEY.items():
                kw = dict(ci="wald", n=50) if m == "wald" else dict(ci=True, n=50, reps=200, seed=20261205)
                out = mf.plot_selmodel(s, draw=False, **kw)
                for i, v in enumerate(np.asarray(out[k], float), 1):
                    fh.write(f"{var}\tsel/{t}/{m}\t{k}\t{i}\t{float(v)!r}\n")
print("ok")
