# Page 3: heterogeneity estimators compared on the BCG trials (Python)
import numpy as np
from common import *

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

out = dict(language="Python")
for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]:
    res = m.rma(yi, vi, method=est)
    ci = np.asarray(m.confint(res).random)    # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    out[est] = {**grab(res), "ci_tau2": ci[0], "ci_tau": ci[1], "ci_I2": ci[2], "ci_H2": ci[3]}
save_json(out, "results-p3-tau2-estimators-py.json")
