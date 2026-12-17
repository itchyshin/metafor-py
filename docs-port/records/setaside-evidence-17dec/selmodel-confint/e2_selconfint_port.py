"""E2 (17 Dec 2026): the port side of e2_selconfint_R1.R: the same call (ML fit of dat.bcg, selmodel type "beta", confint(sel, delta = 1)) on the E2 tree.  Writes e2-selconfint-port.tsv (element, value).
Usage: PYTHONPATH=<export>/src python e2_selconfint_port.py   (from this folder; data.json is the bcg data of the argument sweep)"""
import json
import numpy as np
import metafor as mf
d = json.load(open("data.json"))["bcg"]
dat = {k: d[k] for k in ("yi", "vi", "slab")}
fit = mf.rma(yi="yi", vi="vi", data=dat, method="ML", slab="slab")
sel = mf.selmodel(fit, type="beta")
ci = mf.confint(sel, delta=1)
r = np.asarray(ci.random if hasattr(ci, "random") else ci["random"], float).ravel()
with open("e2-selconfint-port.tsv", "w") as fh:
    fh.write("element\tvalue\n")
    for i, v in enumerate(r, 1):
        fh.write(f"random[{i}]\t{float(v)!r}\n")
print(r)
