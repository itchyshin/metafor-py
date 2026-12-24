# Numbers checked against R: Pooling single proportions: transformations against a binomial model

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Pooling single proportions: transformations against a binomial model</p>
```

This page is for readers who want to see how closely the numbers of [Pooling single proportions: transformations against a binomial model](../../analyses/proportions-glmm.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Pooling single proportions: transformations against a binomial model](../../analyses/proportions-glmm.md)

```{raw} html
<p class="count-line" data-n="120" data-big="2.9e-02" data-bad="4"><strong>Values listed on this page: 120</strong> (Python beside R, in the tables below). Largest difference 2.9e-02; 4 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### The data in one line

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Studies | 14 | 14 | 0 | ok |
| Patients | 326 | 326 | 0 | ok |
| Patients improved | 246 | 246 | 0 | ok |
| Proportion from the summed counts | 0.754601 | 0.754601 | 0 | ok |
| Studies in which every patient improved | 2 | 2 | 0 | ok |
| Harmonic mean of the sample sizes | 12.5875 | 12.5875 | 3.4e-14 | ok |

### Four scales, one normal model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Raw proportion (PR): estimate | 0.796752 | 0.796752 | 0 | ok |
| Raw proportion (PR): standard error | 0.0423373 | 0.0423373 | 2.1e-17 | ok |
| Raw proportion (PR): tau^2 | 0.0166498 | 0.0166498 | 1.4e-17 | ok |
| Raw proportion (PR): I^2 | 75.2779 | 75.2779 | 4.3e-14 | ok |
| Raw proportion (PR): proportion | 0.796752 | 0.796752 | 0 | ok |
| Raw proportion (PR): CI lower | 0.713772 | 0.713772 | 1.1e-16 | ok |
| Raw proportion (PR): CI upper | 0.879732 | 0.879732 | 0 | ok |
| Raw proportion (PR): prediction interval lower | 0.530584 | 0.530584 | 0 | ok |
| Raw proportion (PR): prediction interval upper | 1.06292 | 1.06292 | 3.1e-15 | ok |
| Logit (PLO): estimate | 1.13891 | 1.13891 | 3.1e-15 | ok |
| Logit (PLO): standard error | 0.241478 | 0.241478 | 1.1e-16 | ok |
| Logit (PLO): tau^2 | 0.364588 | 0.364588 | 2.8e-16 | ok |
| Logit (PLO): I^2 | 56.5596 | 56.5596 | 0 | ok |
| Logit (PLO): proportion | 0.757479 | 0.757479 | 0 | ok |
| Logit (PLO): CI lower | 0.660522 | 0.660522 | 4.4e-16 | ok |
| Logit (PLO): CI upper | 0.833716 | 0.833716 | 4.4e-16 | ok |
| Logit (PLO): prediction interval lower | 0.466135 | 0.466135 | 5.6e-17 | ok |
| Logit (PLO): prediction interval upper | 0.91785 | 0.91785 | 3.3e-16 | ok |
| Arcsine (PAS): estimate | 1.12363 | 1.12363 | 0 | ok |
| Arcsine (PAS): standard error | 0.0653464 | 0.0653464 | 4.2e-17 | ok |
| Arcsine (PAS): tau^2 | 0.0425728 | 0.0425728 | 2.8e-17 | ok |
| Arcsine (PAS): I^2 | 78.9279 | 78.9279 | 4.3e-14 | ok |
| Arcsine (PAS): proportion | 0.813018 | 0.813018 | 1.1e-16 | ok |
| Arcsine (PAS): CI lower | 0.70402 | 0.70402 | 2.2e-16 | ok |
| Arcsine (PAS): CI upper | 0.90159 | 0.90159 | 0 | ok |
| Arcsine (PAS): prediction interval lower | 0.414454 | 0.414454 | 3.9e-16 | ok |
| Arcsine (PAS): prediction interval upper | 0.999473 | 0.999473 | 3.3e-16 | ok |
| Freeman-Tukey (PFT): estimate | 1.08468 | 1.08468 | 8.9e-16 | ok |
| Freeman-Tukey (PFT): standard error | 0.0544051 | 0.0544051 | 1.4e-17 | ok |
| Freeman-Tukey (PFT): tau^2 | 0.0257611 | 0.0257611 | 2.4e-17 | ok |
| Freeman-Tukey (PFT): I^2 | 69.8868 | 69.8868 | 0 | ok |
| Freeman-Tukey (PFT): proportion | 0.8029 | 0.8029 | 4.4e-16 | ok |
| Freeman-Tukey (PFT): CI lower | 0.702206 | 0.702206 | 0 | ok |
| Freeman-Tukey (PFT): CI upper | 0.889347 | 0.889347 | 4.4e-16 | ok |
| Freeman-Tukey (PFT): prediction interval lower | 0.464631 | 0.464631 | 1.7e-16 | ok |
| Freeman-Tukey (PFT): prediction interval upper | 0.998942 | 0.998942 | 4.4e-16 | ok |

### The correction for the logit

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 1/2 where needed (default): estimate | 1.13891 | 1.13891 | 3.1e-15 | ok |
| 1/2 where needed (default): standard error | 0.241478 | 0.241478 | 1.1e-16 | ok |
| 1/2 where needed (default): tau^2 | 0.364588 | 0.364588 | 2.8e-16 | ok |
| 1/2 where needed (default): I^2 | 56.5596 | 56.5596 | 0 | ok |
| 1/2 where needed (default): proportion | 0.757479 | 0.757479 | 0 | ok |
| 1/2 where needed (default): CI lower | 0.660522 | 0.660522 | 4.4e-16 | ok |
| 1/2 where needed (default): CI upper | 0.833716 | 0.833716 | 4.4e-16 | ok |
| 1/2 where needed (default): prediction interval lower | 0.466135 | 0.466135 | 5.6e-17 | ok |
| 1/2 where needed (default): prediction interval upper | 0.91785 | 0.91785 | 3.3e-16 | ok |
| 1/2 in every study: estimate | 1.0694 | 1.0694 | 3.3e-15 | ok |
| 1/2 in every study: standard error | 0.222013 | 0.222013 | 4.7e-16 | ok |
| 1/2 in every study: tau^2 | 0.305247 | 0.305247 | 2.8e-16 | ok |
| 1/2 in every study: I^2 | 54.1452 | 54.1452 | 1.4e-14 | ok |
| 1/2 in every study: proportion | 0.744482 | 0.744482 | 3.3e-16 | ok |
| 1/2 in every study: CI lower | 0.653455 | 0.653455 | 1.1e-16 | ok |
| 1/2 in every study: CI upper | 0.81825 | 0.81825 | 3.3e-16 | ok |
| 1/2 in every study: prediction interval lower | 0.475613 | 0.475613 | 2.2e-16 | ok |
| 1/2 in every study: prediction interval upper | 0.903473 | 0.903473 | 0 | ok |
| 0.1 where needed: estimate | 1.07004 | 1.07004 | 1.1e-15 | ok |
| 0.1 where needed: standard error | 0.237171 | 0.237171 | 2.8e-16 | ok |
| 0.1 where needed: tau^2 | 0.32175 | 0.32175 | 5.0e-16 | ok |
| 0.1 where needed: I^2 | 52.9992 | 52.9992 | 3.6e-14 | ok |
| 0.1 where needed: proportion | 0.744605 | 0.744605 | 6.7e-16 | ok |
| 0.1 where needed: CI lower | 0.646844 | 0.646844 | 4.4e-16 | ok |
| 0.1 where needed: CI upper | 0.822721 | 0.822721 | 2.2e-16 | ok |
| 0.1 where needed: prediction interval lower | 0.466307 | 0.466307 | 1.1e-16 | ok |
| 0.1 where needed: prediction interval upper | 0.906791 | 0.906791 | 0 | ok |

### Normal against binomial model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Normal model, ML: estimate | 1.11778 | 1.11778 | 8.9e-16 | ok |
| Normal model, ML: standard error | 0.228671 | 0.228671 | 2.8e-16 | ok |
| Normal model, ML: tau^2 | 0.300652 | 0.300652 | 3.3e-16 | ok |
| Normal model, ML: I^2 | 51.7765 | 51.7765 | 3.6e-14 | ok |
| Normal model, ML: proportion | 0.753577 | 0.753577 | 3.3e-16 | ok |
| Normal model, ML: CI lower | 0.661412 | 0.661412 | 1.1e-16 | ok |
| Normal model, ML: CI upper | 0.827208 | 0.827208 | 1.1e-16 | ok |
| Normal model, ML: prediction interval lower | 0.488349 | 0.488349 | 4.4e-16 | ok |
| Normal model, ML: prediction interval upper | 0.90739 | 0.90739 | 4.4e-16 | ok |
| Binomial model: estimate | 1.3766 | 1.3766 | 1.7e-09 | ok |
| Binomial model: standard error | 0.288387 | 0.288387 | 4.5e-09 | ok |
| Binomial model: tau^2 | 0.589331 | 0.589331 | 8.3e-09 | ok |
| Binomial model: I^2 | 67.7897 | 67.7897 | 3.1e-07 | ok |
| Binomial model: proportion | 0.798445 | 0.798445 | 2.7e-10 | ok |
| Binomial model: CI lower | 0.692403 | 0.692403 | 1.5e-09 | ok |
| Binomial model: CI upper | 0.874553 | 0.874553 | 1.1e-09 | ok |
| Binomial model: prediction interval lower | 0.442584 | 0.442584 | 2.8e-09 | ok |
| Binomial model: prediction interval upper | 0.951841 | 0.951841 | 6.7e-10 | ok |
| Binomial model: log-likelihood | -21.6607 | -21.6607 | 4.1e-08 | ok |
| Binomial model: Wald heterogeneity statistic | 25.0979 | 25.0979 | 7.0e-13 | ok |
| Binomial model: Wald heterogeneity p value | 0.0224093 | 0.0224093 | 4.5e-15 | ok |
| Binomial model: likelihood ratio heterogeneity statistic | 42.2324 | 42.2324 | 4.3e-14 | ok |
| Binomial model: likelihood ratio heterogeneity p value | 6.0003e-05 | 6.0003e-05 | 5.5e-19 | ok |
| Binomial model, Laplace: estimate | 1.37438 | 1.37438 | 1.7e-09 | ok |
| Binomial model, Laplace: standard error | 0.283361 | 0.283361 | 1.1e-08 | ok |
| Binomial model, Laplace: tau^2 | 0.572647 | 0.572647 | 8.2e-09 | ok |
| Binomial model, Laplace: I^2 | 67.1595 | 67.1595 | 3.1e-07 | ok |
| Binomial model, Laplace: proportion | 0.798087 | 0.798087 | 2.7e-10 | ok |
| Binomial model, Laplace: CI lower | 0.694025 | 0.694025 | 4.1e-09 | ok |
| Binomial model, Laplace: CI upper | 0.873222 | 0.873222 | 2.5e-09 | ok |
| Binomial model, Laplace: prediction interval lower | 0.447849 | 0.447849 | 3.9e-09 | ok |
| Binomial model, Laplace: prediction interval upper | 0.950646 | 0.950646 | 8.9e-10 | ok |
| Binomial model, no heterogeneity: estimate | 1.1233 | 1.1233 | 4.4e-15 | ok |
| Binomial model, no heterogeneity: standard error | 0.128705 | 0.128705 | 3.6e-16 | ok |
| Binomial model, no heterogeneity: proportion | 0.754601 | 0.754601 | 2.2e-16 | ok |

### One call in place of two steps

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| PR: estimate from rma(measure = ...) | 0.796752 | 0.796752 | 0 | ok |
| PR: tau^2 from rma(measure = ...) | 0.0166498 | 0.0166498 | 1.4e-17 | ok |
| PR: estimate from escalc() then rma() | 0.796752 | 0.796752 | 0 | ok |
| PLO: estimate from rma(measure = ...) | 1.13891 | 1.13891 | 3.1e-15 | ok |
| PLO: tau^2 from rma(measure = ...) | 0.364588 | 0.364588 | 2.8e-16 | ok |
| PLO: estimate from escalc() then rma() | 1.13891 | 1.13891 | 3.1e-15 | ok |
| PAS: estimate from rma(measure = ...) | 1.09444 | 1.12363 | 2.9e-02 | DIFFERENCE over 1e-6 |
| PAS: tau^2 from rma(measure = ...) | 0.0247495 | 0.0425728 | 1.8e-02 | DIFFERENCE over 1e-6 |
| PAS: estimate from escalc() then rma() | 1.12363 | 1.12363 | 0 | ok |
| PFT: estimate from rma(measure = ...) | 1.06842 | 1.08468 | 1.6e-02 | DIFFERENCE over 1e-6 |
| PFT: tau^2 from rma(measure = ...) | 0.0183172 | 0.0257611 | 7.4e-03 | DIFFERENCE over 1e-6 |
| PFT: estimate from escalc() then rma() | 1.08468 | 1.08468 | 8.9e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R: pooled proportion by method](../../analyses/proportions-glmm_files/fig_compare_r.png)

## Summary of the check

*About the counts.* The tables on this page list 120 values. The text below may count saved quantities that are not all listed in a table (it names 116), so its numbers can differ from the 120 listed here.

The tables set the R 5.3-4 value beside the Python value for 116 quantities. 112 of them agree with R to within 1e-6. 4 differ by more than 1e-6; the largest difference is 2.9e-02. The quantities that differ:

| Section | Quantity | Python minus R |
|---|---|---|
| One call in place of two steps | PAS: estimate from rma(measure = ...) | -2.9e-02 |
| One call in place of two steps | PAS: tau^2 from rma(measure = ...) | -1.8e-02 |
| One call in place of two steps | PFT: estimate from rma(measure = ...) | -1.6e-02 |
| One call in place of two steps | PFT: tau^2 from rma(measure = ...) | -7.4e-03 |

What lies behind this:

- **Everything that the page uses agrees.** The two-step fits on all four scales, the three corrections, the back-transformations and the binomial model with its two variations agree with R to 1e-6 or better in Python. For `rma.glmm` this is not a given, since Python does not call lme4; for this model (one arm, logit link) it reaches the same optimum.
- **The four rows that differ are one defect in the Python package.** In R, the correction `add = 1/2` is used for the logit but not for the arcsine and Freeman-Tukey measures, which are defined at 0% and 100%. The Python `rma(measure="PAS", ...)` and `rma(measure="PFT", ...)` calls apply the correction all the same, in the two studies in which every patient improved, and so pool slightly different effect sizes (`check_onestep.py` shows which rows change). The Python `escalc` function does not do this and matches R, which is why the snippet above computes the effect sizes with `escalc` first. Passing `add=0` to the one-step call also gives the R value.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
