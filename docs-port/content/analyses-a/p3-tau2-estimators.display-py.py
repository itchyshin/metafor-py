import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]:
    res = m.rma(yi, vi, method=est)
    ci = np.asarray(m.confint(res).random)    # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    print(est, "estimate", res.beta)
    print(est, "tau2", res.tau2)
    print(est, "I2", res.I2)
    print(est, "tau2 CI", ci[0])
