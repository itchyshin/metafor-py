# Numbers checked against R: Equal-effects or random-effects? Standardised mean differences in nine trials

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Equal-effects or random-effects? Standardised mean differences in nine trials</p>
```

This page is for readers who want to see how closely the numbers of [Equal-effects or random-effects? Standardised mean differences in nine trials](../../analyses/p2-ee-vs-re-smd.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Equal-effects or random-effects? Standardised mean differences in nine trials](../../analyses/p2-ee-vs-re-smd.md)

```{raw} html
<p class="count-line" data-n="28" data-big="3.1e-12" data-bad="0"><strong>Values listed on this page: 28</strong> (Python beside R, in the tables below). Largest difference 3.1e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee <- rma(yi, vi, data = dat, method = "EE")      # equal-effects model
re <- rma(yi, vi, data = dat, method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct <- function(v) 100 * (1 / v) / sum(1 / v)
w_ee <- wpct(dat$vi)
w_re <- wpct(dat$vi + re$tau2)

pr <- predict(re)

cat("ee estimate", ee$beta, "\n")
cat("ee se", ee$se, "\n")
cat("ee QE", ee$QE, "\n")
cat("re estimate", re$beta, "\n")
cat("re se", re$se, "\n")
cat("re tau2", re$tau2, "\n")
cat("re I2", re$I2, "\n")
cat("weights ee_min", min(w_ee), "\n")
cat("weights ee_max", max(w_ee), "\n")
cat("weights re_min", min(w_re), "\n")
cat("weights re_max", max(w_re), "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
```

## Python beside R

| Model results | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Equal-effects: estimate | -0.410611 | -0.410611 | 1.0e-14 | ok |
| Equal-effects: standard error | 0.0616028 | 0.0616028 | 1.4e-17 | ok |
| Equal-effects: z value | -6.66547 | -6.66547 | 1.6e-13 | ok |
| Equal-effects: p value | 2.63816e-11 | 2.63816e-11 | 3.0e-23 | ok |
| Equal-effects: CI lower | -0.531351 | -0.531351 | 1.0e-14 | ok |
| Equal-effects: CI upper | -0.289872 | -0.289872 | 1.1e-14 | ok |
| Equal-effects: tau^2 | 0 | 0 | 0 | ok |
| Equal-effects: I^2 (%) | 93.5343 | 93.5343 | 2.1e-13 | ok |
| Equal-effects: H^2 | 15.4662 | 15.4662 | 4.6e-13 | ok |
| Equal-effects: Q (df = 8) | 123.729 | 123.729 | 3.1e-12 | ok |
| Equal-effects: p value of Q | 5.62251e-23 | 5.62251e-23 | 9.3e-35 | ok |
| Random-effects (REML): estimate | -0.537108 | -0.537108 | 2.9e-15 | ok |
| Random-effects (REML): standard error | 0.308661 | 0.308661 | 6.0e-15 | ok |
| Random-effects (REML): z value | -1.74012 | -1.74012 | 2.3e-14 | ok |
| Random-effects (REML): p value | 0.0818378 | 0.0818378 | 3.8e-15 | ok |
| Random-effects (REML): CI lower | -1.14207 | -1.14207 | 1.8e-14 | ok |
| Random-effects (REML): CI upper | 0.0678571 | 0.0678571 | 7.6e-15 | ok |
| Random-effects (REML): tau^2 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| Random-effects (REML): I^2 (%) | 95.4949 | 95.4949 | 2.0e-13 | ok |
| Random-effects (REML): H^2 | 22.1972 | 22.1972 | 8.4e-13 | ok |
| Random-effects (REML): Q (df = 8) | 123.729 | 123.729 | 3.1e-12 | ok |
| Random-effects (REML): p value of Q | 5.62251e-23 | 5.62251e-23 | 9.3e-35 | ok |

| Weights and prediction interval | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Equal-effects: smallest weight (%) | 1.84727 | 1.84727 | 1.3e-15 | ok |
| Equal-effects: largest weight (%) | 29.047 | 29.047 | 5.3e-14 | ok |
| Random-effects: smallest weight (%) | 9.5628 | 9.5628 | 4.4e-14 | ok |
| Random-effects: largest weight (%) | 11.8511 | 11.8511 | 2.1e-14 | ok |
| Random-effects: prediction interval lower | -2.38209 | -2.38209 | 3.7e-14 | ok |
| Random-effects: prediction interval upper | 1.30788 | 1.30788 | 3.5e-14 | ok |

## Summary of the check

All 41 numbers saved for this page agree between R and Python; the largest absolute difference from R is 3.1e-12. No value differs by more than 1e-6. Quantities that do not exist for the equal-effects model (R^2, the standard error of tau^2) are `NA` in R and are also missing in Python.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
