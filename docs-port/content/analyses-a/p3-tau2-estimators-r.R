# Page 3: heterogeneity estimators compared on the BCG trials (R)
source("common.R")

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

out <- list(language = "R", version = as.character(packageVersion("metafor")))
for (est in c("DL", "REML", "ML", "PM", "SJ", "HE", "EB")) {
  res <- rma(yi, vi, data = dat, method = est)
  ci  <- confint(res)$random            # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
  out[[est]] <- c(grab(res), list(ci_tau2 = num(ci[1, ]), ci_tau = num(ci[2, ]),
                                  ci_I2 = num(ci[3, ]), ci_H2 = num(ci[4, ])))
}
save_json(out, "results-p3-tau2-estimators-r.json")
