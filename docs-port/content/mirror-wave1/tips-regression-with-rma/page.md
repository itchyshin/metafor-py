# Linear regression and the mixed-effects meta-regression model

## Description

A meta-regression looks like an ordinary regression of the effect sizes on a moderator, but the observations have known and unequal sampling
variances, and the mixed-effects version adds a random effect for between-study heterogeneity. It is often asked whether `lm()` can do the
same job, and where exactly the two differ. The short answer: with the right weights `lm()` gives the same coefficients as `rma()`, and the
difference sits in the standard errors. `lm()` treats the weights as relative and estimates a residual variance from the data, while `rma()`
treats the sampling variances as known. Dividing the `lm()` standard errors by the residual standard error removes the difference, and the
Knapp-Hartung adjustment of `rma()` is the version of the model that behaves like `lm()` on purpose.

This page works through that relation on 12 effect sizes with one moderator `x`. The numbers were invented for this page, and the same steps run
in R metafor 5.3-4, metafor for Python (with `statsmodels` for the ordinary regression) and metafor for Julia (where the weighted least squares
step is written out in five lines, since no regression package is used on this page).

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the fixed-effects meta-regression with `rma(..., method = "FE")` and the weighted regression with `lm(..., weights = 1/vi)`. Compare coefficients, standard errors and the QE statistic.
2. Fit the mixed-effects meta-regression by REML, then refit `lm()` with weights `1/(vi + tau^2)`, using the `tau^2` estimate from `rma()`.
3. Refit `rma()` with the Knapp-Hartung adjustment and compare with the `lm()` standard errors and p values.
4. Fit the unweighted regression, to see what ignoring the sampling variances does.
5. Compare the numbers across languages.

### R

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

### Python

```python
# Ordinary weighted regression versus the meta-regression model of rma(): 12 invented effects with one moderator
import numpy as np
import pandas as pd
import statsmodels.api as sm
import metafor as mf

# Our own small data set: effect size yi, known sampling variance vi, and a moderator x (invented for this page)
dat = pd.DataFrame({
    "yi": [0.42, 0.03, 0.55, -0.12, 0.78, 0.31, 1.02, 0.15, 1.18, 0.46, 0.88, 1.05],
    "vi": [0.040, 0.055, 0.030, 0.062, 0.045, 0.038, 0.070, 0.033, 0.052, 0.041, 0.065, 0.036],
    "x":  [2, 4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19]})
X = sm.add_constant(dat["x"])

# 1. Fixed-effects meta-regression, and weighted least squares with inverse-variance weights
fe = mf.rma(dat["yi"], dat["vi"], mods="~ x", data=dat, method="FE")
lm_fe = sm.WLS(dat["yi"], X, weights=1 / dat["vi"]).fit()
sigma_fe = np.sqrt(lm_fe.scale)                       # residual standard error
print(fe.beta, lm_fe.params.values)                   # same coefficients
print(fe.se, lm_fe.bse.values)                        # different standard errors
print(lm_fe.bse.values / sigma_fe)                    # lm standard errors divided by sigma: the rma() ones
print(fe.QE, lm_fe.scale * lm_fe.df_resid)            # the residual sum of squares is the QE statistic

# 2. Mixed-effects meta-regression: estimate tau^2, then weight by 1/(vi + tau^2)
re = mf.rma(dat["yi"], dat["vi"], mods="~ x", data=dat, method="REML")
lm_re = sm.WLS(dat["yi"], X, weights=1 / (dat["vi"] + re.tau2)).fit()
sigma_re = np.sqrt(lm_re.scale)
print(re.tau2, re.beta, lm_re.params.values)
print(re.se, lm_re.bse.values / sigma_re)

# 3. The Knapp-Hartung adjustment rescales the standard errors in the way lm does
kh = mf.rma(dat["yi"], dat["vi"], mods="~ x", data=dat, method="REML", test="knha")
print(kh.se, lm_re.bse.values)
print(kh.pval, lm_re.pvalues.values)

# 4. Ordinary least squares ignores the sampling variances
lm_ols = sm.OLS(dat["yi"], X).fit()
print(lm_ols.params.values, lm_ols.bse.values)
```

### Julia

```julia
# Ordinary weighted regression versus the meta-regression model of rma(): 12 invented effects with one moderator
using Metafor, LinearAlgebra, Distributions

# Our own small data set: effect size yi, known sampling variance vi, and a moderator x (invented for this page)
yi = [0.42, 0.03, 0.55, -0.12, 0.78, 0.31, 1.02, 0.15, 1.18, 0.46, 0.88, 1.05]
vi = [0.040, 0.055, 0.030, 0.062, 0.045, 0.038, 0.070, 0.033, 0.052, 0.041, 0.065, 0.036]
x  = [2, 4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19]
dat = (yi = yi, vi = vi, x = Float64.(x))
X = hcat(ones(length(x)), Float64.(x))

# Weighted least squares written out (the standard errors are the ones lm() reports): coefficients, standard errors, sigma, df
function wls(y, X, w)
    k, p = size(X)
    XtWX = X' * Diagonal(w) * X
    b = XtWX \ (X' * Diagonal(w) * y)
    rss = sum(w .* (y .- X * b) .^ 2)
    s2 = rss / (k - p)
    se = sqrt.(diag(inv(XtWX)) .* s2)
    (coef = b, se = se, sigma = sqrt(s2), rss = rss, df = k - p)
end

# 1. Fixed-effects meta-regression, and weighted least squares with inverse-variance weights
fe = rma(yi, vi; mods = "~ x", data = dat, method = "FE")
lm_fe = wls(yi, X, 1 ./ vi)
println(fe.beta, " ", lm_fe.coef)              # same coefficients
println(fe.se, " ", lm_fe.se)                   # different standard errors
println(lm_fe.se ./ lm_fe.sigma)                # lm standard errors divided by sigma: the rma() ones
println(fe.QE, " ", lm_fe.rss)                  # the residual sum of squares is the QE statistic

# 2. Mixed-effects meta-regression: estimate tau^2, then weight by 1/(vi + tau^2)
re = rma(yi, vi; mods = "~ x", data = dat, method = "REML")
lm_re = wls(yi, X, 1 ./ (vi .+ re.tau2))
println(re.tau2, " ", re.beta, " ", lm_re.coef)
println(re.se, " ", lm_re.se ./ lm_re.sigma)

# 3. The Knapp-Hartung adjustment rescales the standard errors in the way lm does
kh = rma(yi, vi; mods = "~ x", data = dat, method = "REML", test = "knha")
println(kh.se, " ", lm_re.se)
pt = 2 .* ccdf.(TDist(lm_re.df), abs.(lm_re.coef ./ lm_re.se))
println(kh.pval, " ", pt)

# 4. Ordinary least squares ignores the sampling variances
lm_ols = wls(yi, X, ones(length(yi)))
println(lm_ols.coef, " ", lm_ols.se)
```

These snippets run on their own once the packages are installed (`statsmodels` for the Python regression). The scripts that produced the saved results
(`tips-regression-with-rma.R`, `tips-regression-with-rma.py`, `tips-regression-with-rma.jl`) run these snippets and additionally write the numbers to a results file.

## Results

With the invented data, the fixed-effects slope for `x` is 0.0351 (standard error 0.0114 from `rma()`, 0.0197 from `lm()`).
The REML estimate of `tau^2` is 0.0914, and the mixed-effects slope is 0.0395 (standard error 0.0203). These are R 5.3-4 values.

### Fixed-effects model: rma() against lm() with weights 1/vi

| Fixed-effects model: rma() against lm() with weights 1/vi | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient, intercept: rma() | 0.179742 | 0.179742 | 0.179742 | 7.8e-16 | ok |
| Coefficient, intercept: lm() | 0.179742 | 0.179742 | 0.179742 | 4.7e-16 | ok |
| Standard error, intercept: rma() | 0.133091 | 0.133091 | 0.133091 | 3.1e-16 | ok |
| Standard error, intercept: lm() | 0.231271 | 0.231271 | 0.231271 | 3.1e-16 | ok |
| Standard error, intercept: lm() divided by the residual standard error | 0.133091 | 0.133091 | 0.133091 | 3.6e-16 | ok |
| Coefficient, slope for x: rma() | 0.0350599 | 0.0350599 | 0.0350599 | 2.8e-17 | ok |
| Coefficient, slope for x: lm() | 0.0350599 | 0.0350599 | 0.0350599 | 6.9e-18 | ok |
| Standard error, slope for x: rma() | 0.0113608 | 0.0113608 | 0.0113608 | 5.0e-17 | ok |
| Standard error, slope for x: lm() | 0.0197416 | 0.0197416 | 0.0197416 | 1.7e-17 | ok |
| Standard error, slope for x: lm() divided by the residual standard error | 0.0113608 | 0.0113608 | 0.0113608 | 5.6e-17 | ok |
| Residual standard error of lm() | 1.73769 | 1.73769 | 1.73769 | 3.1e-15 | ok |
| QE statistic of rma() | 30.1956 | 30.1956 | 30.1956 | 4.6e-14 | ok |
| Weighted residual sum of squares of lm() | 30.1956 | 30.1956 | 30.1956 | 5.7e-14 | ok |

The coefficients are identical. The `lm()` standard errors are larger than the `rma()` ones by the factor 1.7377, the residual standard error of the weighted fit; dividing by it gives the `rma()` values to the last digit.
The weighted residual sum of squares of the `lm()` fit is the QE statistic of `rma()`, the test of residual heterogeneity. If QE is near its degrees of freedom (here 10), the weights
`1/vi` are about right and `lm()` and `rma()` give similar standard errors; here QE is 30.20, much larger than 10, so the data are more variable than the sampling variances allow and `lm()` reports the wider interval.

### Mixed-effects model: rma() against lm() with weights 1/(vi + tau^2)

| Mixed-effects model: rma() against lm() with weights 1/(vi + tau^2) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 (REML) | 0.091427 | 0.091427 | 0.091427 | 2.8e-17 | ok |
| Coefficient, intercept: rma() | 0.139842 | 0.139842 | 0.139842 | 1.2e-15 | ok |
| Coefficient, intercept: lm() | 0.139842 | 0.139842 | 0.139842 | 6.7e-16 | ok |
| Standard error, intercept: rma() | 0.23847 | 0.23847 | 0.23847 | 5.3e-16 | ok |
| Standard error, intercept: lm() | 0.23956 | 0.23956 | 0.23956 | 7.8e-16 | ok |
| Standard error, intercept: lm() divided by the residual standard error | 0.23847 | 0.23847 | 0.23847 | 5.8e-16 | ok |
| Coefficient, slope for x: rma() | 0.0395491 | 0.0395491 | 0.0395491 | 1.7e-16 | ok |
| Coefficient, slope for x: lm() | 0.0395491 | 0.0395491 | 0.0395491 | 5.6e-17 | ok |
| Standard error, slope for x: rma() | 0.0203378 | 0.0203378 | 0.0203378 | 6.9e-18 | ok |
| Standard error, slope for x: lm() | 0.0204308 | 0.0204308 | 0.0204308 | 2.4e-17 | ok |
| Standard error, slope for x: lm() divided by the residual standard error | 0.0203378 | 0.0203378 | 0.0203378 | 3.5e-18 | ok |
| Residual standard error of lm() | 1.00457 | 1.00457 | 1.00457 | 1.1e-15 | ok |

Once `tau^2` is added to the sampling variances, the weighted regression has the same coefficients as the mixed-effects meta-regression. The remaining residual standard error of `lm()` is
1.0046: close to 1 when `tau^2` has taken up the extra variation, which is what the random effect is for. The `rma()` standard error is again the `lm()` one divided by that value.

### Knapp-Hartung adjustment: rma() against lm()

| Knapp-Hartung adjustment: rma() against lm() | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Standard error, intercept: rma() with test = knha | 0.23956 | 0.23956 | 0.23956 | 7.8e-16 | ok |
| Standard error, intercept: lm() | 0.23956 | 0.23956 | 0.23956 | 7.8e-16 | ok |
| p value, intercept: rma() with test = knha | 0.572323 | 0.572323 | 0.572323 | 2.4e-15 | ok |
| p value, intercept: lm() (t test) | 0.572323 | 0.572323 | 0.572323 | 1.2e-15 | ok |
| Standard error, slope for x: rma() with test = knha | 0.0204308 | 0.0204308 | 0.0204308 | 3.1e-17 | ok |
| Standard error, slope for x: lm() | 0.0204308 | 0.0204308 | 0.0204308 | 2.4e-17 | ok |
| p value, slope for x: rma() with test = knha | 0.0816522 | 0.0816522 | 0.0816522 | 1.6e-15 | ok |
| p value, slope for x: lm() (t test) | 0.0816522 | 0.0816522 | 0.0816522 | 1.9e-16 | ok |

The Knapp-Hartung adjustment multiplies the covariance matrix of the coefficients by the same residual variance and uses a t distribution, so `rma(..., test = "knha")` reproduces the `lm()` standard errors and p values exactly.
This is the sense in which `lm()` with weights `1/(vi + tau^2)` is a meta-regression with an adjusted test. It is not a way to estimate `tau^2`, which `lm()` cannot do.

### Ordinary least squares (no weights)

| Ordinary least squares (no weights) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient, intercept | 0.118777 | 0.118777 | 0.118777 | 4.3e-16 | ok |
| Standard error, intercept | 0.243947 | 0.243947 | 0.243947 | 3.6e-16 | ok |
| Coefficient, slope for x | 0.0419419 | 0.0419419 | 0.0419419 | 6.2e-17 | ok |
| Standard error, slope for x | 0.0208039 | 0.0208039 | 0.0208039 | 3.1e-17 | ok |

Without weights the intercept and slope change, because precise and imprecise studies count equally. The unweighted fit is not an inverse-variance analysis and should not be reported as a meta-regression.

### Agreement across languages

The tables above set the R 5.3-4 value beside the Python and Julia value for 37 quantities. The largest absolute difference from R in any of them is 5.7e-14; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## Notes

- `lm()` gives the same point estimates as `rma()` only if `tau^2` is plugged in, and the standard errors only after the rescaling or the Knapp-Hartung adjustment shown above.
- `lm()` and `statsmodels` do not estimate `tau^2`, and their confidence intervals do not account for the uncertainty of the `tau^2` estimate in the weights.
- Not yet available: nothing needed for this page is missing from the Python or Julia versions of metafor. The Julia weighted regression is written out by hand; any regression package would give the same numbers.

## Source of the idea

Inspired by the metafor project page on linear regression and the mixed-effects meta-regression model (https://www.metafor-project.org/doku.php/tips:regression_with_rma); see the original for the R version. The data, code and text here are our own.
