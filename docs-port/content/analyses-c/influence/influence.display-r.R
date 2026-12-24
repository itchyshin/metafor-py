library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)
res <- rma(yi, vi, data = dat, method = "REML")

raw <- residuals(res)         # raw residuals
rst <- rstandard(res)         # standardised residuals
rsd <- rstudent(res)          # externally standardised residuals
hat <- hatvalues(res)
wts <- weights(res)           # percentage weights
loo <- leave1out(res)         # refit with each study left out in turn
inf <- influence(res)         # all case-deletion diagnostics at once
cd  <- cooks.distance(res)
dfb <- dfbetas(res)

png("influence-plot.png", width = 1400, height = 1000, res = 150)
plot(inf)                     # the influence plot
dev.off()

res_wo <- rma(yi, vi, data = dat[-3, ], method = "REML")   # without study 3

cat("full estimate", res$beta, "\n")
cat("full tau2", res$tau2, "\n")
cat("resid raw", raw, "\n")
cat("rstandard z", rst$z, "\n")
cat("rstudent z", rsd$z, "\n")
cat("hat", hat, "\n")
cat("weights", wts, "\n")
cat("loo estimate", loo$estimate, "\n")
cat("loo tau2", loo$tau2, "\n")
cat("cooks", cd, "\n")
cat("dfbetas", dfb$intrcpt, "\n")
cat("infl dffits", inf$inf$dffits, "\n")
cat("infl flagged", as.numeric(inf$is.infl), "\n")
cat("without3 estimate", res_wo$beta, "\n")
cat("without3 se", res_wo$se, "\n")
cat("without3 tau2", res_wo$tau2, "\n")
cat("without3 I2", res_wo$I2, "\n")
