# Heterogeneity on the BCG vaccine trials: Q, I2, H2, tau2, confidence intervals, prediction intervals
import json, numpy as np
from scipy import stats
import metafor as mf

def fl(x):
    return [float(v) for v in np.atleast_1d(np.asarray(x, dtype=float)).ravel()]

d = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
out = dict(item="heterogeneity", language="Python", models={})

ee = mf.rma_uni(yi, vi, method="EE")
out["models"]["equal"] = dict(QE=fl(ee.QE), QEp=fl(ee.QEp), df=ee.k - 1, k=ee.k, beta=fl(ee.beta), se=fl(ee.se))

for mth in ["DL", "REML", "ML", "PM"]:
    r = mf.rma_uni(yi, vi, method=mth)
    out["models"]["est_" + mth.lower()] = dict(tau2=fl(r.tau2), tau=fl(np.sqrt(r.tau2)), I2=fl(r.I2), H2=fl(r.H2),
        se_tau2=fl(r.se_tau2), beta=fl(r.beta), se=fl(r.se), ci_lb=fl(r.ci_lb), ci_ub=fl(r.ci_ub))
res = mf.rma_uni(yi, vi, method="REML")

def ci(c):
    return {k: fl(np.asarray(c.random)[i]) for i, k in enumerate(["tau2", "tau", "I2", "H2"])}
out["models"]["ci_qp_reml"] = ci(mf.confint(res))
out["models"]["ci_pl_reml"] = ci(mf.confint(res, type="PL"))
out["models"]["ci_qp_dl"] = ci(mf.confint(mf.rma_uni(yi, vi, method="DL")))

wi = 1 / vi
vt = (res.k - 1) * wi.sum() / (wi.sum() ** 2 - (wi ** 2).sum())
tau2 = float(res.tau2)
b, se = float(res.beta[0]), float(res.se[0])
half = stats.norm.ppf(0.975) * np.sqrt(tau2 + se ** 2)
out["models"]["by_hand"] = dict(vt=vt, I2=100 * tau2 / (tau2 + vt), H2=(tau2 + vt) / vt, pi_lb=b - half, pi_ub=b + half)

p = mf.predict(res)
out["models"]["predict"] = dict(pred=fl(p.pred), se=fl(p.se), ci_lb=fl(p.ci_lb), ci_ub=fl(p.ci_ub), pi_lb=fl(p.pi_lb), pi_ub=fl(p.pi_ub))

rg = mf.rma_uni(yi, vi, mods=np.asarray(d["ablat"], float), method="REML")
pl = mf.predict(rg, newmods=np.array([20.0, 35.0, 50.0]).reshape(-1, 1))
out["models"]["latitude"] = dict(QE=fl(rg.QE), QEp=fl(rg.QEp), df=rg.k - rg.p, QM=fl(rg.QM), QMp=fl(rg.QMp),
    tau2=fl(rg.tau2), tau=fl(np.sqrt(rg.tau2)), I2=fl(rg.I2), H2=fl(rg.H2), R2=fl(rg.R2), se_tau2=fl(rg.se_tau2),
    beta=fl(rg.beta), se=fl(rg.se), pi_lb=fl(pl.pi_lb), pi_ub=fl(pl.pi_ub), ci_lb_pred=fl(pl.ci_lb), ci_ub_pred=fl(pl.ci_ub))
out["models"]["ci_qp_latitude"] = ci(mf.confint(rg))
with open("results_Python.json", "w") as fh:
    json.dump(out, fh, indent=1)
print("ok")
