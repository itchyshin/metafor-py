using Metafor

d = load_dataset("dat.hackshaw1998")
res = rma(d.yi, d.vi)                                # random-effects model, REML
println("random-effects fit ", res.beta, " ", res.se, " ", res.tau2)

# regression tests for funnel plot asymmetry
rt = regtest(res; predictor = "sei")
println("regtest sei ", rt.zval, " ", rt.pval, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)
rt = regtest(res; predictor = "vi")
println("regtest vi ", rt.zval, " ", rt.pval, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)
rt = regtest(res; model = "lm")                      # classical weighted regression, t test
println("regtest lm ", rt.zval, " ", rt.pval, " ", rt.ddf, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)

# rank correlation test
rk = ranktest(res)
println("ranktest ", rk.tau, " ", rk.pval)

# trim and fill
tf = trimfill(res)                                   # estimator "L0" is the default
println("trimfill L0 ", tf.k0, " ", tf.se_k0, " ", tf.beta, " ", tf.ci_lb, " ", tf.ci_ub)
tf = trimfill(res; estimator = "R0")
println("trimfill R0 ", tf.k0, " ", tf.se_k0, " ", tf.beta, " ", tf.ci_lb, " ", tf.ci_ub)

# fail-safe N
for ty in ["Rosenthal", "Orwin", "Rosenberg", "General"]
    fs = fsn(d.yi; vi = d.vi, type = ty)
    println("fsn ", ty, " ", fs.fsnum)
end

# test of excess significance
te = tes(res)
println("tes ", te.O, " ", te.E, " ", te.OEratio, " ", te.X2, " ", te.pval, " ", te.theta_lim)

# selection models
sm = selmodel(res; type = "stepfun", steps = [0.025])
println("selmodel stepfun ", sm.beta, " ", sm.tau2, " ", sm.delta[2], " ", sm.se_delta[2], " ", sm.LRT, " ", sm.LRTp)
for ty in ["negexp", "halfnorm", "logistic"]
    s = selmodel(res; type = ty)
    println("selmodel ", ty, " ", s.beta, " ", s.tau2, " ", s.delta, " ", s.se_delta, " ", s.LRT, " ", s.LRTp)
end
