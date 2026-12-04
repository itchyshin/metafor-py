# Publication bias: funnel-based tests, trim-and-fill, fail-safe N, excess significance, selection models (R)
source("common.R")

dat <- dat.hackshaw1998
res <- rma(yi, vi, data = dat)

out <- list(language = "R", version = as.character(packageVersion("metafor")), fit = grab(res))

# regression tests (Egger type): meta-regression on the standard error or on the sampling variance, and weighted regression
for (nm in c("sei", "vi")) {
  rt <- regtest(res, predictor = nm)
  out[[paste0("regtest_", nm)]] <- list(stat = num(rt$zval), pval = num(rt$pval), est = num(rt$est),
                                        ci_lb = num(rt$ci.lb), ci_ub = num(rt$ci.ub))
}
rt <- regtest(res, model = "lm")
out$regtest_lm <- list(stat = num(rt$zval), pval = num(rt$pval), df = num(rt$ddf), est = num(rt$est),
                       ci_lb = num(rt$ci.lb), ci_ub = num(rt$ci.ub))

# rank correlation test
rk <- ranktest(res)
out$ranktest <- list(tau = num(rk$tau), pval = num(rk$pval))

# trim and fill, two estimators of the number of missing studies
for (est in c("L0", "R0")) {
  tf <- trimfill(res, estimator = est)
  out[[paste0("trimfill_", est)]] <- c(grab(tf), list(k0 = num(tf$k0), se_k0 = num(tf$se.k0),
                                                     filled_yi = num(tf$yi[tf$fill]), filled_vi = num(tf$vi[tf$fill])))
}

# fail-safe N
for (ty in c("Rosenthal", "Orwin", "Rosenberg", "General")) {
  fs <- fsn(yi, vi, data = dat, type = ty)
  out[[paste0("fsn_", ty)]] <- list(fsnum = num(fs$fsnum), pval = num(fs$pval))
}

# test of excess significance
te <- tes(res)
out$tes <- list(O = num(te$O), E = num(te$E), OEratio = num(te$OEratio), stat = num(te$X2),
                pval = num(te$pval), theta_lim = num(te$theta.lim))

# selection models
for (ty in c("negexp", "halfnorm", "logistic")) {
  sm <- selmodel(res, type = ty)
  out[[paste0("sel_", ty)]] <- list(b = num(sm$beta), se = num(sm$se), tau2 = num(sm$tau2), delta = num(sm$delta),
                                    se_delta = num(sm$se.delta), LRT = num(sm$LRT), LRTp = num(sm$LRTp), ll = num(sm$ll))
}
sm <- selmodel(res, type = "stepfun", steps = 0.025)
out$sel_stepfun <- list(b = num(sm$beta), se = num(sm$se), tau2 = num(sm$tau2), delta = num(sm$delta),
                        se_delta = num(sm$se.delta), LRT = num(sm$LRT), LRTp = num(sm$LRTp), ll = num(sm$ll))
save_json(out, "results-pubbias-r.json")
