# Usage: Rscript run_examples.R <lib-or-"system"> <outdir>
# Reruns the R code of the six docs-port worked examples and writes ONLY numeric outputs.
args <- commandArgs(trailingOnly = TRUE)
lib <- args[1]; outdir <- args[2]
if (lib != "system") .libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages({library(metafor); library(metadat); library(jsonlite)})
ver <- as.character(packageVersion("metafor"))
src <- dirname(system.file(package = "metafor"))
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)
num <- function(x) unname(as.numeric(x))
save <- function(id, vals) {
  out <- list(example = id, metafor_version = ver, metafor_library = src,
              R_version = R.version.string,
              note = "Numeric outputs only; no dataset rows.", values = vals)
  writeLines(toJSON(out, digits = NA, auto_unbox = TRUE, pretty = TRUE, na = "null"),
             file.path(outdir, paste0(id, ".json")))
}

## escalc-rr-bcg
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
v <- list()
for (i in seq_len(nrow(dat))) { v[[sprintf("yi[%d]", i)]] <- num(dat$yi[i]); v[[sprintf("vi[%d]", i)]] <- num(dat$vi[i]) }
save("escalc-rr-bcg", v)

## escalc-smd-normand
dat <- escalc(measure = "SMD", m1i = m1i, m2i = m2i, sd1i = sd1i, sd2i = sd2i,
              n1i = n1i, n2i = n2i, data = dat.normand1999, append = FALSE)
s <- summary(dat)
res <- rma(yi, vi, data = dat, method = "REML", control = list(threshold = 1e-12, maxiter = 1000))
p <- predict(res)
save("escalc-smd-normand", list(
  yi = num(s$yi), vi = num(s$vi), sei = num(s$sei), zi = num(s$zi), pval = num(s$pval),
  ci.lb = num(s$ci.lb), ci.ub = num(s$ci.ub),
  tau2 = res$tau2, se.tau2 = res$se.tau2, I2 = res$I2, H2 = res$H2, QE = res$QE, QEp = res$QEp,
  estimate = num(res$beta), se = res$se, zval = res$zval, pval_model = res$pval,
  ci.lb_model = res$ci.lb, ci.ub_model = res$ci.ub,
  pred = num(p$pred), pred.se = num(p$se), pred.ci.lb = num(p$ci.lb), pred.ci.ub = num(p$ci.ub),
  pi.lb = num(p$pi.lb), pi.ub = num(p$pi.ub)))

## leave1out-bcg
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat)
f <- c("estimate","se","zval","pval","ci.lb","ci.ub","Q","Qp","tau2","I2","H2")
v <- list()
l1 <- leave1out(res); l2 <- leave1out(res, transf = exp); l3 <- leave1out(res, cluster = dat$alloc)
for (k in f) {
  v[[paste0("leave1out(res): ", k)]] <- num(l1[[k]])
  v[[paste0("leave1out(res, transf=exp): ", k)]] <- num(l2[[k]])
  v[[paste0("leave1out(res, cluster=alloc): ", k)]] <- num(l3[[k]])
}
save("leave1out-bcg", v)

## regtest-ranktest-bcg
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat, method = "REML", control = list(threshold = 1e-12, maxiter = 1000))
rt <- regtest(res); rl <- regtest(res, model = "lm"); rk <- ranktest(res)
rn <- ranktest(dat$yi, dat$vi, exact = FALSE)
save("regtest-ranktest-bcg", list(
  "regtest, model = rma: z value" = rt$zval, "regtest, model = rma: p value" = rt$pval,
  "regtest, model = rma: intercept estimate" = num(rt$est),
  "regtest, model = rma: intercept CI lower" = num(rt$ci.lb),
  "regtest, model = rma: intercept CI upper" = num(rt$ci.ub),
  "regtest, model = lm: t value (reported as zval)" = rl$zval, "regtest, model = lm: p value" = rl$pval,
  "regtest, model = lm: dfs" = rl$dfs,
  "regtest, model = lm: intercept estimate" = num(rl$est),
  "regtest, model = lm: intercept CI lower" = num(rl$ci.lb),
  "regtest, model = lm: intercept CI upper" = num(rl$ci.ub),
  "ranktest: Kendall tau" = num(rk$tau), "ranktest: p value (exact)" = num(rk$pval),
  "ranktest, exact = FALSE: Kendall tau" = num(rn$tau),
  "ranktest, exact = FALSE: p value" = num(rn$pval)))

## rma-moderators-bcg
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, mods = ~ ablat + year, data = dat, method = "REML")
a <- anova(res, btt = 2); p <- predict(res, newmods = c(30, 1950))
v <- list()
nm <- c("intercept", "ablat", "year")
for (j in 1:3) {
  v[[paste0("estimate: ", nm[j])]] <- num(res$beta[j]); v[[paste0("se: ", nm[j])]] <- res$se[j]
  v[[paste0("z: ", nm[j])]] <- res$zval[j]; v[[paste0("p-value: ", nm[j])]] <- res$pval[j]
  v[[paste0("ci lower: ", nm[j])]] <- res$ci.lb[j]; v[[paste0("ci upper: ", nm[j])]] <- res$ci.ub[j]
}
v <- c(v, list(tau2 = res$tau2, "se of tau2" = res$se.tau2, "I2 (%)" = res$I2, H2 = res$H2,
  "R2 (%)" = res$R2, "QE (df=10)" = res$QE, "QE p-value" = res$QEp,
  "QM (df=2)" = res$QM, "QM p-value" = res$QMp,
  "anova btt=2: QM (df=1)" = a$QM, "anova btt=2: p-value" = a$QMp,
  "prediction at (ablat=30, year=1950)" = num(p$pred), "prediction se" = num(p$se),
  "prediction ci lower" = num(p$ci.lb), "prediction ci upper" = num(p$ci.ub),
  "prediction interval lower" = num(p$pi.lb), "prediction interval upper" = num(p$pi.ub)))
save("rma-moderators-bcg", v)

## rma-reml-confint-predict-bcg
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat, method="REML", control=list(threshold=1e-12, maxiter=1000))
ci <- confint(res)$random; p <- predict(res, transf=exp)
fs <- setNames(as.numeric(fitstats(res)), rownames(fitstats(res)))
v <- list(estimate = num(res$beta), se = res$se, zval = res$zval, pval = res$pval,
  ci_lb = res$ci.lb, ci_ub = res$ci.ub, tau2 = res$tau2, se_tau2 = res$se.tau2,
  I2 = res$I2, H2 = res$H2, QE = res$QE, QEp = res$QEp,
  logLik = num(fs["logLik"]), deviance = num(fs["deviance"]), AIC = num(fs["AIC"]),
  BIC = num(fs["BIC"]), AICc = num(fs["AICc"]))
rn <- c("tau^2" = "tau2", "tau" = "tau", "I^2(%)" = "I2_pct", "H^2" = "H2")
for (r in names(rn)) {
  v[[paste("confint", rn[[r]], "estimate")]] <- num(ci[r, "estimate"])
  v[[paste("confint", rn[[r]], "ci_lb")]] <- num(ci[r, "ci.lb"])
  v[[paste("confint", rn[[r]], "ci_ub")]] <- num(ci[r, "ci.ub"])
}
v <- c(v, list("predict exp pred" = num(p$pred), "predict exp ci_lb" = num(p$ci.lb),
  "predict exp ci_ub" = num(p$ci.ub), "predict exp pi_lb" = num(p$pi.lb),
  "predict exp pi_ub" = num(p$pi.ub)))
save("rma-reml-confint-predict-bcg", v)
cat("metafor", ver, "from", src, "\n")
