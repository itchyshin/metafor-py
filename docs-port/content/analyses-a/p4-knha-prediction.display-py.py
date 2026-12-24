import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat = np.asarray(d["ablat"], float)
newlat = np.array([20.0, 35.0, 50.0]).reshape(-1, 1)

for tst in ["z", "knha", "adhoc"]:
    res = m.rma(yi, vi, method="REML", test=tst)               # random effects
    rg = m.rma(yi, vi, mods=ablat, method="REML", test=tst)    # latitude
    p1 = m.predict(res)
    p2 = m.predict(rg, newmods=newlat)
    print("re", tst, "ci.lb", res.ci_lb)
    print("re", tst, "ci.ub", res.ci_ub)
    print("re", tst, "pi.lb", p1.pi_lb)
    print("re", tst, "pi.ub", p1.pi_ub)
    print("lat", tst, "ci.lb", rg.ci_lb)
    print("lat", tst, "ci.ub", rg.ci_ub)
    print("lat", tst, "pred.pi.lb", p2.pi_lb)
    print("lat", tst, "pred.pi.ub", p2.pi_ub)
