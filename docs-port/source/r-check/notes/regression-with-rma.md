# Numbers checked against R: Linear regression and the mixed-effects meta-regression model

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Linear regression and the mixed-effects meta-regression model</p>
```

This page is for readers who want to see how closely the numbers of [Linear regression and the mixed-effects meta-regression model](../../notes/regression-with-rma.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Linear regression and the mixed-effects meta-regression model](../../notes/regression-with-rma.md)

```{raw} html
<p class="count-line" data-n="37" data-big="4.6e-14" data-bad="0"><strong>Values listed on this page: 37</strong> (Python beside R, in the tables below). Largest difference 4.6e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Ordinary weighted regression versus the meta-regression model of rma(): 12 invented effects with one moderator
library(metafor)

# Our own small data set: effect size yi, known sampling variance vi, and a moderator x (invented for this page)
dat <- data.frame(
  yi = c(0.42, 0.03, 0.55, -0.12, 0.78, 0.31, 1.02, 0.15, 1.18, 0.46, 0.88, 1.05),
  vi = c(0.040, 0.055, 0.030, 0.062, 0.045, 0.038, 0.070, 0.033, 0.052, 0.041, 0.065, 0.036),
  x  = c(2, 4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19))

# 1. Fixed-effects meta-regression, and lm() with inverse-variance weights
fe <- rma(yi, vi, mods = ~ x, data = dat, method = "FE")
lm_fe <- lm(yi ~ x, weights = 1/vi, data = dat)
s_fe <- summary(lm_fe)
coef(fe); coef(lm_fe)                               # same coefficients
fe$se; s_fe$coefficients[, "Std. Error"]            # different standard errors
s_fe$coefficients[, "Std. Error"] / s_fe$sigma      # lm standard errors divided by the residual standard error: the rma() ones
fe$QE; s_fe$sigma^2 * df.residual(lm_fe)            # the residual sum of squares of the weighted fit is the QE statistic

# 2. Mixed-effects meta-regression: estimate tau^2, then weight by 1/(vi + tau^2) in lm()
re <- rma(yi, vi, mods = ~ x, data = dat, method = "REML")
lm_re <- lm(yi ~ x, weights = 1/(vi + re$tau2), data = dat)
s_re <- summary(lm_re)
re$tau2
coef(re); coef(lm_re)
re$se; s_re$coefficients[, "Std. Error"] / s_re$sigma

# 3. The Knapp-Hartung adjustment rescales the standard errors in the way lm() does
kh <- rma(yi, vi, mods = ~ x, data = dat, method = "REML", test = "knha")
kh$se; s_re$coefficients[, "Std. Error"]
kh$pval; s_re$coefficients[, "Pr(>|t|)"]

# 4. Ordinary least squares ignores the sampling variances
lm_ols <- lm(yi ~ x, data = dat)
coef(lm_ols); summary(lm_ols)$coefficients[, "Std. Error"]
```

## Python beside R

### Fixed-effects model: rma() against lm() with weights 1/vi

| Fixed-effects model: rma() against lm() with weights 1/vi | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient, intercept: rma() | 0.179742 | 0.179742 | 4.2e-16 | ok |
| Coefficient, intercept: lm() | 0.179742 | 0.179742 | 1.1e-16 | ok |
| Standard error, intercept: rma() | 0.133091 | 0.133091 | 3.1e-16 | ok |
| Standard error, intercept: lm() | 0.231271 | 0.231271 | 3.1e-16 | ok |
| Standard error, intercept: lm() divided by the residual standard error | 0.133091 | 0.133091 | 3.6e-16 | ok |
| Coefficient, slope for x: rma() | 0.0350599 | 0.0350599 | 2.1e-17 | ok |
| Coefficient, slope for x: lm() | 0.0350599 | 0.0350599 | 6.9e-18 | ok |
| Standard error, slope for x: rma() | 0.0113608 | 0.0113608 | 5.0e-17 | ok |
| Standard error, slope for x: lm() | 0.0197416 | 0.0197416 | 3.5e-18 | ok |
| Standard error, slope for x: lm() divided by the residual standard error | 0.0113608 | 0.0113608 | 5.6e-17 | ok |
| Residual standard error of lm() | 1.73769 | 1.73769 | 2.7e-15 | ok |
| QE statistic of rma() | 30.1956 | 30.1956 | 4.6e-14 | ok |
| Weighted residual sum of squares of lm() | 30.1956 | 30.1956 | 4.6e-14 | ok |

### Mixed-effects model: rma() against lm() with weights 1/(vi + tau^2)

| Mixed-effects model: rma() against lm() with weights 1/(vi + tau^2) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2 (REML) | 0.091427 | 0.091427 | 1.4e-17 | ok |
| Coefficient, intercept: rma() | 0.139842 | 0.139842 | 1.2e-15 | ok |
| Coefficient, intercept: lm() | 0.139842 | 0.139842 | 1.9e-16 | ok |
| Standard error, intercept: rma() | 0.23847 | 0.23847 | 5.3e-16 | ok |
| Standard error, intercept: lm() | 0.23956 | 0.23956 | 7.8e-16 | ok |
| Standard error, intercept: lm() divided by the residual standard error | 0.23847 | 0.23847 | 5.8e-16 | ok |
| Coefficient, slope for x: rma() | 0.0395491 | 0.0395491 | 1.7e-16 | ok |
| Coefficient, slope for x: lm() | 0.0395491 | 0.0395491 | 5.6e-17 | ok |
| Standard error, slope for x: rma() | 0.0203378 | 0.0203378 | 6.9e-18 | ok |
| Standard error, slope for x: lm() | 0.0204308 | 0.0204308 | 2.4e-17 | ok |
| Standard error, slope for x: lm() divided by the residual standard error | 0.0203378 | 0.0203378 | 3.5e-18 | ok |
| Residual standard error of lm() | 1.00457 | 1.00457 | 1.1e-15 | ok |

### Knapp-Hartung adjustment: rma() against lm()

| Knapp-Hartung adjustment: rma() against lm() | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Standard error, intercept: rma() with test = knha | 0.23956 | 0.23956 | 7.8e-16 | ok |
| Standard error, intercept: lm() | 0.23956 | 0.23956 | 7.8e-16 | ok |
| p value, intercept: rma() with test = knha | 0.572323 | 0.572323 | 2.4e-15 | ok |
| p value, intercept: lm() (t test) | 0.572323 | 0.572323 | 1.2e-15 | ok |
| Standard error, slope for x: rma() with test = knha | 0.0204308 | 0.0204308 | 3.1e-17 | ok |
| Standard error, slope for x: lm() | 0.0204308 | 0.0204308 | 2.4e-17 | ok |
| p value, slope for x: rma() with test = knha | 0.0816522 | 0.0816522 | 1.6e-15 | ok |
| p value, slope for x: lm() (t test) | 0.0816522 | 0.0816522 | 1.9e-16 | ok |

### Ordinary least squares (no weights)

| Ordinary least squares (no weights) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient, intercept | 0.118777 | 0.118777 | 4.2e-17 | ok |
| Standard error, intercept | 0.243947 | 0.243947 | 3.3e-16 | ok |
| Coefficient, slope for x | 0.0419419 | 0.0419419 | 3.5e-17 | ok |
| Standard error, slope for x | 0.0208039 | 0.0208039 | 3.1e-17 | ok |

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
