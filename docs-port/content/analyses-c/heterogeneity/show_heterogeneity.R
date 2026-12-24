# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
library(metafor)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee <- rma(yi, vi, data = dat, method = "EE")
ee

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res <- rma(yi, vi, data = dat, method = "REML")
res

# other estimators of tau^2, for comparison
dl <- rma(yi, vi, data = dat, method = "DL")
ml <- rma(yi, vi, data = dat, method = "ML")
pm <- rma(yi, vi, data = dat, method = "PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp <- confint(res)
ci_pl <- confint(res, type = "PL")
ci_qp
ci_pl

# I^2 by hand: tau^2 against the typical sampling variance
wi <- 1 / dat$vi
vt <- (res$k - 1) * sum(wi) / (sum(wi)^2 - sum(wi^2))
100 * res$tau2 / (res$tau2 + vt)

# 95% prediction interval for the true effect in a new trial
pred <- predict(res)
pred

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
rg
confint(rg)
pred_lat <- predict(rg, newmods = c(20, 35, 50))
pred_lat
