# Numbers checked against R: Assembling data for a meta-analysis of standardized mean differences

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Assembling data for a meta-analysis of standardized mean differences</p>
```

This page is for readers who want to see how closely the numbers of [Assembling data for a meta-analysis of standardized mean differences](../../notes/assembling-data-smd.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Assembling data for a meta-analysis of standardized mean differences](../../notes/assembling-data-smd.md)

```{raw} html
<p class="count-line" data-n="17" data-big="3.9e-12" data-bad="0"><strong>Values listed on this page: 17</strong> (Python beside R, in the tables below). Largest difference 3.9e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Assembling standardized mean differences from studies that report their results in different ways
library(metafor)

orig <- dat.normand1999                 # 9 studies: n1i, m1i, sd1i (treatment), n2i, m2i, sd2i (control)
dat  <- orig

# Study 2 reports the standard error of each group mean instead of the SD: SD = SE * sqrt(n)
dat$sd1i[2] <- 1.26 * sqrt(dat$n1i[2])
dat$sd2i[2] <- 0.71 * sqrt(dat$n2i[2])

# Study 5 reports only the t statistic of the two-group comparison (pooled variance): d = t * sqrt(1/n1 + 1/n2).
# Writing the study as a mean difference of d with both SDs equal to 1 gives the same standardized difference.
d5 <- -0.89 * sqrt(1 / dat$n1i[5] + 1 / dat$n2i[5])
dat$m1i[5] <- d5;  dat$m2i[5] <- 0
dat$sd1i[5] <- 1;  dat$sd2i[5] <- 1

# Study 7 reports the standard error of the mean difference: pooled SD = SE / sqrt(1/n1 + 1/n2)
sp7 <- 9.77 / sqrt(1 / dat$n1i[7] + 1 / dat$n2i[7])
dat$sd1i[7] <- sp7;  dat$sd2i[7] <- sp7

# Bias-corrected standardized mean difference (Hedges' g) and its sampling variance
dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat)
res <- rma(yi, vi, data = dat, method = "REML", slab = source)
res

# Reference: the same model on the original means and SDs of all nine studies
orig <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = orig)
res_orig <- rma(yi, vi, data = orig, method = "REML")
c(res$beta, res$tau2); c(res_orig$beta, res_orig$tau2)
```

## Python beside R

### Re-expressed studies (standardized mean difference g and variance)

| Re-expressed studies (standardized mean difference g and variance) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Hedges' g, study 2 | -0.347012 | -0.347012 | 4.8e-15 | ok |
| Sampling variance, study 2 | 0.0644638 | 0.0644638 | 2.8e-17 | ok |
| Hedges' g, study 5 | -0.383896 | -0.383896 | 4.4e-16 | ok |
| Sampling variance, study 5 | 0.205432 | 0.205432 | 1.7e-16 | ok |
| Hedges' g, study 7 | 0.271942 | 0.271942 | 3.9e-15 | ok |
| Sampling variance, study 7 | 0.0602667 | 0.0602667 | 6.2e-17 | ok |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled SMD | -0.537011 | -0.537011 | 3.8e-15 | ok |
| Standard error | 0.308665 | 0.308665 | 5.9e-15 | ok |
| CI lower | -1.14198 | -1.14198 | 1.6e-14 | ok |
| CI upper | 0.0679613 | 0.0679613 | 7.6e-15 | ok |
| tau2 | 0.790863 | 0.790863 | 3.0e-14 | ok |
| I2 (percent) | 95.4951 | 95.4951 | 1.7e-13 | ok |
| Q statistic (8 df) | 123.729 | 123.729 | 3.9e-12 | ok |

### Reference: original means and SDs of all nine studies

| Reference: original means and SDs of all nine studies | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled SMD | -0.537108 | -0.537108 | 2.9e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 6.0e-15 | ok |
| tau2 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| I2 (percent) | 95.4949 | 95.4949 | 2.0e-13 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot from R](../../notes/assembling-data-smd_files/forest-r.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 17 quantities. The largest absolute difference from R in any of them is 3.9e-12 (Random-effects model on the assembled data (REML)); no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
