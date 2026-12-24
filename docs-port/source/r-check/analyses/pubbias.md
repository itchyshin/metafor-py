# Numbers checked against R: Is the pooled effect inflated by publication bias?

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Is the pooled effect inflated by publication bias?</p>
```

This page is for readers who want to see how closely the numbers of [Is the pooled effect inflated by publication bias?](../../analyses/pubbias.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Is the pooled effect inflated by publication bias?](../../analyses/pubbias.md)

```{raw} html
<p class="count-line" data-n="71" data-big="1.3e-06" data-bad="1"><strong>Values listed on this page: 71</strong> (Python beside R, in the tables below). Largest difference 1.3e-06; 1 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
library(metafor)
options(digits = 10)

dat <- dat.hackshaw1998
res <- rma(yi, vi, data = dat)                       # random-effects model, REML
cat("random-effects fit", res$beta, res$se, res$tau2, "\n")

# regression tests for funnel plot asymmetry
rt <- regtest(res, predictor = "sei")
cat("regtest sei", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, predictor = "vi")
cat("regtest vi", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, model = "lm")                     # classical weighted regression, t test
cat("regtest lm", rt$zval, rt$pval, rt$ddf, rt$est, rt$ci.lb, rt$ci.ub, "\n")

# rank correlation test
rk <- ranktest(res)
cat("ranktest", rk$tau, rk$pval, "\n")

# trim and fill
tf <- trimfill(res)                                  # estimator "L0" is the default
cat("trimfill L0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")
tf <- trimfill(res, estimator = "R0")
cat("trimfill R0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")

# fail-safe N
for (ty in c("Rosenthal", "Orwin", "Rosenberg", "General")) {
  fs <- fsn(yi, vi, data = dat, type = ty)
  cat("fsn", ty, fs$fsnum, "\n")
}

# test of excess significance
te <- tes(res)
cat("tes", te$O, te$E, te$OEratio, te$X2, te$pval, te$theta.lim, "\n")

# selection models
sm <- selmodel(res, type = "stepfun", steps = 0.025)
cat("selmodel stepfun", sm$beta, sm$tau2, sm$delta[2], sm$se.delta[2], sm$LRT, sm$LRTp, "\n")
for (ty in c("negexp", "halfnorm", "logistic")) {
  sm <- selmodel(res, type = ty)
  cat("selmodel", ty, sm$beta, sm$tau2, sm$delta, sm$se.delta, sm$LRT, sm$LRTp, "\n")
}

res <- rma(yi, vi, data = dat.hackshaw1998)
tf <- trimfill(res)
funnel(res, level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(tf,  level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(res, yaxis = "seinv", level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
plot(selmodel(res, type = "negexp"))
```

## Python beside R

### The random-effects model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | 0.21889 | 0.21889 | 1.7e-16 | ok |
| standard error | 0.0493958 | 0.0493958 | 3.5e-17 | ok |
| tau^2 | 0.0223952 | 0.0223952 | 1.7e-17 | ok |
| I^2 (%) | 29.57 | 29.57 | 1.8e-14 | ok |

### Tests for funnel plot asymmetry

| Test | Python | R | Python minus R | Check |
|---|---|---|---|---|
| regression on standard error: test statistic | 2.10551 | 2.10551 | 4.9e-15 | ok |
| regression on standard error: p-value | 0.0352472 | 0.0352472 | 2.0e-16 | ok |
| regression on standard error: limit estimate (effect at standard error zero) | 0.0216097 | 0.0216097 | 1.7e-16 | ok |
| regression on standard error: limit estimate, CI lower | -0.177442 | -0.177442 | 3.6e-16 | ok |
| regression on standard error: limit estimate, CI upper | 0.220661 | 0.220661 | 1.1e-16 | ok |
| regression on sampling variance: test statistic | 1.83961 | 1.83961 | 1.1e-15 | ok |
| regression on sampling variance: p-value | 0.0658259 | 0.0658259 | 4.0e-16 | ok |
| regression on sampling variance: limit estimate (effect at standard error zero) | 0.140547 | 0.140547 | 1.4e-16 | ok |
| regression on sampling variance: limit estimate, CI lower | 0.0194981 | 0.0194981 | 1.0e-16 | ok |
| regression on sampling variance: limit estimate, CI upper | 0.261596 | 0.261596 | 3.3e-16 | ok |
| weighted regression (t test): test statistic | 2.38241 | 2.38241 | 4.4e-15 | ok |
| weighted regression (t test): p-value | 0.0227642 | 0.0227642 | 1.0e-17 | ok |
| weighted regression (t test): limit estimate (effect at standard error zero) | 0.00503732 | 0.00503732 | 9.7e-17 | ok |
| weighted regression (t test): limit estimate, CI lower | -0.169354 | -0.169354 | 5.6e-17 | ok |
| weighted regression (t test): limit estimate, CI upper | 0.179428 | 0.179428 | 1.1e-16 | ok |
| rank correlation: Kendall's tau | 0.144144 | 0.144144 | 1.4e-16 | ok |
| rank correlation: p-value | 0.215688 | 0.215688 | 2.3e-15 | ok |

### Trim and fill

| Estimator and quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| L0: missing studies (k0) | 7 | 7 | 0 | ok |
| L0: standard error of k0 | 4.03994 | 4.03994 | 4.4e-15 | ok |
| L0: adjusted log odds ratio | 0.174471 | 0.174471 | 1.4e-16 | ok |
| L0: CI lower | 0.0795467 | 0.0795467 | 2.8e-17 | ok |
| L0: CI upper | 0.269396 | 0.269396 | 0 | ok |
| L0: tau^2 after filling | 0.0244557 | 0.0244557 | 2.8e-17 | ok |
| R0: missing studies (k0) | 7 | 7 | 0 | ok |
| R0: standard error of k0 | 4 | 4 | 0 | ok |
| R0: adjusted log odds ratio | 0.174471 | 0.174471 | 1.4e-16 | ok |
| R0: CI lower | 0.0795467 | 0.0795467 | 2.8e-17 | ok |
| R0: CI upper | 0.269396 | 0.269396 | 0 | ok |
| R0: tau^2 after filling | 0.0244557 | 0.0244557 | 2.8e-17 | ok |

### Fail-safe N and test of excess significance

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| fail-safe N, Rosenthal | 393 | 393 | 0 | ok |
| fail-safe N, Orwin | 37 | 37 | 0 | ok |
| fail-safe N, Rosenberg | 202 | 202 | 0 | ok |
| fail-safe N, General | 112 | 112 | 0 | ok |
| excess significance: observed significant | 7 | 7 | 0 | ok |
| excess significance: expected significant | 7.02442 | 7.02442 | 9.8e-15 | ok |
| excess significance: observed / expected | 0.996524 | 0.996524 | 1.2e-15 | ok |
| excess significance: chi-square | 0.000104776 | 0.000104776 | 4.9e-17 | ok |
| excess significance: p-value | 0.504084 | 0.504084 | 7.8e-16 | ok |
| excess significance: limit estimate (effect size at which this test's p-value is 0.10) | 0.102834 | 0.102834 | 8.3e-17 | ok |

### Selection models

| Model and quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| stepfun: adjusted log odds ratio | 0.194402 | 0.194402 | 5.3e-11 | ok |
| stepfun: standard error | 0.0797835 | 0.0797835 | 1.3e-12 | ok |
| stepfun: tau^2 | 0.0166226 | 0.0166226 | 4.5e-14 | ok |
| stepfun: selection parameter (delta) | 0.764395 | 0.764395 | 4.7e-12 | ok |
| stepfun: standard error of delta | 0.598938 | 0.598938 | 2.3e-10 | ok |
| stepfun: likelihood ratio test | 0.117053 | 0.117053 | 1.1e-14 | ok |
| stepfun: p-value | 0.732253 | 0.732253 | 1.2e-14 | ok |
| negexp: adjusted log odds ratio | 0.00488639 | 0.00488639 | 1.2e-13 | ok |
| negexp: standard error | 0.155763 | 0.155763 | 1.6e-07 | ok |
| negexp: tau^2 | 0.0262173 | 0.0262173 | 1.3e-14 | ok |
| negexp: selection parameter (delta) | 2.77678 | 2.77678 | 1.2e-12 | ok |
| negexp: standard error of delta | 1.54162 | 1.54162 | 1.3e-06 | DIFFERENCE over 1e-6 |
| negexp: likelihood ratio test | 4.1277 | 4.1277 | 3.6e-15 | ok |
| negexp: p-value | 0.0421866 | 0.0421866 | 3.5e-17 | ok |
| halfnorm: adjusted log odds ratio | 0.101111 | 0.101111 | 4.1e-13 | ok |
| halfnorm: standard error | 0.117468 | 0.117468 | 2.8e-10 | ok |
| halfnorm: tau^2 | 0.032102 | 0.032102 | 5.0e-14 | ok |
| halfnorm: selection parameter (delta) | 2.02868 | 2.02868 | 7.7e-12 | ok |
| halfnorm: standard error of delta | 1.41262 | 1.41262 | 2.6e-09 | ok |
| halfnorm: likelihood ratio test | 2.53366 | 2.53366 | 1.6e-14 | ok |
| halfnorm: p-value | 0.111441 | 0.111441 | 1.2e-15 | ok |
| logistic: adjusted log odds ratio | 0.0323878 | 0.0323878 | 1.1e-10 | ok |
| logistic: standard error | 0.15022 | 0.15022 | 2.4e-09 | ok |
| logistic: tau^2 | 0.0291904 | 0.0291904 | 8.3e-14 | ok |
| logistic: selection parameter (delta) | 3.19687 | 3.19687 | 7.2e-11 | ok |
| logistic: standard error of delta | 1.54013 | 1.54013 | 1.9e-08 | ok |
| logistic: likelihood ratio test | 3.6887 | 3.6887 | 1.0e-14 | ok |
| logistic: p-value | 0.0547823 | 0.0547823 | 3.7e-16 | ok |

## Summary of the check

All 141 numbers saved for this page were compared with R (values that do not exist in R or Python, such as R^2 for a model without moderators, are left out); the largest absolute difference is 1.3e-06. One value differs by more than 1e-6: standard error of delta, negative exponential model (1.3e-06). Every other number agrees with R to 1.6e-07 or better. Largest absolute difference by step:

| Step | Numbers compared | Largest absolute difference from R, Python | Quantity where it occurs |
|---|---:|---|---|
| Pooled model | 15 | 3.6e-14 | Q of the random-effects model |
| Regression tests | 16 | 4.9e-15 | test statistic of the regression on the standard error |
| Rank test | 2 | 2.3e-15 | p-value of the rank correlation test |
| Trim and fill | 62 | 3.9e-14 | Q after trim and fill (L0) |
| Fail-safe N | 7 | 1.2e-20 | p-value of the general fail-safe N |
| Excess significance | 6 | 9.8e-15 | expected number of significant studies |
| Selection models | 33 | 1.3e-06 | standard error of delta, negative exponential model |

The selection model standard errors come from a numerical Hessian, which is why they agree to fewer digits than the point estimates.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
