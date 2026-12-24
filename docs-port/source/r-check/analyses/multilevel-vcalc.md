# Numbers checked against R: Multilevel meta-analysis with a known sampling covariance matrix

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Multilevel meta-analysis with a known sampling covariance matrix</p>
```

This page is for readers who want to see how closely the numbers of [Multilevel meta-analysis with a known sampling covariance matrix](../../analyses/multilevel-vcalc.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Multilevel meta-analysis with a known sampling covariance matrix](../../analyses/multilevel-vcalc.md)

```{raw} html
<p class="count-line" data-n="25" data-big="1.3e-10" data-bad="0"><strong>Values listed on this page: 25</strong> (Python beside R, in the tables below). Largest difference 1.3e-10; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Multilevel meta-analysis with a known sampling covariance matrix (17 studies, 100 simulated effect sizes)
library(metafor)

dat <- read.csv("sim-multilevel.csv")   # columns: study, id, yi, vi (simulated, seed 20260101)

# Sampling covariance matrix: known variances vi, correlation 0.6 between effects from the same study
VCV <- vcalc(vi, cluster = study, obs = id, data = dat, rho = 0.6)

# Random intercepts for studies and for each effect size (the within-study variance)
fit <- rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), data = dat, method = "REML")
fit

# The key quantities (listed in the table further down)
coef(fit); fit$se; fit$zval; fit$pval
fit$sigma2[1]   # among-study variance
fit$sigma2[2]   # within-study variance

# Same log-likelihood as the glmmTMB fit (the REMLf note below)
fit_f <- rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), data = dat, method = "REML",
                control = list(REMLf = FALSE))
logLik(fit_f)
```

## Python beside R

### Default fit (REML, REMLf = TRUE)

| Default fit (REML, REMLf = TRUE) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (overall mean) | 0.29522 | 0.29522 | 1.6e-13 | ok |
| Standard error | 0.0813786 | 0.0813786 | 2.9e-12 | ok |
| z value | 3.62773 | 3.62773 | 1.3e-10 | ok |
| p value | 0.000285922 | 0.000285922 | 1.4e-13 | ok |
| CI lower | 0.135721 | 0.135721 | 5.6e-12 | ok |
| CI upper | 0.454719 | 0.454719 | 5.9e-12 | ok |
| Among-study variance (sigma2, first term) | 0.0652523 | 0.0652523 | 7.9e-12 | ok |
| Within-study variance (sigma2, second term) | 0.104738 | 0.104738 | 8.2e-14 | ok |
| Q statistic (99 df) | 807.577 | 807.577 | 2.3e-13 | ok |
| Log-likelihood | -49.4395 | -49.4395 | 5.7e-14 | ok |
| Deviance (-2 x log-likelihood) | 98.8791 | 98.8791 | 1.1e-13 | ok |
| AIC | 104.879 | 104.879 | 5.1e-13 | ok |
| BIC | 112.664 | 112.664 | 2.8e-13 | ok |

### Same model with REMLf = FALSE

| Same model with REMLf = FALSE | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (overall mean) | 0.29522 | 0.29522 | 6.4e-13 | ok |
| Among-study variance (sigma2, first term) | 0.0652523 | 0.0652523 | 1.1e-11 | ok |
| Within-study variance (sigma2, second term) | 0.104738 | 0.104738 | 1.0e-11 | ok |
| Log-likelihood | -51.7421 | -51.7421 | 9.2e-14 | ok |
| Deviance (-2 x log-likelihood) | 103.484 | 103.484 | 3.8e-13 | ok |
| AIC | 109.484 | 109.484 | 3.8e-13 | ok |
| BIC | 117.27 | 117.27 | 3.8e-13 | ok |

### Sampling covariance matrix VCV (100 x 100)

| Sampling covariance matrix VCV (100 x 100) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the diagonal (the 100 sampling variances) | 4.7233 | 4.7233 | 0 | ok |
| Sum of all elements | 18.3156 | 18.3156 | 2.1e-14 | ok |
| Element [1, 1] | 0.0295 | 0.0295 | 3.5e-18 | ok |
| Element [1, 2] (same study, correlation 0.6) | 0.023635 | 0.023635 | 4.5e-17 | ok |
| Element [1, 3] (same study, correlation 0.6) | 0.0132775 | 0.0132775 | 2.3e-17 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R
in any of them is 2.2e-10; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`.

The variance components come from a numerical optimiser, so they agree less tightly than closed-form quantities: the largest difference in a variance
component is 1.1e-11 (Python against R), and the largest difference in the log-likelihood is 5.7e-14. The covariance matrix from `vcalc` is a closed-form
calculation and agrees to rounding error.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
