# Publication bias: funnel-based tests, trim-and-fill, fail-safe N, excess significance, selection models (Python)
import numpy as np
from common import *

d = m.load_dataset("dat.hackshaw1998")
yi, vi = np.asarray(d["yi"], float), np.asarray(d["vi"], float)
res = m.rma(yi, vi)

out = dict(language="Python", fit=grab(res))

# regression tests (Egger type): meta-regression on the standard error or on the sampling variance, and weighted regression
for nm in ("sei", "vi"):
    rt = m.regtest(res, predictor=nm)
    out[f"regtest_{nm}"] = dict(stat=rt.zval, pval=rt.pval, est=rt.est, ci_lb=rt.ci_lb, ci_ub=rt.ci_ub)
rt = m.regtest(res, model="lm")
out["regtest_lm"] = dict(stat=rt.zval, pval=rt.pval, df=rt.ddf, est=rt.est, ci_lb=rt.ci_lb, ci_ub=rt.ci_ub)

# rank correlation test
rk = m.ranktest(res)
out["ranktest"] = dict(tau=rk.tau, pval=rk.pval)

# trim and fill, two estimators of the number of missing studies
for est in ("L0", "R0"):
    tf = m.trimfill(res, estimator=est)
    fill = np.asarray(tf.fill, bool)
    out[f"trimfill_{est}"] = {**grab(tf), "k0": tf.k0, "se_k0": tf.se_k0,
                              "filled_yi": np.asarray(tf.yi)[fill], "filled_vi": np.asarray(tf.vi)[fill]}

# fail-safe N
for ty in ("Rosenthal", "Orwin", "Rosenberg", "General"):
    fs = m.fsn(yi, vi, type=ty)
    out[f"fsn_{ty}"] = dict(fsnum=fs.fsnum, pval=fs.pval)

# test of excess significance
te = m.tes(res)
out["tes"] = dict(O=te.O, E=te.E, OEratio=te.OEratio, stat=te.X2, pval=te.pval, theta_lim=te.theta_lim)

# selection models
def sel(sm):
    return dict(b=sm.beta, se=sm.se, tau2=sm.tau2, delta=sm.delta, se_delta=sm.se_delta, LRT=sm.LRT, LRTp=sm.LRTp, ll=sm.ll)
for ty in ("negexp", "halfnorm", "logistic"):
    out[f"sel_{ty}"] = sel(m.selmodel(res, type=ty))
out["sel_stepfun"] = sel(m.selmodel(res, type="stepfun", steps=[0.025]))
save_json(out, "results-pubbias-py.json")
