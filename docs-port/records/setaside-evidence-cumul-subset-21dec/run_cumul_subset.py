"""cumul(<rma.uni fitted with subset>)["data"] in this package: evidence for the intended difference of 21 Dec 2026.
Run from this folder with PYTHONPATH=<repo>/src:  python run_cumul_subset.py"""
import json

import numpy as np

import metafor as mf

dat = {"yi": np.array([0.3, 0.2, 0.1, 0.5, -0.2, 0.4]), "vi": np.array([0.1, 0.2, 0.3, 0.1, 0.2, 0.1]),
       "yr": np.array([5, 3, 6, 1, 2, 4], dtype=float), "g": np.array(list("abcdef"))}
res = mf.rma("yi", "vi", data=dat, subset=np.array([False, True, True, False, True, True]))
calls = {"default": {}, "order": {"order": "yr"}, "decreasing": {"order": "yr", "decreasing": True}}
out = {"cases": {}}
for nm, kw in calls.items():
    cu = mf.cumul(res, **kw)
    d = cu["data"]
    d = {c: np.asarray(d[c]) for c in (d.keys() if isinstance(d, dict) else d.columns)}
    out["cases"][nm] = {"slab": [int(v) for v in cu["slab"]], "estimate": [float(v) for v in cu["estimate"]],
                        "data": {c: v.tolist() for c, v in d.items()}}
with open("out-py.json", "w") as fh:
    json.dump(out, fh, indent=1)
    fh.write("\n")
