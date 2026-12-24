# Multilevel meta-analysis with a known sampling covariance matrix

## Description

Many studies report several effect sizes, so the effect sizes are not independent. A multilevel model for such data has two
random effects: one for studies (the among-study variance) and one for each effect size (the within-study variance). On top of
that, effect sizes from the same study have sampling errors that are correlated, and the sampling variances are known. The usual
approach, described for the glmmTMB R package by Williams, McGillycuddy, Brooks, Bolker, Mizuno, Yang, Viechtbauer, Warton and
Nakagawa (2026, Research Synthesis Methods, doi 10.1017/rsm.2026.10128), first builds an approximate sampling variance-covariance
matrix from the known sampling variances and an assumed within-study correlation of 0.6, then fits the two random effects
around it. In metafor this is `vcalc` followed by `rma.mv` with `random = list(~ 1 | study, ~ 1 | id)`.

This page runs the same model in R metafor 5.3-4, metafor for Python and metafor for Julia. The data are simulated here
(17 studies, 100 effect sizes, set.seed(20260101); the generating script is `make_data.R` in this folder and the file is
`sim-multilevel.csv`), with true overall mean 0.35, among-study variance 0.08, within-study variance 0.15 and within-study
sampling correlation 0.6. No real data are used. The paper fits the same model to the published data set `dat.assink2016`; those
values are quoted as text below, not shown as a table. The glmmTMB model of the paper is shown only as R reference text, because
there is no equivalent package in Python or Julia here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Read the simulated data (columns `study`, `id`, `yi`, `vi`).
2. Build the sampling covariance matrix with `vcalc`: known variances `vi`, effect sizes `id` nested in clusters `study`, correlation 0.6.
3. Fit the multilevel model by REML with the matrix as the sampling covariance matrix and two random intercepts, `~ 1 | study` and `~ 1 | id`.
4. Read off the overall mean, its standard error, z value and p value, and the two variance components.
5. Refit with `REMLf = FALSE` to see the log-likelihood that glmmTMB reports (see the note below).
6. Compare the numbers across languages.

### R

```r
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
```

### Python

```python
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
```

### Julia

```julia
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
```

These snippets run on their own once the package is installed and the file `sim-multilevel.csv` is in the working directory. The scripts
that produced the saved results (`multilevel-vcalc.R`, `multilevel-vcalc.py`, `multilevel-vcalc.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The summary shows the R 5.3-4 values for the simulated data. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Overall mean (standard error) | 0.2952 (0.0814) |
| z value, p value | 3.628, 0.00029 |
| 95% confidence interval | 0.1357 to 0.4547 |
| Among-study variance | 0.0653 |
| Within-study variance | 0.1047 |
| Log-likelihood, default (REMLf = TRUE) | -49.4395 |
| Log-likelihood, REMLf = FALSE | -51.7421 |

### Default fit (REML, REMLf = TRUE)

| Default fit (REML, REMLf = TRUE) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (overall mean) | 0.29522 | 0.29522 | 0.29522 | 2.1e-13 | ok |
| Standard error | 0.0813786 | 0.0813786 | 0.0813786 | 5.0e-12 | ok |
| z value | 3.62773 | 3.62773 | 3.62773 | 2.2e-10 | ok |
| p value | 0.000285922 | 0.000285922 | 0.000285922 | 2.4e-13 | ok |
| CI lower | 0.135721 | 0.135721 | 0.135721 | 9.5e-12 | ok |
| CI upper | 0.454719 | 0.454719 | 0.454719 | 9.9e-12 | ok |
| Among-study variance (sigma2, first term) | 0.0652523 | 0.0652523 | 0.0652523 | 1.3e-11 | ok |
| Within-study variance (sigma2, second term) | 0.104738 | 0.104738 | 0.104738 | 5.5e-13 | ok |
| Q statistic (99 df) | 807.577 | 807.577 | 807.577 | 2.3e-13 | ok |
| Log-likelihood | -49.4395 | -49.4395 | -49.4395 | 5.7e-14 | ok |
| Deviance (-2 x log-likelihood) | 98.8791 | 98.8791 | 98.8791 | 1.1e-13 | ok |
| AIC | 104.879 | 104.879 | 104.879 | 5.1e-13 | ok |
| BIC | 112.664 | 112.664 | 112.664 | 2.8e-13 | ok |

### Same model with REMLf = FALSE

| Same model with REMLf = FALSE | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (overall mean) | 0.29522 | 0.29522 | 0.29522 | 6.4e-13 | ok |
| Among-study variance (sigma2, first term) | 0.0652523 | 0.0652523 | 0.0652523 | 1.1e-11 | ok |
| Within-study variance (sigma2, second term) | 0.104738 | 0.104738 | 0.104738 | 1.0e-11 | ok |
| Log-likelihood | -51.7421 | -51.7421 | -51.7421 | 1.2e-13 | ok |
| Deviance (-2 x log-likelihood) | 103.484 | 103.484 | 103.484 | 4.4e-13 | ok |
| AIC | 109.484 | 109.484 | 109.484 | 4.4e-13 | ok |
| BIC | 117.27 | 117.27 | 117.27 | 3.8e-13 | ok |

### Sampling covariance matrix VCV (100 x 100)

| Sampling covariance matrix VCV (100 x 100) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the diagonal (the 100 sampling variances) | 4.7233 | 4.7233 | 4.7233 | 1.8e-15 | ok |
| Sum of all elements | 18.3156 | 18.3156 | 18.3156 | 2.1e-14 | ok |
| Element [1, 1] | 0.0295 | 0.0295 | 0.0295 | 3.5e-18 | ok |
| Element [1, 2] (same study, correlation 0.6) | 0.023635 | 0.023635 | 0.023635 | 4.5e-17 | ok |
| Element [1, 3] (same study, correlation 0.6) | 0.0132775 | 0.0132775 | 0.0132775 | 2.3e-17 | ok |

### Where each quantity is found

Table 2 of Williams et al. (2026) lists how to extract the key quantities of this model from a glmmTMB fit (the model with the
`equalto` covariance structure) and from `rma.mv`. The first column below is the paper's glmmTMB code, reproduced as reference text only:
nothing in it is run on this page. In the glmmTMB column, `$cond` is the conditional model component; the four fixed-effect
quantities are the columns Estimate, Std. Error, z value and the p value column of that coefficient table. Replace `study` by the name of your own grouping factor.

| Quantity | glmmTMB (R, reference text) | metafor rma.mv in R | metafor for Python | metafor for Julia |
|---|---|---|---|---|
| Overall mean | `coef(summary(fit.equalto))$cond`, column Estimate | `coef(fit)` | `fit.beta[0]` | `fit.beta[1]` |
| Standard error of the mean | `coef(summary(fit.equalto))$cond`, column Std. Error | `fit$se` | `fit.se[0]` | `fit.se[1]` |
| z value of the mean | `coef(summary(fit.equalto))$cond`, column z value | `fit$zval` | `fit.zval[0]` | `fit.zval[1]` |
| p value of the mean | `coef(summary(fit.equalto))$cond`, the p value column | `fit$pval` | `fit.pval[0]` | `fit.pval[1]` |
| Among-study variance | `VarCorr(fit.equalto)$cond$study[, "(Intercept)"]` | `fit$sigma2[1]` | `fit.sigma2[0]` | `fit.sigma2[1]` |
| Within-study variance | `sigma(fit.equalto)^2` | `fit$sigma2[2]` | `fit.sigma2[1]` | `fit.sigma2[2]` |

Python indexes from 0 and Julia from 1, so the first variance component is `sigma2[0]` in Python and `sigma2[1]` in Julia. With
moderators in the model, the coefficient quantities become vectors ordered as in the model, intercept first. The order of the variance
components follows the order of the terms in `random`.

### A note on the log-likelihood (REMLf)

For a REML fit, `rma.mv` includes the term that depends on the fixed-effects design matrix in the restricted log-likelihood (`REMLf = TRUE`,
the default). The paper reports that glmmTMB and metafor give the same estimates but different log-likelihoods, information criteria and
deviance, and that the same likelihood is obtained in metafor with `control = list(REMLf = FALSE)`. The second table above shows this on the
simulated data: the log-likelihood is -49.4395 by default and -51.7421 with `REMLf = FALSE`, a difference of 2.3026, while the estimate and the
two variance components are the same. The control option works in all three languages (`control = {"REMLf": False}` in Python, `control = Dict(:REMLf => false)` in Julia).
Compare information criteria only between fits that use the same `REMLf` setting.

### The paper's real-data values, as text

For `dat.assink2016` (17 studies, 100 effect sizes) the paper uses `vcalc(vi, cluster = study, obs = id, data = dat, rho = 0.6)` and
`rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), method = "REML")`. Its reported results were checked by running that code in R metafor 5.3-4 on the published data
(not stored here): overall mean 0.3678 with standard error 0.0965, z value 3.8097, p value 0.0001, confidence interval 0.1786 to 0.5570, among-study variance 0.0807,
within-study variance 0.1545, Q(99) = 745.4385, REML log-likelihood -72.7667 (AIC 151.5334); with `REMLf = FALSE` the log-likelihood is -75.0693.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 25 quantities. The largest absolute difference from R
in any of them is 2.2e-10; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The variance components come from a numerical optimiser, so they agree less tightly than closed-form quantities: the largest difference in a variance
component is 1.3e-11 (Python and Julia against R), and the largest difference in the log-likelihood is 5.7e-14. The covariance matrix from `vcalc` is a closed-form
calculation and agrees to rounding error.

## How to read it

- **The model.** Each observed effect size is the overall mean, plus a study effect, plus an effect-size effect, plus sampling error with the known covariance
  matrix. The sampling error is not estimated; it is supplied through the matrix, and only the two variances are estimated.
- **Overall mean.** The estimated mean is 0.2952 with standard error 0.0814 (95% interval 0.1357 to 0.4547); the true value used to simulate the data is 0.35. One simulated
  data set says nothing about bias, so treat the closeness to 0.35 as an illustration only.
- **Where the variation sits.** The among-study variance is 0.0653 and the within-study variance is 0.1047, about 38 percent of the heterogeneity between studies
  and 62 percent within them. These can be far from the true values (0.08 and 0.15) with only 17 studies.
- **Sampling correlation of 0.6 is an assumption.** `vcalc` builds a constant-correlation approximation. When the real correlation is unknown, refit with other values of `rho`
  (for example 0.3 and 0.9) and report how much the estimate and standard error move. Cluster-robust inference with `robust` is another way to guard against a wrong matrix.
- **glmmTMB agreement on these data.** As a one-off check outside the shipped tests, the glmmTMB model of the paper (version 1.1.14, `equalto`, REML) was fitted to the same simulated file. Its estimate (0.2952) and variance
  components (0.0653 and 0.1047) agree with the table above, and its log-likelihood (-51.74212) equals the `REMLf = FALSE` value. Its standard error for the mean is 0.08140 against 0.08138 from `rma.mv`,
  a difference of about 2e-5 that is not explained by the estimate or the variance components, which agree; its cause was not investigated.
- **Log-likelihoods.** Use the default for model comparison within metafor, and `REMLf = FALSE` when comparing a likelihood, AIC or BIC with glmmTMB.
- **Credit.** The model, the vcalc setting and the quantities in the mapping table follow Williams et al. (2026), Research Synthesis Methods, doi 10.1017/rsm.2026.10128. The code and the simulated data on this page were written for this project.
