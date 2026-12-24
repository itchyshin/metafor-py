# Pooling single proportions: transformations against a binomial model

## Description

Many meta-analyses pool one proportion per study: a response rate, a prevalence, a complication rate. The classical route
has two steps. Each study is first reduced to an effect size and a sampling variance on some scale, and the effect sizes
are then pooled as if they were normally distributed with known variances. The scale is a choice, and there are four common ones:

| Measure | Scale | Sampling variance | Weak point |
|---|---|---|---|
| `"PR"` | the proportion itself | p(1 - p)/n | intervals can leave the range 0 to 1; the variance is zero when p is 0 or 1 |
| `"PLO"` | logit, log(p/(1 - p)) | 1/x + 1/(n - x) | undefined when x is 0 or n, so a correction is added |
| `"PAS"` | arcsine of the square root of p | 1/(4n) | the pooled value is harder to interpret; back-transformation is approximate |
| `"PFT"` | Freeman-Tukey double arcsine | 1/(4n + 2) | the back-transformation needs a sample size, and the choice matters |

The alternative has one step: keep the counts, assume that the number of events in each study is binomial, and put a normal
random effect on the logit of the true proportions. This is a logistic regression with a random intercept, fitted by
`rma.glmm` with `measure = "PLO"`. It needs no correction for studies with 0% or 100%.

The data are 14 studies of hyperdynamic therapy for cerebral vasospasm, `dat.pritz1997` in the metadat packages (the R
package, `metadat` for Python and `Metadat.jl` for Julia). Each study reports how many of its treated patients improved.
The studies are small (5 to 68 patients), the proportions are high, and in 2 studies every patient improved. That is the setting
in which the choice of scale shows.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia. In R, `rma.glmm` hands the model to the lme4 package;
the Python and Julia packages have their own fitting engine.

## Steps

1. Load the data.
2. Compute the effect sizes on the four scales with `escalc`, and fit a random-effects model (REML) to each.
3. Back-transform the pooled value, its confidence interval and its prediction interval to proportions with `predict`.
4. For the logit, compare three corrections for the studies with 100%.
5. Fit the binomial model with `rma.glmm`, and the normal model by maximum likelihood for a like-for-like comparison.
6. Vary the binomial model: Laplace approximation in place of adaptive quadrature, and no heterogeneity.
7. Compare the numbers across the three languages.

### R

```r
# Pooling single proportions: four transformations under a normal model, and a binomial model
library(metafor)

dat <- dat.pritz1997   # 14 studies: xi patients improved out of ni treated

# Step 1: one effect size and sampling variance per study, on four scales
es_pr  <- escalc(measure = "PR",  xi = xi, ni = ni, data = dat)   # raw proportion
es_plo <- escalc(measure = "PLO", xi = xi, ni = ni, data = dat)   # logit
es_pas <- escalc(measure = "PAS", xi = xi, ni = ni, data = dat)   # arcsine square root
es_pft <- escalc(measure = "PFT", xi = xi, ni = ni, data = dat)   # Freeman-Tukey double arcsine

# Step 2: random-effects model with a normal within-study model (REML)
fit_pr  <- rma(yi, vi, data = es_pr)
fit_plo <- rma(yi, vi, data = es_plo)
fit_pas <- rma(yi, vi, data = es_pas)
fit_pft <- rma(yi, vi, data = es_pft)

# Back to proportions; the Freeman-Tukey back-transformation needs a sample size (here the harmonic mean)
predict(fit_pr)
predict(fit_plo, transf = transf.ilogit)
predict(fit_pas, transf = transf.iarcsin)
predict(fit_pft, transf = transf.ipft.hm, targs = list(ni = dat$ni))

# The logit needs a correction for studies in which every patient improved: three choices
plo_all   <- rma(yi, vi, data = escalc(measure = "PLO", xi = xi, ni = ni, data = dat, to = "all"))   # 1/2 in every study
plo_small <- rma(yi, vi, data = escalc(measure = "PLO", xi = xi, ni = ni, data = dat, add = 0.1))    # 0.1 where needed

# Binomial within-study model: no transformation of the single studies, no correction
fit_ml   <- rma(yi, vi, data = es_plo, method = "ML")                           # normal model, ML, for comparison
fit_glmm <- rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat)             # logistic model with a random intercept
print(fit_glmm)
predict(fit_glmm, transf = transf.ilogit)

# Two variations: Laplace approximation in place of 7 quadrature points, and a model without heterogeneity
glmm_laplace <- rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat, nAGQ = 1)
glmm_ee      <- rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat, method = "EE")
```

### Python

```python
# Pooling single proportions: four transformations under a normal model, and a binomial model
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.pritz1997"))   # 14 studies: xi patients improved out of ni treated
counts = dict(xi=dat["xi"], ni=dat["ni"])

# Step 1: one effect size and sampling variance per study, on four scales
# (PR raw proportion, PLO logit, PAS arcsine square root, PFT Freeman-Tukey double arcsine)
es = {m: mf.escalc(m, **counts) for m in ("PR", "PLO", "PAS", "PFT")}

# Step 2: random-effects model with a normal within-study model (REML)
fit_pr, fit_plo, fit_pas, fit_pft = (mf.rma(e["yi"], e["vi"]) for e in es.values())

# Back to proportions; the Freeman-Tukey back-transformation needs a sample size (here the harmonic mean)
print(mf.predict(fit_pr))
print(mf.predict(fit_plo, transf=mf.transf_ilogit))
print(mf.predict(fit_pas, transf=mf.transf_iarcsin))
print(mf.predict(fit_pft, transf=mf.transf_ipft_hm, targs=dict(ni=dat["ni"].to_numpy())))

# The logit needs a correction for studies in which every patient improved: three choices
es_all, es_small = mf.escalc("PLO", to="all", **counts), mf.escalc("PLO", add=0.1, **counts)
plo_all   = mf.rma(es_all["yi"], es_all["vi"])       # 1/2 in every study
plo_small = mf.rma(es_small["yi"], es_small["vi"])   # 0.1 where needed

# Binomial within-study model: no transformation of the single studies, no correction
fit_ml   = mf.rma(es["PLO"]["yi"], es["PLO"]["vi"], method="ML")   # normal model, ML, for comparison
fit_glmm = mf.rma_glmm(measure="PLO", **counts)                    # logistic model with a random intercept
print(fit_glmm)
print(mf.predict(fit_glmm, transf=mf.transf_ilogit))

# Two variations: Laplace approximation in place of 7 quadrature points, and a model without heterogeneity
glmm_laplace = mf.rma_glmm(measure="PLO", nAGQ=1, **counts)
glmm_ee      = mf.rma_glmm(measure="PLO", method="EE", **counts)
```

### Julia

```julia
# Pooling single proportions: four transformations under a normal model, and a binomial model
using Metafor
using Metadat
using DataFrames

dat = DataFrame(Metadat.dat_pritz1997())   # 14 studies: xi patients improved out of ni treated
counts = (xi = dat.xi, ni = dat.ni)

# Step 1: one effect size and sampling variance per study, on four scales
# (PR raw proportion, PLO logit, PAS arcsine square root, PFT Freeman-Tukey double arcsine)
es = Dict(m => escalc(m; counts...) for m in ["PR", "PLO", "PAS", "PFT"])

# Step 2: random-effects model with a normal within-study model (REML)
fit_pr, fit_plo, fit_pas, fit_pft = (rma(es[m].yi, es[m].vi) for m in ["PR", "PLO", "PAS", "PFT"])

# Back to proportions; the Freeman-Tukey back-transformation needs a sample size (here the harmonic mean)
display(predict(fit_pr))
display(predict(fit_plo; transf = transf_ilogit))
display(predict(fit_pas; transf = transf_iarcsin))
display(predict(fit_pft; transf = transf_ipft_hm, targs = (ni = dat.ni,)))

# The logit needs a correction for studies in which every patient improved: three choices
es_all, es_small = escalc("PLO"; to = "all", counts...), escalc("PLO"; add = 0.1, counts...)
plo_all   = rma(es_all.yi, es_all.vi)       # 1/2 in every study
plo_small = rma(es_small.yi, es_small.vi)   # 0.1 where needed

# Binomial within-study model: no transformation of the single studies, no correction
fit_ml   = rma(es["PLO"].yi, es["PLO"].vi; method = "ML")     # normal model, ML, for comparison
fit_glmm = rma_glmm(; measure = "PLO", counts...)             # logistic model with a random intercept
display(fit_glmm)
display(predict(fit_glmm; transf = transf_ilogit))

# Two variations: Laplace approximation in place of 7 quadrature points, and a model without heterogeneity
glmm_laplace = rma_glmm(; measure = "PLO", nAGQ = 1, counts...)
glmm_ee      = rma_glmm(; measure = "PLO", method = "EE", counts...)
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`proportions-glmm.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

The R snippet keeps one data frame per scale, as `escalc` returns the data with `yi` and `vi` added. The Python snippet
holds the four results in a dictionary built by a comprehension and unpacks the four fits from a generator; the counts
travel as keyword arguments (`**counts`). The Julia snippet does the same with a `Dict` and splats a named tuple (`counts...`).

## Results

### The data in one line

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Studies | 14 | 14 | 14 | 0 | ok |
| Patients | 326 | 326 | 326 | 0 | ok |
| Patients improved | 246 | 246 | 246 | 0 | ok |
| Proportion from the summed counts | 0.754601 | 0.754601 | 0.754601 | 0 | ok |
| Studies in which every patient improved | 2 | 2 | 2 | 0 | ok |
| Harmonic mean of the sample sizes | 12.5875 | 12.5875 | 12.5875 | 3.4e-14 | ok |

Adding up all patients gives 246 of 326, or 0.755. This ignores differences between studies and serves only as a reference.

### Four scales, one normal model

Estimates, standard errors and tau^2 are on the scale of the measure and cannot be compared between measures. The rows
"proportion", "CI" and "prediction interval" are back-transformed and can.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Raw proportion (PR): estimate | 0.796752 | 0.796752 | 0.796752 | 1.1e-16 | ok |
| Raw proportion (PR): standard error | 0.0423373 | 0.0423373 | 0.0423373 | 2.1e-17 | ok |
| Raw proportion (PR): tau^2 | 0.0166498 | 0.0166498 | 0.0166498 | 1.4e-17 | ok |
| Raw proportion (PR): I^2 | 75.2779 | 75.2779 | 75.2779 | 4.3e-14 | ok |
| Raw proportion (PR): proportion | 0.796752 | 0.796752 | 0.796752 | 1.1e-16 | ok |
| Raw proportion (PR): CI lower | 0.713772 | 0.713772 | 0.713772 | 4.4e-16 | ok |
| Raw proportion (PR): CI upper | 0.879732 | 0.879732 | 0.879732 | 1.1e-16 | ok |
| Raw proportion (PR): prediction interval lower | 0.530584 | 0.530584 | 0.530584 | 6.7e-16 | ok |
| Raw proportion (PR): prediction interval upper | 1.06292 | 1.06292 | 1.06292 | 3.1e-15 | ok |
| Logit (PLO): estimate | 1.13891 | 1.13891 | 1.13891 | 3.3e-15 | ok |
| Logit (PLO): standard error | 0.241478 | 0.241478 | 0.241478 | 1.1e-16 | ok |
| Logit (PLO): tau^2 | 0.364588 | 0.364588 | 0.364588 | 2.8e-16 | ok |
| Logit (PLO): I^2 | 56.5596 | 56.5596 | 56.5596 | 2.1e-14 | ok |
| Logit (PLO): proportion | 0.757479 | 0.757479 | 0.757479 | 2.2e-16 | ok |
| Logit (PLO): CI lower | 0.660522 | 0.660522 | 0.660522 | 4.4e-16 | ok |
| Logit (PLO): CI upper | 0.833716 | 0.833716 | 0.833716 | 4.4e-16 | ok |
| Logit (PLO): prediction interval lower | 0.466135 | 0.466135 | 0.466135 | 1.1e-15 | ok |
| Logit (PLO): prediction interval upper | 0.91785 | 0.91785 | 0.91785 | 4.4e-16 | ok |
| Arcsine (PAS): estimate | 1.12363 | 1.12363 | 1.12363 | 0 | ok |
| Arcsine (PAS): standard error | 0.0653464 | 0.0653464 | 0.0653464 | 4.2e-17 | ok |
| Arcsine (PAS): tau^2 | 0.0425728 | 0.0425728 | 0.0425728 | 3.5e-17 | ok |
| Arcsine (PAS): I^2 | 78.9279 | 78.9279 | 78.9279 | 4.3e-14 | ok |
| Arcsine (PAS): proportion | 0.813018 | 0.813018 | 0.813018 | 1.1e-16 | ok |
| Arcsine (PAS): CI lower | 0.70402 | 0.70402 | 0.70402 | 2.2e-16 | ok |
| Arcsine (PAS): CI upper | 0.90159 | 0.90159 | 0.90159 | 2.2e-16 | ok |
| Arcsine (PAS): prediction interval lower | 0.414454 | 0.414454 | 0.414454 | 1.3e-15 | ok |
| Arcsine (PAS): prediction interval upper | 0.999473 | 0.999473 | 0.999473 | 3.3e-16 | ok |
| Freeman-Tukey (PFT): estimate | 1.08468 | 1.08468 | 1.08468 | 8.9e-16 | ok |
| Freeman-Tukey (PFT): standard error | 0.0544051 | 0.0544051 | 0.0544051 | 1.4e-17 | ok |
| Freeman-Tukey (PFT): tau^2 | 0.0257611 | 0.0257611 | 0.0257611 | 2.4e-17 | ok |
| Freeman-Tukey (PFT): I^2 | 69.8868 | 69.8868 | 69.8868 | 0 | ok |
| Freeman-Tukey (PFT): proportion | 0.8029 | 0.8029 | 0.8029 | 4.4e-16 | ok |
| Freeman-Tukey (PFT): CI lower | 0.702206 | 0.702206 | 0.702206 | 1.1e-16 | ok |
| Freeman-Tukey (PFT): CI upper | 0.889347 | 0.889347 | 0.889347 | 7.8e-16 | ok |
| Freeman-Tukey (PFT): prediction interval lower | 0.464631 | 0.464631 | 0.464631 | 1.8e-15 | ok |
| Freeman-Tukey (PFT): prediction interval upper | 0.998942 | 0.998942 | 0.998942 | 5.6e-16 | ok |

| Scale | Pooled proportion (95% CI) | 95% prediction interval |
|---|---|---|
| Raw proportion | 0.797 (0.714 to 0.880) | 0.531 to 1.063 |
| Logit | 0.757 (0.661 to 0.834) | 0.466 to 0.918 |
| Arcsine | 0.813 (0.704 to 0.902) | 0.414 to 0.999 |
| Freeman-Tukey | 0.803 (0.702 to 0.889) | 0.465 to 0.999 |

The pooled proportion runs from 0.76 (logit) to 0.81 (arcsine). The raw scale gives a prediction interval that ends above 1,
which is not a possible proportion. The two arcsine scales stay inside the range but their prediction intervals end almost at 1.

### The correction for the logit

The logit of 10 out of 10 is infinite. By default `escalc` adds 1/2 to the events and to the non-events of the studies
that need it (`add = 1/2`, `to = "only0"`). Two other choices:

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| 1/2 where needed (default): estimate | 1.13891 | 1.13891 | 1.13891 | 3.3e-15 | ok |
| 1/2 where needed (default): standard error | 0.241478 | 0.241478 | 0.241478 | 1.1e-16 | ok |
| 1/2 where needed (default): tau^2 | 0.364588 | 0.364588 | 0.364588 | 2.8e-16 | ok |
| 1/2 where needed (default): I^2 | 56.5596 | 56.5596 | 56.5596 | 2.1e-14 | ok |
| 1/2 where needed (default): proportion | 0.757479 | 0.757479 | 0.757479 | 2.2e-16 | ok |
| 1/2 where needed (default): CI lower | 0.660522 | 0.660522 | 0.660522 | 4.4e-16 | ok |
| 1/2 where needed (default): CI upper | 0.833716 | 0.833716 | 0.833716 | 4.4e-16 | ok |
| 1/2 where needed (default): prediction interval lower | 0.466135 | 0.466135 | 0.466135 | 1.1e-15 | ok |
| 1/2 where needed (default): prediction interval upper | 0.91785 | 0.91785 | 0.91785 | 4.4e-16 | ok |
| 1/2 in every study: estimate | 1.0694 | 1.0694 | 1.0694 | 3.6e-15 | ok |
| 1/2 in every study: standard error | 0.222013 | 0.222013 | 0.222013 | 4.7e-16 | ok |
| 1/2 in every study: tau^2 | 0.305247 | 0.305247 | 0.305247 | 2.8e-16 | ok |
| 1/2 in every study: I^2 | 54.1452 | 54.1452 | 54.1452 | 1.4e-14 | ok |
| 1/2 in every study: proportion | 0.744482 | 0.744482 | 0.744482 | 4.4e-16 | ok |
| 1/2 in every study: CI lower | 0.653455 | 0.653455 | 0.653455 | 1.1e-16 | ok |
| 1/2 in every study: CI upper | 0.81825 | 0.81825 | 0.81825 | 3.3e-16 | ok |
| 1/2 in every study: prediction interval lower | 0.475613 | 0.475613 | 0.475613 | 8.3e-16 | ok |
| 1/2 in every study: prediction interval upper | 0.903473 | 0.903473 | 0.903473 | 2.2e-16 | ok |
| 0.1 where needed: estimate | 1.07004 | 1.07004 | 1.07004 | 1.1e-15 | ok |
| 0.1 where needed: standard error | 0.237171 | 0.237171 | 0.237171 | 2.8e-16 | ok |
| 0.1 where needed: tau^2 | 0.32175 | 0.32175 | 0.32175 | 5.0e-16 | ok |
| 0.1 where needed: I^2 | 52.9992 | 52.9992 | 52.9992 | 3.6e-14 | ok |
| 0.1 where needed: proportion | 0.744605 | 0.744605 | 0.744605 | 6.7e-16 | ok |
| 0.1 where needed: CI lower | 0.646844 | 0.646844 | 0.646844 | 6.7e-16 | ok |
| 0.1 where needed: CI upper | 0.822721 | 0.822721 | 0.822721 | 3.3e-16 | ok |
| 0.1 where needed: prediction interval lower | 0.466307 | 0.466307 | 0.466307 | 8.3e-16 | ok |
| 0.1 where needed: prediction interval upper | 0.906791 | 0.906791 | 0.906791 | 2.2e-16 | ok |

The pooled proportion is 0.757 with the default, 0.744 when 1/2 is added in every study and 0.745 when 0.1 is added where needed.
The differences are modest here, but none of the three numbers has a better claim than the others: the correction is a convention, not an estimate.

### Normal against binomial model

Both models below are fitted by maximum likelihood on the logit scale, so they differ only in the within-study model.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model, ML: estimate | 1.11778 | 1.11778 | 1.11778 | 8.9e-16 | ok |
| Normal model, ML: standard error | 0.228671 | 0.228671 | 0.228671 | 2.8e-16 | ok |
| Normal model, ML: tau^2 | 0.300652 | 0.300652 | 0.300652 | 3.3e-16 | ok |
| Normal model, ML: I^2 | 51.7765 | 51.7765 | 51.7765 | 3.6e-14 | ok |
| Normal model, ML: proportion | 0.753577 | 0.753577 | 0.753577 | 3.3e-16 | ok |
| Normal model, ML: CI lower | 0.661412 | 0.661412 | 0.661412 | 2.2e-16 | ok |
| Normal model, ML: CI upper | 0.827208 | 0.827208 | 0.827208 | 2.2e-16 | ok |
| Normal model, ML: prediction interval lower | 0.488349 | 0.488349 | 0.488349 | 4.4e-16 | ok |
| Normal model, ML: prediction interval upper | 0.90739 | 0.90739 | 0.90739 | 4.4e-16 | ok |
| Binomial model: estimate | 1.3766 | 1.3766 | 1.3766 | 1.7e-09 | ok |
| Binomial model: standard error | 0.288387 | 0.288387 | 0.288387 | 4.5e-09 | ok |
| Binomial model: tau^2 | 0.589331 | 0.589331 | 0.589331 | 8.3e-09 | ok |
| Binomial model: I^2 | 67.7897 | 67.7897 | 67.7897 | 3.1e-07 | ok |
| Binomial model: proportion | 0.798445 | 0.798445 | 0.798445 | 2.7e-10 | ok |
| Binomial model: CI lower | 0.692403 | 0.692403 | 0.692403 | 1.5e-09 | ok |
| Binomial model: CI upper | 0.874553 | 0.874553 | 0.874553 | 1.1e-09 | ok |
| Binomial model: prediction interval lower | 0.442584 | 0.442584 | 0.442584 | 2.8e-09 | ok |
| Binomial model: prediction interval upper | 0.951841 | 0.951841 | 0.951841 | 6.7e-10 | ok |
| Binomial model: log-likelihood | -21.6607 | -21.6607 | -21.6607 | 4.1e-08 | ok |
| Binomial model: Wald heterogeneity statistic | 25.0979 | 25.0979 | 25.0979 | 7.0e-13 | ok |
| Binomial model: Wald heterogeneity p value | 0.0224093 | 0.0224093 | 0.0224093 | 4.5e-15 | ok |
| Binomial model: likelihood ratio heterogeneity statistic | 42.2324 | 42.2324 | 42.2324 | 4.3e-14 | ok |
| Binomial model: likelihood ratio heterogeneity p value | 6.0003e-05 | 6.0003e-05 | 6.0003e-05 | 5.5e-19 | ok |
| Binomial model, Laplace: estimate | 1.37438 | 1.37438 | 1.37438 | 1.7e-09 | ok |
| Binomial model, Laplace: standard error | 0.283361 | 0.283361 | 0.283361 | 3.0e-08 | ok |
| Binomial model, Laplace: tau^2 | 0.572647 | 0.572647 | 0.572647 | 8.2e-09 | ok |
| Binomial model, Laplace: I^2 | 67.1595 | 67.1595 | 67.1595 | 3.1e-07 | ok |
| Binomial model, Laplace: proportion | 0.798087 | 0.798087 | 0.798087 | 2.7e-10 | ok |
| Binomial model, Laplace: CI lower | 0.694025 | 0.694025 | 0.694025 | 1.2e-08 | ok |
| Binomial model, Laplace: CI upper | 0.873222 | 0.873222 | 0.873223 | 6.7e-09 | ok |
| Binomial model, Laplace: prediction interval lower | 0.447849 | 0.447849 | 0.447849 | 6.0e-09 | ok |
| Binomial model, Laplace: prediction interval upper | 0.950646 | 0.950646 | 0.950646 | 1.2e-09 | ok |
| Binomial model, no heterogeneity: estimate | 1.1233 | 1.1233 | 1.1233 | 4.4e-15 | ok |
| Binomial model, no heterogeneity: standard error | 0.128705 | 0.128705 | 0.128705 | 3.6e-16 | ok |
| Binomial model, no heterogeneity: proportion | 0.754601 | 0.754601 | 0.754601 | 3.3e-16 | ok |

- The binomial model gives a pooled proportion of 0.798 (0.692 to 0.875); the normal model on the logit scale gives 0.754 (0.661 to 0.827).
- The binomial model sees about twice the heterogeneity: tau^2 is 0.59 against 0.30. Its prediction interval is wider at both ends (0.44 to 0.95 against 0.49 to 0.91).
- `rma.glmm` reports two heterogeneity tests. The Wald-type test gives 25.1 (p = 0.022) and the likelihood ratio test 42.2 (p = 0.00006). With sparse studies the two can be far apart, as here.
- The default uses adaptive Gauss-Hermite quadrature with 7 points. The Laplace approximation (`nAGQ = 1`) gives almost the same proportion (0.7981 against 0.7984) and a slightly smaller tau^2 (0.573 against 0.589).
- Without heterogeneity (`method = "EE"`) the binomial model returns 0.7546, which is the proportion from the summed counts. This is a useful check that the model does what it says.

### All methods in one figure

R:

```r
# Pooled proportion by method: point estimate, 95% confidence interval (thick) and 95% prediction interval (thin).
# Writes fig_compare_r.png.
library(metafor)

dat <- dat.pritz1997
fit <- function(m) rma(yi, vi, data = escalc(measure = m, xi = xi, ni = ni, data = dat))
row <- function(p) c(pred = p$pred, ci.lb = p$ci.lb, ci.ub = p$ci.ub, pi.lb = p$pi.lb, pi.ub = p$pi.ub)
res <- as.data.frame(rbind(
   "Raw proportion"            = row(predict(fit("PR"))),
   "Logit"                     = row(predict(fit("PLO"), transf = transf.ilogit)),
   "Arcsine"                   = row(predict(fit("PAS"), transf = transf.iarcsin)),
   "Freeman-Tukey"             = row(predict(fit("PFT"), transf = transf.ipft.hm, targs = list(ni = dat$ni))),
   "Binomial model (rma.glmm)" = row(predict(rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat), transf = transf.ilogit))))
rows <- rev(seq_len(nrow(res)))

png("fig_compare_r.png", width = 8, height = 4.5, units = "in", res = 150)
par(mar = c(4.5, 13, 1, 1))
plot(res$pred, rows, xlim = c(0.35, 1.1), ylim = c(-0.8, 5.5), pch = 15, yaxt = "n", ylab = "", xlab = "Pooled proportion improved", bty = "l")
segments(res$pi.lb, rows, res$pi.ub, rows, lwd = 1)
segments(res$ci.lb, rows, res$ci.ub, rows, lwd = 4)
abline(v = 1, lty = "dotted")
axis(2, at = rows, labels = rownames(res), las = 1, tick = FALSE)
legend("bottomleft", lwd = c(4, 1), legend = c("95% confidence interval", "95% prediction interval"), bty = "n")
dev.off()
```

![R: pooled proportion by method](fig_compare_r.png)

Python:

```python
# Pooled proportion by method: point estimate, 95% confidence interval (thick) and 95% prediction interval (thin).
# Writes fig_compare_py.png.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.pritz1997"))
counts = dict(xi=dat["xi"], ni=dat["ni"])

def fit(m):
    es = mf.escalc(m, **counts)
    return mf.rma(es["yi"], es["vi"])

preds = {
    "Raw proportion": mf.predict(fit("PR")),
    "Logit": mf.predict(fit("PLO"), transf=mf.transf_ilogit),
    "Arcsine": mf.predict(fit("PAS"), transf=mf.transf_iarcsin),
    "Freeman-Tukey": mf.predict(fit("PFT"), transf=mf.transf_ipft_hm, targs=dict(ni=dat["ni"].to_numpy())),
    "Binomial model (rma_glmm)": mf.predict(mf.rma_glmm(measure="PLO", **counts), transf=mf.transf_ilogit),
}
res = pd.DataFrame({name: {c: float(getattr(p, c)[0]) for c in ("pred", "ci_lb", "ci_ub", "pi_lb", "pi_ub")}
                    for name, p in preds.items()}).T
rows = range(len(res), 0, -1)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hlines(rows, res["pi_lb"], res["pi_ub"], color="black", linewidth=1, label="95% prediction interval")
ax.hlines(rows, res["ci_lb"], res["ci_ub"], color="black", linewidth=4, label="95% confidence interval")
ax.plot(res["pred"], rows, "s", color="black")
ax.axvline(1, color="black", linestyle=":")
ax.set_yticks(list(rows), res.index)
ax.set_xlim(0.35, 1.1)
ax.set_ylim(-0.8, len(res) + 0.5)
ax.set_xlabel("Pooled proportion improved")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower left", frameon=False)
fig.tight_layout()
fig.savefig("fig_compare_py.png", dpi=150)
```

![Python: pooled proportion by method](fig_compare_py.png)

Julia:

```julia
# Pooled proportion by method: point estimate, 95% confidence interval (thick) and 95% prediction interval (thin).
# Writes fig_compare_jl.png.
using Metafor
using Metadat
using DataFrames
using CairoMakie

dat = DataFrame(Metadat.dat_pritz1997())
counts = (xi = dat.xi, ni = dat.ni)
fit(m) = (es = escalc(m; counts...); rma(es.yi, es.vi))

preds = [
    "Raw proportion" => predict(fit("PR")),
    "Logit" => predict(fit("PLO"); transf = transf_ilogit),
    "Arcsine" => predict(fit("PAS"); transf = transf_iarcsin),
    "Freeman-Tukey" => predict(fit("PFT"); transf = transf_ipft_hm, targs = (ni = dat.ni,)),
    "Binomial model (rma_glmm)" => predict(rma_glmm(; measure = "PLO", counts...); transf = transf_ilogit),
]
res = DataFrame([(method = name, pred = p.pred[1], ci_lb = p.ci_lb[1], ci_ub = p.ci_ub[1], pi_lb = p.pi_lb[1], pi_ub = p.pi_ub[1])
                 for (name, p) in preds])
rows = size(res, 1):-1:1

fig = Figure(size = (800, 450))
ax = Axis(fig[1, 1]; xlabel = "Pooled proportion improved", yticks = (rows, res.method), xgridvisible = false, ygridvisible = false)
rangebars!(ax, rows, res.pi_lb, res.pi_ub; direction = :x, color = :black, linewidth = 1, label = "95% prediction interval")
rangebars!(ax, rows, res.ci_lb, res.ci_ub; direction = :x, color = :black, linewidth = 4, label = "95% confidence interval")
scatter!(ax, res.pred, rows; marker = :rect, color = :black, markersize = 12)
vlines!(ax, 1; color = :black, linestyle = :dot)
xlims!(ax, 0.35, 1.1); ylims!(ax, -0.8, size(res, 1) + 0.5)
hidespines!(ax, :t, :r)
axislegend(ax; position = :lb, framevisible = false)
save(joinpath(@__DIR__, "fig_compare_jl.png"), fig; px_per_unit = 1.5)
```

![Julia: pooled proportion by method](fig_compare_jl.png)

The three figures are drawn with the plotting tools of each language (base graphics, matplotlib, CairoMakie) from the numbers that `predict` returns.

### One call in place of two steps

`rma` also accepts the counts directly (`rma(measure = "PLO", xi = xi, ni = ni)`) and computes the effect sizes itself. The table compares
that call with the two-step route used above.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| PR: estimate from rma(measure = ...) | 0.796752 | 0.796752 | 0.796752 | 1.1e-16 | ok |
| PR: tau^2 from rma(measure = ...) | 0.0166498 | 0.0166498 | 0.0166498 | 1.4e-17 | ok |
| PR: estimate from escalc() then rma() | 0.796752 | 0.796752 | 0.796752 | 1.1e-16 | ok |
| PLO: estimate from rma(measure = ...) | 1.13891 | 1.13891 | 1.13891 | 3.3e-15 | ok |
| PLO: tau^2 from rma(measure = ...) | 0.364588 | 0.364588 | 0.364588 | 2.8e-16 | ok |
| PLO: estimate from escalc() then rma() | 1.13891 | 1.13891 | 1.13891 | 3.3e-15 | ok |
| PAS: estimate from rma(measure = ...) | 1.12363 | 1.09444 | 1.12363 | 2.9e-02 | differs by more than 1e-6 |
| PAS: tau^2 from rma(measure = ...) | 0.0425728 | 0.0247495 | 0.0425728 | 1.8e-02 | differs by more than 1e-6 |
| PAS: estimate from escalc() then rma() | 1.12363 | 1.12363 | 1.12363 | 0 | ok |
| PFT: estimate from rma(measure = ...) | 1.08468 | 1.06842 | 1.08468 | 1.6e-02 | differs by more than 1e-6 |
| PFT: tau^2 from rma(measure = ...) | 0.0257611 | 0.0183172 | 0.0257611 | 7.4e-03 | differs by more than 1e-6 |
| PFT: estimate from escalc() then rma() | 1.08468 | 1.08468 | 1.08468 | 8.9e-16 | ok |

For `"PR"` and `"PLO"` the three languages agree. For `"PAS"` and `"PFT"` the Python one-step call gives a different value; see "Compared with R".

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 116 quantities. 112 of them agree with R to within 1e-6 in both languages. 4 differ by more than 1e-6 in at least one language (Python: 4, Julia: 0); the largest difference is 2.9e-02. The quantities that differ:

| Section | Quantity | Python minus R | Julia minus R |
|---|---|---|---|
| One call in place of two steps | PAS: estimate from rma(measure = ...) | -2.9e-02 | 0.0e+00 |
| One call in place of two steps | PAS: tau^2 from rma(measure = ...) | -1.8e-02 | -3.5e-17 |
| One call in place of two steps | PFT: estimate from rma(measure = ...) | -1.6e-02 | -8.9e-16 |
| One call in place of two steps | PFT: tau^2 from rma(measure = ...) | -7.4e-03 | 2.4e-17 |

What lies behind this:

- **Everything that the page uses agrees.** The two-step fits on all four scales, the three corrections, the back-transformations and the binomial model with its two variations agree with R to 1e-6 or better in Python and in Julia. For `rma.glmm` this is not a given, since Python and Julia do not call lme4; for this model (one arm, logit link) they reach the same optimum.
- **The four rows that differ are one defect in the Python package.** In R, the correction `add = 1/2` is used for the logit but not for the arcsine and Freeman-Tukey measures, which are defined at 0% and 100%. The Python `rma(measure="PAS", ...)` and `rma(measure="PFT", ...)` calls apply the correction all the same, in the two studies in which every patient improved, and so pool slightly different effect sizes (`check_onestep.py` shows which rows change). The Python `escalc` function does not do this and matches R, which is why the snippet above computes the effect sizes with `escalc` first. Passing `add=0` to the one-step call also gives the R value. Julia matches R in both forms.

## How to read it

- **The logit with a correction gives the lowest answer here.** Studies with 100% get a corrected value below 100% and the largest sampling variances of all, so they are pulled down and then down-weighted. More generally, on the logit scale the estimate and its variance are tied together: the closer a study is to 0% or 100%, the larger its variance. This biases the pooled value toward 50%.
- **The arcsine scales avoid the correction but not the approximation.** Their variances depend only on the sample size, which removes the tie between estimate and weight. The price is the back-transformation: for the Freeman-Tukey measure it needs a sample size, and using the harmonic mean (12.6 here) is a convention that can misbehave when the sample sizes differ a lot.
- **The raw scale is the easiest to explain and the easiest to break.** With proportions near 1 the intervals leave the range.
- **The binomial model is the principled choice for small or extreme studies.** It works with the counts, needs no correction and no back-transformation convention, and it does not treat an estimated variance as known. Its answer here (0.80) lies close to those of the arcsine scales and the raw scale and above that of the logit with a correction.
- **Heterogeneity is scale-bound.** I^2 runs from 57% to 79% across the four scales for the same data. Quote it with the scale.
- **Prediction intervals say more than the pooled value.** Under every method, a new study could plausibly show anything from roughly half to nearly all patients improved. The pooled proportion is an average over settings that differ.

## Not yet available

Each point below was tried in the three languages for this page.

- **Python, `rma` called with counts for `"PAS"` or `"PFT"`.** The call runs but applies the 1/2 correction where R does not (see above). Use `escalc` and then `rma`, or pass `add=0`. R and Julia are not affected.
- **Julia, `nrow` with DataFrames.** Metafor and DataFrames both export a function called `nrow`. With both packages loaded, a bare `nrow(dat)` stops with an error about an ambiguous name. Write `size(dat, 1)` or `DataFrames.nrow(dat)`. This does not affect any fit.
- **Python and Julia, the engine behind `rma.glmm`.** lme4 is not used; each package has its own fitting code. For the model on this page the results equal those of R to 1e-6 or better, including the Laplace variant. Models with two arms can differ more; see the page on rare events.

Everything else on this page (`escalc` and `rma` with `"PR"`, `"PLO"`, `"PAS"`, `"PFT"`, `add` and `to`, `predict` with `transf.ilogit`, `transf.iarcsin` and `transf.ipft.hm` with `targs`, `rma.glmm` with `nAGQ` and `method = "EE"`) runs in all three languages.

## Credit

Inspired by the Miller (1978) page (https://www.metafor-project.org/doku.php/analyses:miller1978) and the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) of the metafor project wiki; see the originals for the R version. The code, the figures and the text on this page were written for this project. The data are those in `dat.pritz1997` of the metadat package.
