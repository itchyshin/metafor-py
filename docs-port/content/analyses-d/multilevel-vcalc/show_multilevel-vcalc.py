# Multilevel meta-analysis with a known sampling covariance matrix (17 studies, 100 simulated effect sizes)
import pandas as pd
import metafor as mf

dat = pd.read_csv("sim-multilevel.csv")   # columns: study, id, yi, vi (simulated, seed 20260101)

# Sampling covariance matrix: known variances vi, correlation 0.6 between effects from the same study
VCV = mf.vcalc(dat["vi"], dat["study"], obs=dat["id"], rho=0.6)

# Random intercepts for studies and for each effect size (the within-study variance)
fit = mf.rma_mv(dat["yi"], VCV, random=["~ 1 | study", "~ 1 | id"], data=dat, method="REML")
print(fit.beta, fit.se, fit.zval, fit.pval)

# The key quantities (Table 2 of Williams et al. 2026)
print(fit.sigma2[0])   # among-study variance
print(fit.sigma2[1])   # within-study variance

# Same log-likelihood as the glmmTMB fit (the REMLf note below)
fit_f = mf.rma_mv(dat["yi"], VCV, random=["~ 1 | study", "~ 1 | id"], data=dat, method="REML",
                  control={"REMLf": False})
print(mf.logLik(fit_f))
