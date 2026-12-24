# Outliers and influential studies (Python)
import numpy as np
from common import *
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = m.load_dataset("dat.normand1999")
dat = m.escalc(measure="SMD", m1i=d["m1i"], sd1i=d["sd1i"], n1i=d["n1i"],
               m2i=d["m2i"], sd2i=d["sd2i"], n2i=d["n2i"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

res = m.rma(yi, vi, method="REML")

resid = m.residuals(res)          # raw residuals
rst = m.rstandard(res)            # standardised residuals
rsd = m.rstudent(res)             # externally standardised (studentised) residuals
hat = m.hatvalues(res)
wts = m.weights(res)

loo = m.leave1out(res)            # refit with each study left out in turn
inf = m.influence(res)            # all case-deletion diagnostics at once
cd = m.cooks_distance(res)
dfb = m.dfbetas(res)

keep = np.arange(len(yi)) != 2    # without study 3
res_wo = m.rma(yi[keep], vi[keep], method="REML")

m.plot_infl(inf)
plt.gcf().set_size_inches(9.3, 6.7)
plt.savefig("influence-plot-py.png", dpi=150)

I = inf.inf
out = dict(language="Python", full=grab(res), without3=grab(res_wo),
           resid=dict(raw=resid),
           rstandard=dict(resid=rst.resid, se=rst.se, z=rst.z),
           rstudent=dict(resid=rsd.resid, se=rsd.se, z=rsd.z),
           hat=dict(hat=hat, weight=wts),
           loo=dict(estimate=loo.estimate, se=loo.se, ci_lb=loo.ci_lb, ci_ub=loo.ci_ub,
                    tau2=loo.tau2, I2=loo.I2, Q=loo.Q),
           infl=dict(rstudent=I.rstudent, dffits=I.dffits, cook_d=I.cook_d, cov_r=I.cov_r,
                     tau2_del=I.tau2_del, QE_del=I.QE_del, hat=I.hat, weight=I.weight,
                     is_infl=np.asarray(inf.is_infl, float)),
           cooks=dict(cook_d=np.asarray(list(cd.values()), float) if hasattr(cd, "values") else cd),
           dfbetas=dict(intrcpt=dfb.intrcpt))
save_json(out, "results-influence-py.json")
