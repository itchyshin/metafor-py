# Outliers and influential studies (R)
source("common.R")

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

res <- rma(yi, vi, data = dat, method = "REML")

resid <- residuals(res)       # raw residuals
rst   <- rstandard(res)       # standardised residuals
rsd   <- rstudent(res)        # externally standardised (studentised) residuals
hat   <- hatvalues(res)
wts   <- weights(res)

loo <- leave1out(res)         # refit with each study left out in turn
inf <- influence(res)         # all case-deletion diagnostics at once
cd  <- cooks.distance(res)
dfb <- dfbetas(res)

res_wo <- rma(yi, vi, data = dat[-3, ], method = "REML")   # without study 3

png("influence-plot-r.png", width = 1400, height = 1000, res = 150)
plot(inf)
dev.off()

out <- list(language = "R", version = as.character(packageVersion("metafor")),
            full = grab(res), without3 = grab(res_wo),
            resid = lapply(list(raw = resid), num),
            rstandard = lapply(list(resid = rst$resid, se = rst$se, z = rst$z), num),
            rstudent = lapply(list(resid = rsd$resid, se = rsd$se, z = rsd$z), num),
            hat = lapply(list(hat = hat, weight = wts), num),
            loo = lapply(list(estimate = loo$estimate, se = loo$se, ci_lb = loo$ci.lb,
                              ci_ub = loo$ci.ub, tau2 = loo$tau2, I2 = loo$I2, Q = loo$Q), num),
            infl = lapply(list(rstudent = inf$inf$rstudent, dffits = inf$inf$dffits,
                               cook_d = inf$inf$cook.d, cov_r = inf$inf$cov.r,
                               tau2_del = inf$inf$tau2.del, QE_del = inf$inf$QE.del,
                               hat = inf$inf$hat, weight = inf$inf$weight,
                               is_infl = as.numeric(inf$is.infl)), num),
            cooks = lapply(list(cook_d = cd), num),
            dfbetas = lapply(list(intrcpt = dfb$intrcpt), num))
save_json(out, "results-influence-r.json")
