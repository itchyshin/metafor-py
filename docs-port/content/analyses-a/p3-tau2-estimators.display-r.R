library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

for (est in c("DL", "REML", "ML", "PM", "SJ", "HE", "EB")) {
  res <- rma(yi, vi, data = dat, method = est)
  ci  <- confint(res)$random    # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
  cat(est, "estimate", res$beta, "\n")
  cat(est, "tau2", res$tau2, "\n")
  cat(est, "I2", res$I2, "\n")
  cat(est, "tau2 CI", ci[1, ], "\n")
}
