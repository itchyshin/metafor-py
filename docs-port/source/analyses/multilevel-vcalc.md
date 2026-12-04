# Multilevel meta-analysis with a known sampling covariance matrix

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Multilevel meta-analysis with a known sampling covariance matrix</p>
```

R functions used here: [`vcalc`](https://wviechtb.github.io/metafor/reference/vcalc.html), [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 25 values, largest difference 1.3e-10. [Details](../r-check/analyses/multilevel-vcalc.md)

## Description

Many studies report several effect sizes, so the effect sizes are not independent. A multilevel model for such data has two
random effects: one for studies (the among-study variance) and one for each effect size (the within-study variance). On top of
that, effect sizes from the same study have sampling errors that are correlated, and the sampling variances are known. The usual
approach first builds an approximate sampling variance-covariance
matrix from the known sampling variances and an assumed within-study correlation of 0.6, then fits the two random effects
around it. In <code>metafor</code> this is `vcalc` followed by `rma.mv` with `random = list(~ 1 | study, ~ 1 | id)`.

The data are simulated here (17 studies, 100 effect sizes, set.seed(20260101); the generating script is `make_data.R` in this folder and the file is `sim-multilevel.csv`), with true overall mean 0.35, among-study variance 0.08, within-study variance 0.15 and within-study sampling correlation 0.6. No real data are used. The same model can be fitted to the published data set `dat.assink2016`; those values are quoted as text below, not shown as a table.

## Code

1. Read the simulated data (columns `study`, `id`, `yi`, `vi`).
2. Build the sampling covariance matrix with `vcalc`: known variances `vi`, effect sizes `id` nested in clusters `study`, correlation 0.6.
3. Fit the multilevel model by REML with the matrix as the sampling covariance matrix and two random intercepts, `~ 1 | study` and `~ 1 | id`.
4. Read off the overall mean, its standard error, z value and p value, and the two variance components.
5. Refit with `REMLf = FALSE` to see the log-likelihood that glmmTMB reports (see the note below).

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

# The key quantities (listed in the table further down)
print(fit.sigma2[0])   # among-study variance
print(fit.sigma2[1])   # within-study variance

# Same log-likelihood as the glmmTMB fit (the REMLf note below)
fit_f = mf.rma_mv(dat["yi"], VCV, random=["~ 1 | study", "~ 1 | id"], data=dat, method="REML",
                  control={"REMLf": False})
print(mf.logLik(fit_f))
```

These snippets run on their own from a clone of the repository (see Getting started) and the file `sim-multilevel.csv` is in the working directory.

## Output

What the code above prints:

```text
[0.29521977] [0.08137861] [3.62773186] [0.00028592]
0.06525234018696528
0.10473798886784225
-51.74211847634481
```

## Results

### Default fit (REML, REMLf = TRUE)

| Default fit (REML, REMLf = TRUE) | Python |
|---|---|
| Estimate (overall mean) | 0.29522 |
| Standard error | 0.0813786 |
| z value | 3.62773 |
| p value | 0.000285922 |
| CI lower | 0.135721 |
| CI upper | 0.454719 |
| Among-study variance (sigma2, first term) | 0.0652523 |
| Within-study variance (sigma2, second term) | 0.104738 |
| Q statistic (99 df) | 807.577 |
| Log-likelihood | -49.4395 |
| Deviance (-2 x log-likelihood) | 98.8791 |
| AIC | 104.879 |
| BIC | 112.664 |

### Same model with REMLf = FALSE

| Same model with REMLf = FALSE | Python |
|---|---|
| Estimate (overall mean) | 0.29522 |
| Among-study variance (sigma2, first term) | 0.0652523 |
| Within-study variance (sigma2, second term) | 0.104738 |
| Log-likelihood | -51.7421 |
| Deviance (-2 x log-likelihood) | 103.484 |
| AIC | 109.484 |
| BIC | 117.27 |

### Sampling covariance matrix VCV (100 x 100)

| Sampling covariance matrix VCV (100 x 100) | Python |
|---|---|
| Sum of the diagonal (the 100 sampling variances) | 4.7233 |
| Sum of all elements | 18.3156 |
| Element [1, 1] | 0.0295 |
| Element [1, 2] (same study, correlation 0.6) | 0.023635 |
| Element [1, 3] (same study, correlation 0.6) | 0.0132775 |

### Where each quantity is found

The table below lists how to extract the key quantities of this model from a glmmTMB fit (the model with the
`equalto` covariance structure) and from `rma.mv`. The glmmTMB column below is reference text only:
nothing in it is run on this page. In the glmmTMB column, `$cond` is the conditional model component; the four fixed-effect
quantities are the columns Estimate, Std. Error, z value and the p value column of that coefficient table. Replace `study` by the name of your own grouping factor.

| Quantity | <code>metafor</code> for Python | <code>metafor</code> rma.mv in R | glmmTMB (R, reference text) |
|---|---|---|---|
| Overall mean | `fit.beta[0]` | `coef(fit)` | `coef(summary(fit.equalto))$cond`, column Estimate |
| Standard error of the mean | `fit.se[0]` | `fit$se` | `coef(summary(fit.equalto))$cond`, column Std. Error |
| z value of the mean | `fit.zval[0]` | `fit$zval` | `coef(summary(fit.equalto))$cond`, column z value |
| p value of the mean | `fit.pval[0]` | `fit$pval` | `coef(summary(fit.equalto))$cond`, the p value column |
| Among-study variance | `fit.sigma2[0]` | `fit$sigma2[1]` | `VarCorr(fit.equalto)$cond$study[, "(Intercept)"]` |
| Within-study variance | `fit.sigma2[1]` | `fit$sigma2[2]` | `sigma(fit.equalto)^2` |

Python indexes from 0, so the first variance component is `sigma2[0]`. With
moderators in the model, the coefficient quantities become vectors ordered as in the model, intercept first. The order of the variance
components follows the order of the terms in `random`.

### A note on the log-likelihood (REMLf)

For a REML fit, `rma.mv` includes the term that depends on the fixed-effects design matrix in the restricted log-likelihood (`REMLf = TRUE`,
the default). glmmTMB and <code>metafor</code> give the same estimates but different log-likelihoods, information criteria and
deviance, and the same likelihood is obtained in <code>metafor</code> with `control = list(REMLf = FALSE)`. The second table above shows this on the
simulated data: the log-likelihood is -49.4395 by default and -51.7421 with `REMLf = FALSE`, a difference of 2.3026, while the estimate and the
two variance components are the same. The control option works in Python too (`control = {"REMLf": False}`).
Compare information criteria only between fits that use the same `REMLf` setting.

### Real-data values, as text

For `dat.assink2016` (17 studies, 100 effect sizes) the call is `vcalc(vi, cluster = study, obs = id, data = dat, rho = 0.6)` and `rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), method = "REML")`.

## How to read this

Each observed effect size is the overall mean, plus a study effect, plus an effect-size effect, plus sampling error with the known covariance matrix. The sampling error is not estimated; it is supplied through the matrix, and only the two variances are estimated. The estimated mean is 0.2952 with standard error 0.0814 (95% interval 0.1357 to 0.4547); the true value used to simulate the data is 0.35. One simulated data set says nothing about bias, so treat the closeness to 0.35 as an illustration only. The among-study variance is 0.0653 and the within-study variance is 0.1047, about 38 percent of the heterogeneity between studies and 62 percent within them. These can be far from the true values (0.08 and 0.15) with only 17 studies.

Wolfgang Viechtbauer's reference pages for the functions used here: [`vcalc`](https://wviechtb.github.io/metafor/reference/vcalc.html), [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
