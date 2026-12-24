# Multilevel meta-analysis with a known sampling covariance matrix (17 studies, 100 simulated effect sizes)
using Metafor

dat = read_metadat("sim-multilevel"; file = "sim-multilevel.csv")   # columns: study, id, yi, vi (simulated, seed 20260101)

# Sampling covariance matrix: known variances vi, correlation 0.6 between effects from the same study
VCV = vcalc(dat.vi; cluster = dat.study, obs = dat.id, rho = 0.6)

# Random intercepts for studies and for each effect size (the within-study variance)
fit = rma_mv(dat.yi, VCV; random = ["~ 1 | study", "~ 1 | id"], data = dat, method = "REML")
println(fit.beta, " ", fit.se, " ", fit.zval, " ", fit.pval)

# The key quantities (Table 2 of Williams et al. 2026)
println(fit.sigma2[1])   # among-study variance
println(fit.sigma2[2])   # within-study variance

# Same log-likelihood as the glmmTMB fit (the REMLf note below)
fit_f = rma_mv(dat.yi, VCV; random = ["~ 1 | study", "~ 1 | id"], data = dat, method = "REML",
               control = Dict(:REMLf => false))
println(logLik(fit_f))
