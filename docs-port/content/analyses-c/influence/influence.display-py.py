import numpy as np
import matplotlib.pyplot as plt
import metafor as m

np.set_printoptions(precision=10, linewidth=200)

d = m.load_dataset("dat.normand1999")
dat = m.escalc(measure="SMD", m1i=d["m1i"], sd1i=d["sd1i"], n1i=d["n1i"],
               m2i=d["m2i"], sd2i=d["sd2i"], n2i=d["n2i"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
res = m.rma(yi, vi, method="REML")

raw = m.residuals(res)        # raw residuals
rst = m.rstandard(res)        # standardised residuals
rsd = m.rstudent(res)         # externally standardised residuals
hat = m.hatvalues(res)
wts = m.weights(res)          # percentage weights
loo = m.leave1out(res)        # refit with each study left out in turn
inf = m.influence(res)        # all case-deletion diagnostics at once
cd = m.cooks_distance(res)
dfb = m.dfbetas(res)

m.plot_infl(inf)              # the influence plot
plt.savefig("influence-plot.png", dpi=150)

keep = np.arange(len(yi)) != 2                     # without study 3
res_wo = m.rma(yi[keep], vi[keep], method="REML")

print("full estimate", res.beta)
print("full tau2", res.tau2)
print("resid raw", raw)
print("rstandard z", rst.z)
print("rstudent z", rsd.z)
print("hat", hat)
print("weights", wts)
print("loo estimate", loo.estimate)
print("loo tau2", loo.tau2)
print("cooks", cd)
print("dfbetas", dfb.intrcpt)
print("infl dffits", inf.inf.dffits)
print("infl flagged", inf.is_infl.astype(float))
print("without3 estimate", res_wo.beta)
print("without3 se", res_wo.se)
print("without3 tau2", res_wo.tau2)
print("without3 I2", res_wo.I2)
