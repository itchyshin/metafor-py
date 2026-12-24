library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

for (tst in c("z", "knha", "adhoc")) {
  res <- rma(yi, vi, data = dat, method = "REML", test = tst)                  # random effects
  rg  <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML", test = tst)  # latitude
  p1  <- predict(res)
  p2  <- predict(rg, newmods = c(20, 35, 50))
  cat("re", tst, "ci.lb", res$ci.lb, "\n")
  cat("re", tst, "ci.ub", res$ci.ub, "\n")
  cat("re", tst, "pi.lb", p1$pi.lb, "\n")
  cat("re", tst, "pi.ub", p1$pi.ub, "\n")
  cat("lat", tst, "ci.lb", rg$ci.lb, "\n")
  cat("lat", tst, "ci.ub", rg$ci.ub, "\n")
  cat("lat", tst, "pred.pi.lb", p2$pi.lb, "\n")
  cat("lat", tst, "pred.pi.ub", p2$pi.ub, "\n")
}
