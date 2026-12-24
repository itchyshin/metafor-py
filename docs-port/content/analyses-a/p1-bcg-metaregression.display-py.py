import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat, year = np.asarray(d["ablat"], float), np.asarray(d["year"], float)

res0 = m.rma(yi, vi, method="REML")                                # no moderators
res1 = m.rma(yi, vi, mods=ablat, method="REML")                    # latitude
res2 = m.rma(yi, vi, mods=np.column_stack([ablat, year]), method="REML")

pr = m.predict(res1, newmods=np.array([[20.0], [35.0], [50.0]]))

print("re estimate", res0.beta)
print("re tau2", res0.tau2)
print("re I2", res0.I2)
print("lat estimate", res1.beta)
print("lat se", res1.se)
print("lat QM", res1.QM)
print("latyear estimate", res2.beta)
print("pred estimate", pr.pred)
print("pred pi.lb", pr.pi_lb)
print("pred pi.ub", pr.pi_ub)
