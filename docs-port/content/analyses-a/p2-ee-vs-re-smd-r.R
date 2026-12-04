# Page 2: equal-effects versus random-effects on standardised mean differences (R)
source("common.R")

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee <- rma(yi, vi, data = dat, method = "EE")      # equal-effects model
re <- rma(yi, vi, data = dat, method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct <- function(v) 100 * (1 / v) / sum(1 / v)
w_ee <- wpct(dat$vi)
w_re <- wpct(dat$vi + re$tau2)

pr <- predict(re)
out <- list(language = "R", version = as.character(packageVersion("metafor")),
            ee = grab(ee), re = grab(re),
            weights = lapply(list(ee_min = min(w_ee), ee_max = max(w_ee),
                                  re_min = min(w_re), re_max = max(w_re)), num),
            pred = lapply(list(pred = pr$pred, ci_lb = pr$ci.lb, ci_ub = pr$ci.ub,
                               pi_lb = pr$pi.lb, pi_ub = pr$pi.ub), num))
save_json(out, "results-p2-ee-vs-re-smd-r.json")
