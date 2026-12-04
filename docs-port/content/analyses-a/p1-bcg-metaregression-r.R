# Page 1: random-effects model and meta-regression on the BCG trials (R)
source("common.R")

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

res0 <- rma(yi, vi, data = dat, method = "REML")                  # no moderators
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")  # latitude
res2 <- rma(yi, vi, mods = ~ ablat + year, data = dat, method = "REML")

newlat <- c(20, 35, 50)
pr <- predict(res1, newmods = newlat)
pred <- list(newmods = newlat, pred = pr$pred, se = pr$se, ci_lb = pr$ci.lb,
             ci_ub = pr$ci.ub, pi_lb = pr$pi.lb, pi_ub = pr$pi.ub)

out <- list(language = "R", version = as.character(packageVersion("metafor")),
            re = grab(res0), lat = grab(res1), latyear = grab(res2),
            pred_lat = lapply(pred, as.numeric))
save_json(out, "results-p1-bcg-metaregression-r.json")
