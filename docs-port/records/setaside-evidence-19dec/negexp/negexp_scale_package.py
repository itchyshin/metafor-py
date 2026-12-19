"""E2b (19 Dec 2026): the package side of negexp_scale_R1.R: the two wald-scale cases of plot_selmodel.  Writes negexp-scale-package.tsv (variant, case, key, i, value).
Variants: "lane" = the 15-digit inputs of the comparison (data.json, hk_lane_15digits), "r17" = the 17-digit data of live R.
Usage: PYTHONPATH=<repo>/src OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg python negexp_scale_package.py   (from this folder)"""
import json
import warnings
import numpy as np
import metafor as mf
warnings.simplefilter("ignore")
D = json.load(open("data.json"))
with open("negexp-scale-package.tsv", "w") as fh:
    fh.write("variant\tcase\tkey\ti\tvalue\n")
    for var, src in (("lane", "hk_lane_15digits"), ("r17", "hk_live_R_17digits")):
        hk = {"yi": np.array(D[src]["yi"], float), "vi": np.array(D[src]["vi"], float)}
        res = mf.fit_call(mf.rma_uni, "yi", "vi", data=hk)
        for t in ("negexp", "negexp1"):
            s = mf.selmodel(res, type=t)
            out = mf.plot_selmodel(s, draw=False, ci="wald", scale=True, n=50)
            for k in ("ys", "ys.lb", "ys.ub"):
                for i, v in enumerate(np.asarray(out[k], float), 1):
                    fh.write(f"{var}\tsel/{t}/wald-scale\t{k}\t{i}\t{float(v)!r}\n")
print("ok")
