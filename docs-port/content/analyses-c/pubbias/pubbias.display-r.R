library(metafor)
options(digits = 10)

dat <- dat.hackshaw1998
res <- rma(yi, vi, data = dat)                       # random-effects model, REML
cat("random-effects fit", res$beta, res$se, res$tau2, "\n")

# regression tests for funnel plot asymmetry
rt <- regtest(res, predictor = "sei")
cat("regtest sei", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, predictor = "vi")
cat("regtest vi", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, model = "lm")                     # classical weighted regression, t test
cat("regtest lm", rt$zval, rt$pval, rt$ddf, rt$est, rt$ci.lb, rt$ci.ub, "\n")

# rank correlation test
rk <- ranktest(res)
cat("ranktest", rk$tau, rk$pval, "\n")

# trim and fill
tf <- trimfill(res)                                  # estimator "L0" is the default
cat("trimfill L0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")
tf <- trimfill(res, estimator = "R0")
cat("trimfill R0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")

# fail-safe N
for (ty in c("Rosenthal", "Orwin", "Rosenberg", "General")) {
  fs <- fsn(yi, vi, data = dat, type = ty)
  cat("fsn", ty, fs$fsnum, "\n")
}

# test of excess significance
te <- tes(res)
cat("tes", te$O, te$E, te$OEratio, te$X2, te$pval, te$theta.lim, "\n")

# selection models
sm <- selmodel(res, type = "stepfun", steps = 0.025)
cat("selmodel stepfun", sm$beta, sm$tau2, sm$delta[2], sm$se.delta[2], sm$LRT, sm$LRTp, "\n")
for (ty in c("negexp", "halfnorm", "logistic")) {
  sm <- selmodel(res, type = ty)
  cat("selmodel", ty, sm$beta, sm$tau2, sm$delta, sm$se.delta, sm$LRT, sm$LRTp, "\n")
}
