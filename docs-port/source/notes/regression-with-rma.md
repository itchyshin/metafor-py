# Linear regression and the mixed-effects meta-regression model

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Linear regression and the mixed-effects meta-regression model</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:regression_with_rma).

Checked against R <code>metafor</code> 5.3-4: 37 values, largest difference 4.6e-14. [Details](../r-check/notes/regression-with-rma.md)

## Description

A meta-regression looks like an ordinary regression of the effect sizes on a moderator, but the observations have known and unequal sampling
variances, and the mixed-effects version adds a random effect for between-study heterogeneity. It is often asked whether `lm()` can do the
same job, and where exactly the two differ. The short answer: with the right weights `lm()` gives the same coefficients as `rma()`, and the
difference sits in the standard errors. `lm()` treats the weights as relative and estimates a residual variance from the data, while `rma()`
treats the sampling variances as known. Dividing the `lm()` standard errors by the residual standard error removes the difference, and the
Knapp-Hartung adjustment of `rma()` is the version of the model that behaves like `lm()` on purpose.

This page works through that relation on 12 effect sizes with one moderator `x`.

## Code

1. Fit the fixed-effects meta-regression with `rma(..., method = "FE")` and the weighted regression with `lm(..., weights = 1/vi)`. Compare coefficients, standard errors and the QE statistic.
2. Fit the mixed-effects meta-regression by REML, then refit `lm()` with weights `1/(vi + tau^2)`, using the `tau^2` estimate from `rma()`.
3. Refit `rma()` with the Knapp-Hartung adjustment and compare with the `lm()` standard errors and p values.
4. Fit the unweighted regression, to see what ignoring the sampling variances does.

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

These snippets run on their own from a clone of the repository (see Getting started) (`statsmodels` for the Python regression).

## Output

This code imports statsmodels, which <code>metafor</code> for Python does not install and which is not in the environment that builds this site. Install it yourself first (`python -m pip install statsmodels`) to run the code. The output below was printed by a run in a separate Python 3.13 environment that already had statsmodels 0.15.0 (NumPy 2.3.3, SciPy 1.16.2, pandas 2.3.3); nothing was installed to make it. What the code prints:

```text
[0.17974175 0.03505988] [0.17974175 0.03505988]
[0.13309133 0.01136083] [0.23127128 0.01974159]
[0.13309133 0.01136083]
30.195617099141245 30.195617099141245
0.09142701989206559 [0.1398417 0.0395491] [0.1398417 0.0395491]
[0.23846985 0.02033782] [0.23846985 0.02033782]
[0.23955987 0.02043078] [0.23955987 0.02043078]
[0.57232309 0.08165221] [0.57232309 0.08165221]
[0.11877676 0.0419419 ] [0.24394694 0.02080386]
```

## Results

With the invented data, the fixed-effects slope for `x` is 0.0351 (standard error 0.0114 from `rma()`, 0.0197 from `lm()`). The REML estimate of `tau^2` is 0.0914, and the mixed-effects slope is 0.0395 (standard error 0.0203).

### Fixed-effects model: rma() against lm() with weights 1/vi

The coefficients are identical. The `lm()` standard errors are larger than the `rma()` ones by the factor 1.7377, the residual standard error of the weighted fit; dividing by it gives the `rma()` values to the last digit.
The weighted residual sum of squares of the `lm()` fit is the QE statistic of `rma()`, the test of residual heterogeneity. If QE is near its degrees of freedom (here 10), the weights
`1/vi` are about right and `lm()` and `rma()` give similar standard errors; here QE is 30.20, much larger than 10, so the data are more variable than the sampling variances allow and `lm()` reports the wider interval.

### Mixed-effects model: rma() against lm() with weights 1/(vi + tau^2)

Once `tau^2` is added to the sampling variances, the weighted regression has the same coefficients as the mixed-effects meta-regression. The remaining residual standard error of `lm()` is
1.0046: close to 1 when `tau^2` has taken up the extra variation, which is what the random effect is for. The `rma()` standard error is again the `lm()` one divided by that value.

### Knapp-Hartung adjustment: rma() against lm()

The Knapp-Hartung adjustment multiplies the covariance matrix of the coefficients by the same residual variance and uses a t distribution, so `rma(..., test = "knha")` reproduces the `lm()` standard errors and p values exactly.
This is the sense in which `lm()` with weights `1/(vi + tau^2)` is a meta-regression with an adjusted test. It is not a way to estimate `tau^2`, which `lm()` cannot do.

### Ordinary least squares (no weights)

Without weights the intercept and slope change, because precise and imprecise studies count equally. The unweighted fit is not an inverse-variance analysis and should not be reported as a meta-regression.


## How to read this

The tables show the same regression fitted in two ways: an ordinary weighted regression and a meta-regression with rma(). The coefficients agree when the weights are the inverse sampling variances. The standard errors differ, because rma() treats the sampling variances as known and ordinary regression estimates a residual variance from the data.


## Notes

- `lm()` gives the same point estimates as `rma()` only if `tau^2` is plugged in, and the standard errors only after the rescaling or the Knapp-Hartung adjustment shown above.
- `lm()` and `statsmodels` do not estimate `tau^2`, and their confidence intervals do not account for the uncertainty of the `tau^2` estimate in the weights.

## Source of the idea

Inspired by the <code>metafor</code> project page on linear regression and the mixed-effects meta-regression model (https://www.metafor-project.org/doku.php/tips:regression_with_rma); see the original for the R version. The data, code and text here are our own.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
