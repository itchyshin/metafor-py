# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
library(metafor)

dat <- dat.berkey1998

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
V <- bldiag(lapply(split(dat[, c("v1i", "v2i")], dat$trial), as.matrix))

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml   <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")
un_reml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat)

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "CS", data = dat, method = "ML")
anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat$yearc_AL <- (dat$year - 1983) * (dat$outcome == "AL")
dat$yearc_PD <- (dat$year - 1983) * (dat$outcome == "PD")
un_ml_year <- rma.mv(yi, V, mods = ~ 0 + outcome + yearc_AL + yearc_PD, random = ~ outcome | trial,
                     struct = "UN", data = dat, method = "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 <- vcalc(vi, cluster = trial, obs = outcome, rho = 0.5, data = dat)
un_ml_vcalc <- rma.mv(yi, V2, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")

coef(un_ml)
