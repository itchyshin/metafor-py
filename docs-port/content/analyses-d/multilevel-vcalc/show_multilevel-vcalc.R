# Multilevel meta-analysis with a known sampling covariance matrix (17 studies, 100 simulated effect sizes)
library(metafor)

dat <- read.csv("sim-multilevel.csv")   # columns: study, id, yi, vi (simulated, seed 20260101)

# Sampling covariance matrix: known variances vi, correlation 0.6 between effects from the same study
VCV <- vcalc(vi, cluster = study, obs = id, data = dat, rho = 0.6)

# Random intercepts for studies and for each effect size (the within-study variance)
fit <- rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), data = dat, method = "REML")
fit

# The key quantities (Table 2 of Williams et al. 2026)
coef(fit); fit$se; fit$zval; fit$pval
fit$sigma2[1]   # among-study variance
fit$sigma2[2]   # within-study variance

# Same log-likelihood as the glmmTMB fit (the REMLf note below)
fit_f <- rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), data = dat, method = "REML",
                control = list(REMLf = FALSE))
logLik(fit_f)
