library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

res0 <- rma(yi, vi, data = dat, method = "REML")                  # no moderators
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")  # latitude
res2 <- rma(yi, vi, mods = ~ ablat + year, data = dat, method = "REML")

pr <- predict(res1, newmods = c(20, 35, 50))

cat("re estimate", res0$beta, "\n")
cat("re tau2", res0$tau2, "\n")
cat("re I2", res0$I2, "\n")
cat("lat estimate", res1$beta, "\n")
cat("lat se", res1$se, "\n")
cat("lat QM", res1$QM, "\n")
cat("latyear estimate", res2$beta, "\n")
cat("pred estimate", pr$pred, "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
