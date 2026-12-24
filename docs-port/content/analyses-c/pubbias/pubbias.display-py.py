import numpy as np
import metafor as m

d = m.load_dataset("dat.hackshaw1998")
yi, vi = np.asarray(d["yi"]), np.asarray(d["vi"])
res = m.rma(yi, vi)                                  # random-effects model, REML
print("random-effects fit", res.beta, res.se, res.tau2)

# regression tests for funnel plot asymmetry
rt = m.regtest(res, predictor="sei")
print("regtest sei", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
rt = m.regtest(res, predictor="vi")
print("regtest vi", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
rt = m.regtest(res, model="lm")                      # classical weighted regression, t test
print("regtest lm", rt.zval, rt.pval, rt.ddf, rt.est, rt.ci_lb, rt.ci_ub)

# rank correlation test
rk = m.ranktest(res)
print("ranktest", rk.tau, rk.pval)

# trim and fill
tf = m.trimfill(res)                                 # estimator "L0" is the default
print("trimfill L0", tf.k0, tf.se_k0, tf.beta, tf.ci_lb, tf.ci_ub)
tf = m.trimfill(res, estimator="R0")
print("trimfill R0", tf.k0, tf.se_k0, tf.beta, tf.ci_lb, tf.ci_ub)

# fail-safe N
for ty in ["Rosenthal", "Orwin", "Rosenberg", "General"]:
    fs = m.fsn(yi, vi, type=ty)
    print("fsn", ty, fs.fsnum)

# test of excess significance
te = m.tes(res)
print("tes", te.O, te.E, te.OEratio, te.X2, te.pval, te.theta_lim)

# selection models
sm = m.selmodel(res, type="stepfun", steps=[0.025])
print("selmodel stepfun", sm.beta, sm.tau2, sm.delta[1], sm.se_delta[1], sm.LRT, sm.LRTp)
for ty in ["negexp", "halfnorm", "logistic"]:
    sm = m.selmodel(res, type=ty)
    print("selmodel", ty, sm.beta, sm.tau2, sm.delta, sm.se_delta, sm.LRT, sm.LRTp)
