# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
import numpy as np
import metafor as mf

d = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee = mf.rma_uni(yi, vi, method="EE")
print(ee)

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res = mf.rma_uni(yi, vi, method="REML")
print(res)

# other estimators of tau^2, for comparison
dl = mf.rma_uni(yi, vi, method="DL")
ml = mf.rma_uni(yi, vi, method="ML")
pm = mf.rma_uni(yi, vi, method="PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp = mf.confint(res)
ci_pl = mf.confint(res, type="PL")
print(ci_qp)
print(ci_pl)

# I^2 by hand: tau^2 against the typical sampling variance
wi = 1 / vi
vt = (res.k - 1) * wi.sum() / (wi.sum() ** 2 - (wi ** 2).sum())
print(100 * res.tau2 / (res.tau2 + vt))

# 95% prediction interval for the true effect in a new trial
pred = mf.predict(res)
print(pred)

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg = mf.rma_uni(yi, vi, mods=np.asarray(d["ablat"], float), method="REML")
print(rg)
print(mf.confint(rg))
pred_lat = mf.predict(rg, newmods=np.array([20.0, 35.0, 50.0]).reshape(-1, 1))
print(pred_lat)
