# A comparison of rma() with lm(), lme() and lmer()

## Description

The studies in a meta-analysis differ in precision, and the precision of each estimate is known from the data before any model is fitted. Can a general mixed-model function use that knowledge and return what `rma()` returns? This page
fits one intercept-only model with `rma()` and then with the tools that are sometimes proposed instead: `lm()` with weights, `lme()` from the nlme package and `lmer()` from the lme4 package in R, and the closest equivalents in Python and Julia.
For each tool the question is how it treats the known sampling variances and whether the answer agrees with `rma()`.

The data are the 16 correlations between conscientiousness and medication adherence in the `dat.molloy2014` data set of the metadat package, transformed to Fisher z with `escalc(measure = "ZCOR")`. Everything is run in R metafor 5.3-4,
metafor for Python and metafor for Julia. The regression part uses weighted least squares (`lm()` in R, `statsmodels` in Python, a short function in Julia). For the mixed-model part R has `lme()` and `lmer()`, Julia has MixedModels.jl, and Python has no
mixed-model function that can use known unequal sampling variances (see the notes at the end). Where a tool exists in only one language, its numbers are shown from that language only.

Versions: R metafor 5.3-4 (R 4.6.0, nlme 3.1.169, lme4 2.0.1), Python metafor with statsmodels 0.15.0, Julia Metafor with MixedModels.jl 4.36.0.

## Steps

1. Transform the correlations to Fisher z and fit the random-effects model with `rma()`, by REML and ML.
2. Fit the same model with `rma.mv()` as a random intercept per study with known sampling variances.
3. Fit `lm()` with weights `1/(vi + tau^2)` and compare standard errors with `rma()` and with the Knapp-Hartung adjustment.
4. In R, fit `lme()` with the residual standard deviation fixed at 1 and the sampling variance as a variance function, and `lmer()` with weights `1/vi`. In Julia, fit the same fixed-variance model with MixedModels.jl.
5. Add a moderator (mean age) to the `rma()` and weighted regression fits.
6. Compare the numbers across languages, and refit twice to see whether anything changes from run to run.

### R

```r
# rma() compared with lm(), lme() and lmer(): correlations between conscientiousness and medication adherence (16 studies)
library(metafor)
library(nlme)
library(lme4)

# Fisher's z transformed correlations and their sampling variances; one row per study, so the study number is an id
dat <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat.molloy2014)
dat$study <- seq_len(nrow(dat))

# Random-effects model by REML and ML
res    <- rma(yi, vi, data = dat, method = "REML")
res_ml <- rma(yi, vi, data = dat, method = "ML")
res
logLik(res); logLik(res_ml)

# The same model as a mixed model with a random intercept per study and known sampling variances
res_mv <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, method = "REML")
res_mv$sigma2

# lm() with weights 1/(vi + tau^2), tau^2 taken from rma()
fit_lm <- lm(yi ~ 1, weights = 1/(vi + res$tau2), data = dat)
s_lm <- summary(fit_lm)
coef(fit_lm); s_lm$coefficients[, "Std. Error"]; s_lm$coefficients[, "Std. Error"] / s_lm$sigma
res_kh <- rma(yi, vi, data = dat, method = "REML", test = "knha")
res_kh$se

# lme(): the sampling variances go in as a fixed variance function and the residual sd is pinned at 1
fit_lme <- lapply(c(REML = "REML", ML = "ML"), function(m)
  lme(fixed = yi ~ 1, data = dat, random = list(study = ~ 1), weights = varFixed(value = ~ vi),
      method = m, control = list(sigma = 1)))
fit_lme_reml <- fit_lme$REML; fit_lme_ml <- fit_lme$ML
sapply(fit_lme, fixef); sapply(fit_lme, function(f) as.numeric(VarCorr(f)[1, 1]))
# restricted log-likelihood of rma() with tau^2 held at the value lme() reports (compare with logLik(res))
res_at_lme <- rma(yi, vi, data = dat, method = "REML", tau2 = as.numeric(VarCorr(fit_lme_reml)[1, 1]))
logLik(res_at_lme)

# lmer(): there is no argument for a fixed residual variance, so it is estimated next to the random-intercept variance
dat$w <- 1 / dat$vi
lmer_opts <- list(check.nobs.vs.nlev = "ignore", check.nobs.vs.nRE = "ignore")
fit_lmer <- lapply(c(REML = TRUE, ML = FALSE), function(r)
  lmer(yi ~ 1 + (1 | study), data = dat, weights = w, REML = r, control = do.call(lmerControl, lmer_opts)))
sapply(fit_lmer, fixef); sapply(fit_lmer, function(f) as.numeric(VarCorr(f)$study)); sapply(fit_lmer, sigma)^2

# With a moderator (mean age of the sample)
res_age <- rma(yi, vi, mods = ~ meanage, data = dat, method = "REML")
lm_age  <- lm(yi ~ meanage, weights = 1/(vi + res_age$tau2), data = dat)
coef(res_age); coef(lm_age)
```

### Python

```python
# rma() compared with lm() (here statsmodels WLS) and a mixed-model formulation: correlations between conscientiousness and medication adherence (16 studies)
import numpy as np
import statsmodels.api as sm
import metadat
import metafor as mf

# Fisher's z transformed correlations and their sampling variances; one row per study, so the study number is an id
dat = metadat.load("dat.molloy2014", as_frame=True)
dat = mf.escalc(measure="ZCOR", ri=dat["ri"], ni=dat["ni"], data=dat)
dat["study"] = np.arange(1, len(dat) + 1)

# Random-effects model by REML and ML
res = mf.rma(dat["yi"], dat["vi"], data=dat, method="REML")
res_ml = mf.rma(dat["yi"], dat["vi"], data=dat, method="ML")
print(res)
print(mf.logLik(res), mf.logLik(res_ml))

# The same model as a mixed model with a random intercept per study and known sampling variances
res_mv = mf.rma_mv(dat["yi"], dat["vi"], random=["~ 1 | study"], data=dat, method="REML")
print(res_mv.sigma2)

# Weighted least squares with weights 1/(vi + tau^2), tau^2 taken from rma()
X = np.ones((len(dat), 1))
fit_lm = sm.WLS(dat["yi"], X, weights=1 / (dat["vi"] + res.tau2)).fit()
print(fit_lm.params, fit_lm.bse, fit_lm.bse / np.sqrt(fit_lm.scale))
res_kh = mf.rma(dat["yi"], dat["vi"], data=dat, method="REML", test="knha")
print(res_kh.se)

# With a moderator (mean age of the sample)
res_age = mf.rma(dat["yi"], dat["vi"], mods="~ meanage", data=dat, method="REML")
Xa = sm.add_constant(dat["meanage"])
lm_age = sm.WLS(dat["yi"], Xa, weights=1 / (dat["vi"] + res_age.tau2)).fit()
print(res_age.beta, lm_age.params)
```

### Julia

```julia
# rma() compared with weighted least squares and a mixed-model formulation: correlations between conscientiousness and medication adherence (16 studies)
using Metafor, Metadat, LinearAlgebra, MixedModels, DataFrames

# Fisher's z transformed correlations and their sampling variances; one row per study, so the study number is an id
raw = Metadat.dat_molloy2014()
es = escalc("ZCOR"; ri = raw.ri, ni = raw.ni, data = raw)
dat = (yi = es.yi, vi = es.vi, meanage = Float64.(raw.meanage), study = collect(1:length(es.yi)))

# Random-effects model by REML and ML
res = rma(dat.yi, dat.vi; data = dat, method = "REML")
res_ml = rma(dat.yi, dat.vi; data = dat, method = "ML")
println(res)
println(logLik(res), " ", logLik(res_ml))

# The same model as a mixed model with a random intercept per study and known sampling variances
res_mv = rma_mv(dat.yi, dat.vi; random = ["~ 1 | study"], data = dat, method = "REML")
println(res_mv.sigma2)

# Weighted least squares written out (the standard errors are the ones lm() reports)
function wls(y, X, w)
    k, p = size(X)
    XtWX = X' * Diagonal(w) * X
    b = XtWX \ (X' * Diagonal(w) * y)
    s2 = sum(w .* (y .- X * b) .^ 2) / (k - p)
    (coef = b, se = sqrt.(diag(inv(XtWX)) .* s2), sigma = sqrt(s2))
end
X = ones(length(dat.yi), 1)
fit_lm = wls(dat.yi, X, 1 ./ (dat.vi .+ res.tau2))
println(fit_lm.coef, " ", fit_lm.se, " ", fit_lm.se ./ fit_lm.sigma)
res_kh = rma(dat.yi, dat.vi; data = dat, method = "REML", test = "knha")
println(res_kh.se)

# A second mixed-model route: MixedModels.jl with the residual sd fixed at 1 (keyword σ) and weights 1/vi
dmm = DataFrame(yi = dat.yi, vi = dat.vi, study = string.(dat.study))
fit_mm_reml = fit!(LinearMixedModel(@formula(yi ~ 1 + (1 | study)), dmm; wts = 1 ./ dmm.vi, σ = 1.0); REML = true, progress = false)
fit_mm_ml = fit!(LinearMixedModel(@formula(yi ~ 1 + (1 | study)), dmm; wts = 1 ./ dmm.vi, σ = 1.0); REML = false, progress = false)
println(fixef(fit_mm_reml), " ", only(fit_mm_reml.σs.study)^2, " ", stderror(fit_mm_reml))
println(fixef(fit_mm_ml), " ", only(fit_mm_ml.σs.study)^2, " ", stderror(fit_mm_ml))

# With a moderator (mean age of the sample)
res_age = rma(dat.yi, dat.vi; mods = "~ meanage", data = dat, method = "REML")
Xa = hcat(ones(length(dat.yi)), dat.meanage)
lm_age = wls(dat.yi, Xa, 1 ./ (dat.vi .+ res_age.tau2))
println(res_age.beta, " ", lm_age.coef)
```

These snippets run on their own once the packages are installed (nlme and lme4 for the R mixed-model fits, MixedModels.jl and DataFrames.jl for the Julia one, `statsmodels` for the Python regression). The scripts that produced the saved results
(`tips-rma-vs-lm-lme-lmer.R`, `tips-rma-vs-lm-lme-lmer.py`, `tips-rma-vs-lm-lme-lmer.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The REML random-effects model gives a mean Fisher z of 0.1499 (standard error 0.0316) with tau^2 = 0.00811; these are the R 5.3-4 values.

### Random-effects model with rma()

| Random-effects model with rma() | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, REML | 0.0081105 | 0.0081105 | 0.0081105 | 5.2e-18 | ok |
| Mean (Fisher z), REML | 0.149918 | 0.149918 | 0.149918 | 4.2e-16 | ok |
| Standard error of the mean, REML | 0.031561 | 0.031561 | 0.031561 | 3.5e-17 | ok |
| Log-likelihood, REML | 8.60956 | 8.60956 | 8.60956 | 5.3e-15 | ok |
| tau^2, ML | 0.00692678 | 0.00692678 | 0.00692678 | 1.0e-17 | ok |
| Mean (Fisher z), ML | 0.148742 | 0.148742 | 0.148742 | 3.3e-16 | ok |
| Standard error of the mean, ML | 0.0301674 | 0.0301674 | 0.0301674 | 1.7e-17 | ok |
| Log-likelihood, ML | 9.7829 | 9.7829 | 9.7829 | 5.3e-15 | ok |

### The same model as a mixed model with rma.mv() (random intercept per study, known sampling variances)

| The same model as a mixed model with rma.mv() (random intercept per study, known sampling variances) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Variance of the random intercept | 0.00810957 | 0.00810957 | 0.00810957 | 8.7e-12 | ok |
| Mean (Fisher z) | 0.149917 | 0.149917 | 0.149917 | 7.7e-12 | ok |
| Standard error of the mean | 0.03156 | 0.03156 | 0.03156 | 9.9e-12 | ok |

The mixed-model formulation is the same model. The small difference in tau^2 between `rma()` and `rma.mv()` (9.3e-07 in R) comes from the different search routines (Fisher scoring in `rma()`, a general optimiser in `rma.mv()`), and it is already there in R.

### Weighted regression with weights 1/(vi + tau^2) and the Knapp-Hartung adjustment

| Weighted regression with weights 1/(vi + tau^2) and the Knapp-Hartung adjustment | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean from the weighted regression | 0.149918 | 0.149918 | 0.149918 | 4.2e-16 | ok |
| Standard error from the regression | 0.03277 | 0.03277 | 0.03277 | 4.9e-17 | ok |
| Residual standard error of the regression | 1.03831 | 1.03831 | 1.03831 | 4.9e-15 | ok |
| Regression standard error divided by the residual standard error | 0.031561 | 0.031561 | 0.031561 | 3.5e-17 | ok |
| Standard error from rma() with test = knha | 0.03277 | 0.03277 | 0.03277 | 4.2e-17 | ok |

With the `rma()` estimate of tau^2 as plug-in, `lm()` returns the same mean. Its standard error is 0.03277 against 0.03156 for `rma()`, because `lm()` estimates a residual variance (residual standard error 1.0383) instead of taking the weights as exact.
Dividing by that value gives the `rma()` standard error, and the Knapp-Hartung adjustment of `rma()` reproduces the `lm()` one.

### With the moderator mean age

| With the moderator mean age | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 (residual) | 0.00715676 | 0.00715676 | 0.00715676 | 4.3e-18 | ok |
| Coefficient, intercept: rma() | 0.274074 | 0.274074 | 0.274074 | 7.8e-16 | ok |
| Coefficient, intercept: weighted regression | 0.274074 | 0.274074 | 0.274074 | 1.7e-16 | ok |
| Coefficient, slope for mean age: rma() | -0.00240273 | -0.00240273 | -0.00240273 | 8.2e-18 | ok |
| Coefficient, slope for mean age: weighted regression | -0.00240273 | -0.00240273 | -0.00240273 | 6.5e-18 | ok |

### Mixed-model functions with the known variances

| REML | rma() | rma.mv() | lme() | lmer() | MixedModels.jl |
|---|---|---|---|---|---|
| Language | R | R | R | R | Julia |
| Mean (Fisher z) | 0.149918 | 0.149917 | 0.150772 | 0.141556 | 0.149917 |
| Standard error of the mean | 0.031561 | 0.031560 | 0.032720 | 0.030719 | 0.031560 |
| tau^2 (variance of the random intercept) | 0.008111 | 0.008110 | 0.009156 | 0.004649 | 0.008110 |
| Residual variance | known vi | known vi | fixed at 1 times vi | 1.5865 times vi (estimated) | fixed at 1 times vi |

| ML | rma() | lme() | lmer() | MixedModels.jl |
|---|---|---|---|---|
| Language | R | R | R | Julia |
| Mean (Fisher z) | 0.148742 | 0.148742 | 0.139546 | 0.148742 |
| Standard error of the mean | 0.030167 | 0.030167 | 0.029297 | 0.030167 |
| tau^2 (variance of the random intercept) | 0.006927 | 0.006926 | 0.003675 | 0.006926 |
| Residual variance | known vi | fixed at 1 times vi | 1.5912 times vi (estimated) | fixed at 1 times vi |

- `lme()` with `weights = varFixed(~ vi)` and the residual standard deviation fixed at 1 is meant to be the same model as `rma()`. With ML it is: mean 0.148742 against 0.148742, tau^2 0.006926 against 0.006927; the last digits differ by the optimiser tolerance.
- With REML `lme()` does not agree with `rma()` on these data: tau^2 = 0.009156 against 0.008111, and a mean of 0.1508 against 0.1499. The restricted log-likelihood of `rma()` evaluated at the `lme()` value of tau^2 is 8.5955,
  below its maximum 8.6096, so the `rma()` value is the maximiser of the restricted likelihood as `rma()` defines it. The same model fitted by REML with a different program, MixedModels.jl with the residual standard deviation fixed at 1 (last column), lands on the
  `rma.mv()` values (tau^2 0.008110 against 0.008110) and close to `rma()`. So the REML difference is specific to `lme()` under a fixed residual standard deviation and is not a general feature of fixed-variance REML. We did not trace why `lme()` behaves this way; the log-likelihoods
  that `lme()` and `rma()` report are not on the same scale and should not be compared with each other.
- `lmer()` has no argument that fixes the residual variance. With one row per study the random intercept and the residual can only be separated through the weights, `lmer()` refuses to fit unless its checks on the number of levels are switched off, and the fit then
  estimates a residual variance of 1.586 next to tau^2 = 0.00465 (REML) or 1.591 next to tau^2 = 0.00367 (ML). This is a different model, with variances `sigma^2 * vi + tau^2`, and its REML mean 0.1416 differs from the `rma()` mean 0.1499.
  For a random-effects meta-analysis `lmer()` is not a substitute for `rma()`.
- In Julia, `LinearMixedModel(@formula(yi ~ 1 + (1 | study)), data; wts = 1 ./ vi, σ = 1.0)` in MixedModels.jl 4.36.0 holds the residual standard deviation at 1, so the weights are taken as exact. Against `rma.mv()` under REML the largest absolute difference is 9.3e-09 (mean, tau^2 and standard error), and against `rma()` under ML it is 5.3e-07. It is therefore an independent mixed-model check of the metafor numbers that does not use metafor code.

### Run-to-run stability

The R and Julia scripts were each run twice in a row from scratch, and the Python script was run again and compared with its earlier saved file. The results files came out byte for byte identical every time, so none of the numbers above, including the `lme()`, `lmer()` and MixedModels.jl ones, varies from run to run.

### Agreement across languages

The tables above set the R 5.3-4 value beside the Python and Julia value for 21 quantities. The largest absolute difference from R in any of them is 9.9e-12; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The lme(), lmer() and MixedModels.jl results are from one language each and are not part of this count; the MixedModels.jl values are compared with `rma.mv()` and `rma()` in the table above.

## Notes

- Python: `statsmodels` 0.15.0 `MixedLM` takes no weights argument and has no option to fix the scale parameter, which it estimates, and it cannot hold unequal known sampling variances in the residual. Not yet available in Python: a mixed-model fit with known unequal sampling variances other than `rma_mv()`. The Python run therefore uses `rma_mv()` for the mixed-model formulation, which is metafor itself and not an independent check.
- Julia: MixedModels.jl 4.36.0 does offer this model, through the `σ` keyword of `LinearMixedModel` together with `wts` (spelled with the Greek letter in this version; other versions were not tested). The Julia run uses it as an independent check next to `rma_mv()`.
- Nothing is faked: the `lme()` and `lmer()` numbers come from R only, the MixedModels.jl numbers from Julia only, and each is marked as such.
- The comparison covers an intercept-only model with one row per study. With several rows per study, `rma.mv()` is the tool that takes known sampling covariances, and mixed-model functions need the same care about the residual variance.

## Source of the idea

Inspired by the metafor project page comparing rma() with lm(), lme() and lmer() (https://www.metafor-project.org/doku.php/tips:rma_vs_lm_lme_lmer); see the original for the R version. The code, text and checks here are our own.
