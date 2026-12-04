# Numbers checked against R: Rare events: Mantel-Haenszel, Peto and exact models compared

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Rare events: Mantel-Haenszel, Peto and exact models compared</p>
```

This page is for readers who want to see how closely the numbers of [Rare events: Mantel-Haenszel, Peto and exact models compared](../../analyses/rare-events-nissen2007.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Rare events: Mantel-Haenszel, Peto and exact models compared](../../analyses/rare-events-nissen2007.md)

```{raw} html
<p class="count-line" data-n="153" data-big="1.0e+00" data-bad="9"><strong>Values listed on this page: 153</strong> (Python beside R, in the tables below). Largest difference 1.0e+00; 9 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Rare events: inverse-variance pooling with corrections, Mantel-Haenszel, Peto and exact models
library(metafor)

dat <- dat.nissen2007   # 42 trials of rosiglitazone against a comparator
mi <- data.frame(ai = dat$treat.infarction, n1i = dat$treat.total,   # myocardial infarctions and patients, rosiglitazone
                 ci = dat$cont.infarction,  n2i = dat$cont.total)    # the same in the comparator arm

# How sparse are the tables?
both_zero <- mi$ai == 0 & mi$ci == 0
one_zero  <- xor(mi$ai == 0, mi$ci == 0)
c(trials = nrow(mi), both_zero = sum(both_zero), one_zero = sum(one_zero), events = sum(mi$ai + mi$ci))

# 1. Inverse-variance pooling of log odds ratios: the answer depends on the continuity correction
es_none    <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, add = 0)          # no correction
es_default <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                   # 1/2 where a cell is zero
es_drop00  <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, drop00 = TRUE)    # and no-event trials set aside
es_all     <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, to = "all")       # 1/2 in every trial
iv_none    <- rma(yi, vi, data = es_none,    method = "EE")
iv_default <- rma(yi, vi, data = es_default, method = "EE")
iv_drop00  <- rma(yi, vi, data = es_drop00,  method = "EE")
iv_all     <- rma(yi, vi, data = es_all,     method = "EE")
iv_re      <- rma(yi, vi, data = es_drop00,  method = "REML")   # random-effects version

# 2. Methods that work from the counts and need no correction for the pooled odds ratio
mh    <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                    # Mantel-Haenszel odds ratio
peto  <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                  # Peto's one-step odds ratio
mh_rd <- rma.mh(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)    # risk difference: no-event trials count

# 3. Exact within-trial likelihoods
um_fs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "UM.FS")   # fixed trial intercepts
um_rs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "UM.RS")   # random trial intercepts
cm_al <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "CM.AL")   # conditional, approximate
cm_el <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "CM.EL",   # conditional, exact,
                  method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))                        # without heterogeneity

fits <- list(iv_none = iv_none, iv_default = iv_default, iv_drop00 = iv_drop00, iv_all = iv_all, iv_re = iv_re,
             mh = mh, peto = peto, um_fs = um_fs, um_rs = um_rs, cm_al = cm_al, cm_el = cm_el)
tab <- data.frame(k = sapply(fits, function(f) f$k), or = sapply(fits, function(f) exp(coef(f))),
                  lb = sapply(fits, function(f) exp(f$ci.lb)), ub = sapply(fits, function(f) exp(f$ci.ub)),
                  pval = sapply(fits, function(f) f$pval))
print(round(tab, 3))

# 4. The second outcome, death from cardiovascular causes, with four of the methods
cv <- data.frame(ai = dat$treat.death, n1i = dat$treat.total, ci = dat$cont.death, n2i = dat$cont.total)
cv_iv   <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv, method = "EE", drop00 = TRUE)
cv_mh   <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv)
cv_peto <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv)
cv_el   <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv, model = "CM.EL",
                    method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))
predict(cv_peto, transf = exp)
```

## Python beside R

### The data

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trials | 42 | 42 | 0 | ok |
| Patients, rosiglitazone | 15556 | 15556 | 0 | ok |
| Patients, comparator | 12277 | 12277 | 0 | ok |
| Infarctions, rosiglitazone | 86 | 86 | 0 | ok |
| Infarctions, comparator | 72 | 72 | 0 | ok |
| Trials without an infarction in either arm | 4 | 4 | 0 | ok |
| Trials with a zero in one arm only | 26 | 26 | 0 | ok |
| Trials with a finite log odds ratio, no correction | 12 | 12 | 0 | ok |
| Trials with a finite log odds ratio, default correction | 42 | 42 | 0 | ok |
| Trials with a finite log odds ratio, drop00 | 38 | 38 | 0 | ok |
| Cardiovascular deaths, rosiglitazone | 39 | 39 | 0 | ok |
| Cardiovascular deaths, comparator | 22 | 22 | 0 | ok |
| Trials without a cardiovascular death in either arm | 19 | 19 | 0 | ok |

### Inverse-variance pooling: four corrections, four answers

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| No correction: trials used | 12 | 12 | 0 | ok |
| No correction: log odds ratio | 0.251733 | 0.251733 | 3.3e-16 | ok |
| No correction: standard error | 0.184995 | 0.184995 | 5.6e-17 | ok |
| No correction: odds ratio | 1.28625 | 1.28625 | 2.0e-15 | ok |
| No correction: CI lower | 0.895072 | 0.895072 | 2.2e-16 | ok |
| No correction: CI upper | 1.84839 | 1.84839 | 2.2e-15 | ok |
| No correction: p value | 0.173591 | 0.173591 | 4.7e-16 | ok |
| 1/2 where a cell is zero: trials used | 42 | 42 | 0 | ok |
| 1/2 where a cell is zero: log odds ratio | 0.231705 | 0.231705 | 2.8e-17 | ok |
| 1/2 where a cell is zero: standard error | 0.157875 | 0.157875 | 3.9e-16 | ok |
| 1/2 where a cell is zero: odds ratio | 1.26075 | 1.26075 | 3.8e-15 | ok |
| 1/2 where a cell is zero: CI lower | 0.925219 | 0.925219 | 5.6e-16 | ok |
| 1/2 where a cell is zero: CI upper | 1.71796 | 1.71796 | 2.0e-15 | ok |
| 1/2 where a cell is zero: p value | 0.142201 | 0.142201 | 2.8e-17 | ok |
| 1/2 where a cell is zero, no-event trials dropped: trials used | 38 | 38 | 0 | ok |
| 1/2 where a cell is zero, no-event trials dropped: log odds ratio | 0.251215 | 0.251215 | 2.8e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: standard error | 0.159873 | 0.159873 | 3.6e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: odds ratio | 1.28559 | 1.28559 | 4.4e-15 | ok |
| 1/2 where a cell is zero, no-event trials dropped: CI lower | 0.93976 | 0.93976 | 2.2e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: CI upper | 1.75868 | 1.75868 | 6.7e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: p value | 0.116104 | 0.116104 | 2.9e-16 | ok |
| 1/2 in every trial: trials used | 42 | 42 | 0 | ok |
| 1/2 in every trial: log odds ratio | 0.200876 | 0.200876 | 2.8e-16 | ok |
| 1/2 in every trial: standard error | 0.152015 | 0.152015 | 4.2e-16 | ok |
| 1/2 in every trial: odds ratio | 1.22247 | 1.22247 | 2.4e-15 | ok |
| 1/2 in every trial: CI lower | 0.907494 | 0.907494 | 0 | ok |
| 1/2 in every trial: CI upper | 1.64678 | 1.64678 | 2.0e-15 | ok |
| 1/2 in every trial: p value | 0.186362 | 0.186362 | 3.1e-16 | ok |
| Random-effects, no-event trials dropped: trials used | 38 | 38 | 0 | ok |
| Random-effects, no-event trials dropped: log odds ratio | 0.251215 | 0.251215 | 2.8e-16 | ok |
| Random-effects, no-event trials dropped: standard error | 0.159873 | 0.159873 | 3.6e-16 | ok |
| Random-effects, no-event trials dropped: odds ratio | 1.28559 | 1.28559 | 4.4e-15 | ok |
| Random-effects, no-event trials dropped: CI lower | 0.93976 | 0.93976 | 2.2e-16 | ok |
| Random-effects, no-event trials dropped: CI upper | 1.75868 | 1.75868 | 6.7e-16 | ok |
| Random-effects, no-event trials dropped: p value | 0.116104 | 0.116104 | 2.9e-16 | ok |
| Random-effects, no-event trials dropped: tau^2 | 0 | 0 | 0 | ok |

### Mantel-Haenszel and Peto

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mantel-Haenszel: trials used | 42 | 42 | 0 | ok |
| Mantel-Haenszel: log odds ratio | 0.355517 | 0.355517 | 2.8e-16 | ok |
| Mantel-Haenszel: standard error | 0.166621 | 0.166621 | 3.1e-16 | ok |
| Mantel-Haenszel: odds ratio | 1.42692 | 1.42692 | 3.8e-15 | ok |
| Mantel-Haenszel: CI lower | 1.02937 | 1.02937 | 3.1e-15 | ok |
| Mantel-Haenszel: CI upper | 1.978 | 1.978 | 4.4e-16 | ok |
| Mantel-Haenszel: p value | 0.0328683 | 0.0328683 | 5.6e-17 | ok |
| Peto: trials used | 42 | 42 | 0 | ok |
| Peto: log odds ratio | 0.356489 | 0.356489 | 3.9e-16 | ok |
| Peto: standard error | 0.16634 | 0.16634 | 2.8e-16 | ok |
| Peto: odds ratio | 1.42831 | 1.42831 | 2.2e-16 | ok |
| Peto: CI lower | 1.03094 | 1.03094 | 3.1e-15 | ok |
| Peto: CI upper | 1.97884 | 1.97884 | 2.9e-15 | ok |
| Peto: p value | 0.032102 | 0.032102 | 5.6e-17 | ok |
| Mantel-Haenszel: Cochran-Mantel-Haenszel statistic | 4.24347 | 4.24347 | 4.4e-15 | ok |
| Mantel-Haenszel: its p value | 0.0394015 | 0.0394015 | 8.3e-17 | ok |
| Mantel-Haenszel: Tarone heterogeneity statistic | 32.2588 | 32.2588 | 2.1e-14 | ok |
| Mantel-Haenszel: its p value (Tarone) | 0.690819 | 0.690819 | 2.2e-16 | ok |
| Peto: heterogeneity statistic | 29.3607 | 29.3607 | 1.8e-14 | ok |
| Peto: heterogeneity p value | 0.810237 | 0.810237 | 1.1e-16 | ok |
| Risk difference (Mantel-Haenszel): trials used | 42 | 42 | 0 | ok |
| Risk difference (Mantel-Haenszel): estimate | 0.00204422 | 0.00204422 | 4.8e-18 | ok |
| Risk difference (Mantel-Haenszel): standard error | 0.000951828 | 0.000951828 | 2.2e-19 | ok |
| Risk difference (Mantel-Haenszel): CI lower | 0.000178672 | 0.000178672 | 4.3e-19 | ok |
| Risk difference (Mantel-Haenszel): CI upper | 0.00390977 | 0.00390977 | 1.7e-18 | ok |
| Risk difference (Mantel-Haenszel): p value | 0.0317393 | 0.0317393 | 2.1e-17 | ok |

### Exact likelihood models

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| UM.FS: trials used | 38 | 38 | 0 | ok |
| UM.FS: log odds ratio | 0.35535 | 0.35535 | 1.0e-15 | ok |
| UM.FS: standard error | 0.166372 | 0.166372 | 1.7e-16 | ok |
| UM.FS: odds ratio | 1.42668 | 1.42668 | 6.7e-16 | ok |
| UM.FS: CI lower | 1.0297 | 1.0297 | 6.0e-15 | ok |
| UM.FS: CI upper | 1.97671 | 1.97671 | 2.4e-15 | ok |
| UM.FS: p value | 0.0326894 | 0.0326894 | 5.3e-16 | ok |
| UM.FS: tau^2 | 0 | 0 | 0 | ok |
| UM.FS: log-likelihood | -80.4035 | -80.4035 | 1.6e-10 | ok |
| UM.RS: trials used | 38 | 38 | 0 | ok |
| UM.RS: log odds ratio | 0.296203 | 0.296203 | 2.6e-10 | ok |
| UM.RS: standard error | 0.168362 | 0.168362 | 3.5e-12 | ok |
| UM.RS: odds ratio | 1.34474 | 1.34474 | 3.5e-10 | ok |
| UM.RS: CI lower | 0.966784 | 0.966784 | 2.6e-10 | ok |
| UM.RS: CI upper | 1.87046 | 1.87046 | 4.7e-10 | ok |
| UM.RS: p value | 0.0785225 | 0.0785225 | 2.7e-10 | ok |
| UM.RS: tau^2 | 0 | 0 | 0 | ok |
| UM.RS: log-likelihood | -109.662 | -109.662 | 2.8e-13 | ok |
| CM.AL: trials used | 38 | 38 | 0 | ok |
| CM.AL: log odds ratio | 0.351047 | 0.351047 | 0 | ok |
| CM.AL: standard error | 0.165315 | 0.165315 | 1.9e-16 | ok |
| CM.AL: odds ratio | 1.42055 | 1.42055 | 8.9e-16 | ok |
| CM.AL: CI lower | 1.0274 | 1.0274 | 3.8e-15 | ok |
| CM.AL: CI upper | 1.96415 | 1.96415 | 4.7e-15 | ok |
| CM.AL: p value | 0.033712 | 0.033712 | 3.5e-17 | ok |
| CM.AL: tau^2 | 0 | 0 | 0 | ok |
| CM.AL: log-likelihood | -32.1137 | -32.1137 | 3.6e-14 | ok |
| CM.EL, no heterogeneity: trials used | 38 | 38 | 0 | ok |
| CM.EL, no heterogeneity: log odds ratio | 0.35484 | 0.354841 | 7.0e-07 | ok |
| CM.EL, no heterogeneity: standard error | 0.166261 | 0.166245 | 1.6e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: odds ratio | 1.42595 | 1.42595 | 1.0e-06 | ok |
| CM.EL, no heterogeneity: CI lower | 1.0294 | 1.02943 | 3.4e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: CI upper | 1.97527 | 1.97521 | 6.2e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: p value | 0.0328236 | 0.0328062 | 1.7e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: tau^2 | 0 | 0 | 0 | ok |
| CM.EL, no heterogeneity: log-likelihood | -32.0778 | -32.0778 | 5.5e-12 | ok |

### The second outcome: cardiovascular death

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: trials used | 23 | 23 | 0 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: log odds ratio | 0.268648 | 0.268648 | 5.6e-17 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: standard error | 0.247796 | 0.247796 | 3.1e-16 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: odds ratio | 1.30819 | 1.30819 | 2.9e-15 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI lower | 0.804911 | 0.804911 | 2.2e-16 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI upper | 2.12616 | 2.12616 | 2.2e-15 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: p value | 0.278299 | 0.278299 | 1.1e-16 | ok |
| Mantel-Haenszel: trials used | 42 | 42 | 0 | ok |
| Mantel-Haenszel: log odds ratio | 0.529404 | 0.529404 | 3.3e-16 | ok |
| Mantel-Haenszel: standard error | 0.278358 | 0.278358 | 1.1e-16 | ok |
| Mantel-Haenszel: odds ratio | 1.69792 | 1.69792 | 1.6e-15 | ok |
| Mantel-Haenszel: CI lower | 0.983963 | 0.983963 | 1.1e-16 | ok |
| Mantel-Haenszel: CI upper | 2.92992 | 2.92992 | 4.4e-15 | ok |
| Mantel-Haenszel: p value | 0.0571865 | 0.0571865 | 2.1e-17 | ok |
| Peto: trials used | 42 | 42 | 0 | ok |
| Peto: log odds ratio | 0.494705 | 0.494705 | 1.7e-16 | ok |
| Peto: standard error | 0.262667 | 0.262667 | 2.2e-16 | ok |
| Peto: odds ratio | 1.64001 | 1.64001 | 1.8e-15 | ok |
| Peto: CI lower | 0.980088 | 0.980088 | 3.3e-16 | ok |
| Peto: CI upper | 2.74429 | 2.74429 | 4.4e-15 | ok |
| Peto: p value | 0.0596471 | 0.0596471 | 3.5e-17 | ok |
| CM.EL, no heterogeneity: trials used | 23 | 23 | 0 | ok |
| CM.EL, no heterogeneity: log odds ratio | 0.508467 | 0.508467 | 5.0e-07 | ok |
| CM.EL, no heterogeneity: standard error | 0.272547 | 0.272568 | 2.0e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: odds ratio | 1.66274 | 1.66274 | 8.3e-07 | ok |
| CM.EL, no heterogeneity: CI lower | 0.974612 | 0.974573 | 3.9e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: CI upper | 2.83672 | 2.83684 | 1.1e-04 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: p value | 0.0620959 | 0.0621157 | 2.0e-05 | DIFFERENCE over 1e-6 |
| CM.EL, no heterogeneity: tau^2 | 0 | 0 | 0 | ok |
| CM.EL, no heterogeneity: log-likelihood | -14.7348 | -14.7348 | 1.9e-12 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R: pooled odds ratio by method](../../analyses/rare-events-nissen2007_files/fig_methods_r.png)

## Summary of the check

*About the counts.* The tables on this page list 153 values. The text below may count saved quantities that are not all listed in a table (it names 143), so its numbers can differ from the 153 listed here.

The tables set the R 5.3-4 value beside the Python value for 143 quantities. 133 of them agree with R to within 1e-6. 10 differ by more than 1e-6 (the odds ratio for infarction only just, by 1.0e-06); the largest difference is 1.0e+00. The quantities that differ:

| Section | Quantity | Python minus R |
|---|---|---|
| Exact likelihood models | CM.EL, no heterogeneity: standard error | 1.6e-05 |
| Exact likelihood models | CM.EL, no heterogeneity: odds ratio | -1.0e-06 |
| Exact likelihood models | CM.EL, no heterogeneity: CI lower | -3.4e-05 |
| Exact likelihood models | CM.EL, no heterogeneity: CI upper | 6.2e-05 |
| Exact likelihood models | CM.EL, no heterogeneity: p value | 1.7e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: standard error | -2.0e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: CI lower | 3.9e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: CI upper | -1.1e-04 |
| Cardiovascular death | CM.EL, no heterogeneity: p value | -2.0e-05 |
| CM.EL with heterogeneity | Default optimizer stops with an error (1 = yes) | -1.0e+00 |

What lies behind this:

- **Closed-form methods agree.** `escalc` with `add`, `to` and `drop00`, the inverse-variance fits, `rma.mh` (odds ratio and risk difference, with the Cochran-Mantel-Haenszel and Tarone statistics) and `rma.peto` agree with R to 1e-6 or better in Python.
- **`UM.FS`, `UM.RS` and `CM.AL` agree** with R to 1e-6 or better for these data, although Python does not use lme4.
- **`CM.EL` without heterogeneity: the estimate agrees to about 1e-6, the standard error does not agree as closely.** The standard error differs from R by 1.6e-05 for infarction. For this model the answer can be worked out without numerical derivatives: the score is the sum of observed minus expected treated-arm counts under the noncentral hypergeometric distribution, and the information is the sum of its variances. `check_cmel_se.py` does this with numpy and scipy only:

| Outcome | Quantity | Analytic value | Python minus analytic | R minus analytic |
|---|---|---|---|---|
| Myocardial infarction | log odds ratio | 0.3548399831 | -1.3e-14 | 7.0e-07 |
| Myocardial infarction | standard error | 0.1662610527 | 3.2e-14 | -1.6e-05 |
| Cardiovascular death | log odds ratio | 0.5084670604 | -2.7e-14 | -5.0e-07 |
| Cardiovascular death | standard error | 0.2725472904 | 1.1e-14 | 2.0e-05 |

  Python reproduces the analytic values. R finds the estimate to about 7e-7 and its standard error differs from the analytic value by about 2e-5. R obtains the standard error from a numerically differentiated Hessian, which is a plausible source of such a difference, but I did not test that attribution. For R there is a second possible source: the fit here uses the non-default density setting described above, and the estimate itself is off by 7e-7, which could come from that density or from the optimizer tolerance. So the statement that R is slightly off is established only for R under this setting. The confidence limits and p values inherit these differences. None of them is visible at the precision at which results are reported.
- **`CM.EL` with heterogeneity behaves differently in R and Python.** The maximum likelihood estimate of tau^2 is zero, on the edge of the parameter space, and the optimizers react to that in different ways. `check_cmel_re.R` and `.py` try four optimizers each (`control = list(optimizer = "optim", optmethod = ...)`; in R always with the density setting described above):

| Optimizer | Python | R |
|---|---|---|
| nlminb (default) | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1). |
| Nelder-Mead | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | estimate 0.35481390 se 0.16624944 tau2 3.1e-05 logLik -32.078202 |
| BFGS | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | estimate 0.35483998 se 0.16616864 tau2 5.85e-05 logLik -32.078465 |
| L-BFGS-B | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model (set 'verbose=TRUE' to obtain further details). |

  The rows "stops with an error" in the tables record the first two lines of this as 1 or 0, and they differ between R and Python for that reason. Where a fit is returned, the log odds ratio and its standard error equal those of the model without heterogeneity to about 4 decimals and tau^2 is zero for practical purposes. Two things do not line up, and I did not trace the cause of either: Python returns the same numbers whichever optimizer is requested, and the log-likelihood that Python reports for this fit (-32.078 in R, see the table for Python) differs from R by about 13, while for the model without heterogeneity R and Python report the same log-likelihood. For these data, use `method = "EE"` with `CM.EL`, or `CM.AL`.

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Default optimizer stops with an error (1 = yes) | 0 | 1 | 1.0e+00 | DIFFERENCE over 1e-6 |
| Nelder-Mead stops with an error (1 = yes) | 0 | 0 | 0 | ok |
| First fit that runs: log odds ratio | 0.35484 | 0.354814 | | not compared |
| First fit that runs: standard error | 0.166261 | 0.166249 | | not compared |
| First fit that runs: tau^2 | 1.0555e-06 | 3.09751e-05 | | not compared |
| First fit that runs: log-likelihood | -18.878 | -32.0782 | | not compared |

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
