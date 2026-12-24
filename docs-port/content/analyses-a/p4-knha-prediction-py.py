# Page 4: Knapp-Hartung adjustment and prediction intervals on the BCG trials (Python)
import numpy as np
from common import *

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat = np.asarray(d["ablat"], float)

def prd(res, newmods=None):
    p = m.predict(res) if newmods is None else m.predict(res, newmods=newmods)
    return dict(pred=p.pred, se=p.se, ci_lb=p.ci_lb, ci_ub=p.ci_ub, pi_lb=p.pi_lb, pi_ub=p.pi_ub)

out = dict(language="Python")
newlat = np.array([20.0, 35.0, 50.0]).reshape(-1, 1)
for tst in ["z", "knha", "adhoc"]:
    res = m.rma(yi, vi, method="REML", test=tst)
    out[f"re_{tst}"] = {**grab(res), "pred": prd(res)}
    rg = m.rma(yi, vi, mods=ablat, method="REML", test=tst)
    out[f"lat_{tst}"] = {**grab(rg), "pred": prd(rg, newlat)}
save_json(out, "results-p4-knha-prediction-py.json")
