# Page 1: random-effects model and meta-regression on the BCG trials (Python)
import numpy as np
from common import *

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat, year = np.asarray(d["ablat"], float), np.asarray(d["year"], float)

res0 = m.rma(yi, vi, method="REML")                                   # no moderators
res1 = m.rma(yi, vi, mods=ablat, method="REML")                       # latitude
res2 = m.rma(yi, vi, mods=np.column_stack([ablat, year]), method="REML")

newlat = np.array([20.0, 35.0, 50.0])
pr = m.predict(res1, newmods=newlat.reshape(-1, 1))
pred = dict(newmods=newlat, pred=pr.pred, se=pr.se, ci_lb=pr.ci_lb, ci_ub=pr.ci_ub,
            pi_lb=pr.pi_lb, pi_ub=pr.pi_ub)

out = dict(language="Python", re=grab(res0), lat=grab(res1), latyear=grab(res2), pred_lat=pred)
save_json(out, "results-p1-bcg-metaregression-py.json")
