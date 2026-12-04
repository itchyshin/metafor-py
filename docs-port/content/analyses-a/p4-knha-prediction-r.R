# Page 4: Knapp-Hartung adjustment and prediction intervals on the BCG trials (R)
source("common.R")

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
prd <- function(res, newmods = NULL) {
  p <- if (is.null(newmods)) predict(res) else predict(res, newmods = newmods)
  lapply(list(pred = p$pred, se = p$se, ci_lb = p$ci.lb, ci_ub = p$ci.ub,
              pi_lb = p$pi.lb, pi_ub = p$pi.ub), num)
}

out <- list(language = "R", version = as.character(packageVersion("metafor")))
newlat <- c(20, 35, 50)
for (tst in c("z", "knha", "adhoc")) {
  res <- rma(yi, vi, data = dat, method = "REML", test = tst)
  out[[paste0("re_", tst)]] <- c(grab(res), list(pred = prd(res)))
  rg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML", test = tst)
  out[[paste0("lat_", tst)]] <- c(grab(rg), list(pred = prd(rg, newlat)))
}
save_json(out, "results-p4-knha-prediction-r.json")
