# Heterogeneity on the BCG vaccine trials: Q, I2, H2, tau2, confidence intervals, prediction intervals
library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
num <- function(x) as.numeric(unname(x))
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
out <- list(item = "heterogeneity", language = "R", version = as.character(packageVersion("metafor")), models = list())

# Q test from the equal-effects model
ee <- rma(yi, vi, data = dat, method = "EE")
out$models$equal <- list(QE = num(ee$QE), QEp = num(ee$QEp), df = ee$k - 1, k = ee$k, beta = num(ee$beta), se = num(ee$se))

# tau2, tau, I2, H2 from four estimators
for (mth in c("DL", "REML", "ML", "PM")) {
  r <- rma(yi, vi, data = dat, method = mth)
  out$models[[paste0("est_", tolower(mth))]] <- list(tau2 = num(r$tau2), tau = sqrt(num(r$tau2)), I2 = num(r$I2), H2 = num(r$H2),
    se_tau2 = num(r$se.tau2), beta = num(r$beta), se = num(r$se), ci_lb = num(r$ci.lb), ci_ub = num(r$ci.ub))
}
res <- rma(yi, vi, data = dat, method = "REML")

# confidence intervals: rows are tau^2, tau, I^2, H^2; columns estimate, lower, upper
ci <- function(x) lapply(list(tau2 = 1, tau = 2, I2 = 3, H2 = 4), function(i) num(x$random[i, ]))
out$models$ci_qp_reml <- ci(confint(res))
out$models$ci_pl_reml <- ci(confint(res, type = "PL"))
out$models$ci_qp_dl   <- ci(confint(rma(yi, vi, data = dat, method = "DL")))

# I2 by hand from the typical sampling variance
wi <- 1 / dat$vi
vt <- (res$k - 1) * sum(wi) / (sum(wi)^2 - sum(wi^2))
tau2 <- res$tau2
pi_hand <- as.vector(res$beta) + c(-1, 1) * qnorm(0.975) * sqrt(tau2 + res$se^2)
out$models$by_hand <- list(vt = vt, I2 = 100 * tau2 / (tau2 + vt), H2 = (tau2 + vt) / vt, pi_lb = num(pi_hand[1]), pi_ub = num(pi_hand[2]))

# prediction interval
p <- predict(res)
out$models$predict <- list(pred = num(p$pred), se = num(p$se), ci_lb = num(p$ci.lb), ci_ub = num(p$ci.ub), pi_lb = num(p$pi.lb), pi_ub = num(p$pi.ub))

# latitude as a moderator: heterogeneity that is left over
rg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
pl <- predict(rg, newmods = c(20, 35, 50))
out$models$latitude <- list(QE = num(rg$QE), QEp = num(rg$QEp), df = rg$k - rg$p, QM = num(rg$QM), QMp = num(rg$QMp),
  tau2 = num(rg$tau2), tau = sqrt(num(rg$tau2)), I2 = num(rg$I2), H2 = num(rg$H2), R2 = num(rg$R2), se_tau2 = num(rg$se.tau2),
  beta = num(rg$beta), se = num(rg$se), pi_lb = num(pl$pi.lb), pi_ub = num(pl$pi.ub), ci_lb_pred = num(pl$ci.lb), ci_ub_pred = num(pl$ci.ub))
cg <- confint(rg)
out$models$ci_qp_latitude <- ci(cg)
write_json(out, "results_R.json", digits = NA, na = "null", auto_unbox = TRUE, pretty = TRUE)
cat("ok\n")
