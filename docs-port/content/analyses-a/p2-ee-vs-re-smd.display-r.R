library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee <- rma(yi, vi, data = dat, method = "EE")      # equal-effects model
re <- rma(yi, vi, data = dat, method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct <- function(v) 100 * (1 / v) / sum(1 / v)
w_ee <- wpct(dat$vi)
w_re <- wpct(dat$vi + re$tau2)

pr <- predict(re)

cat("ee estimate", ee$beta, "\n")
cat("ee se", ee$se, "\n")
cat("ee QE", ee$QE, "\n")
cat("re estimate", re$beta, "\n")
cat("re se", re$se, "\n")
cat("re tau2", re$tau2, "\n")
cat("re I2", re$I2, "\n")
cat("weights ee_min", min(w_ee), "\n")
cat("weights ee_max", max(w_ee), "\n")
cat("weights re_min", min(w_re), "\n")
cat("weights re_max", max(w_re), "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
