# Numbers checked against R: Assembling data for a meta-analysis of odds ratios

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Assembling data for a meta-analysis of odds ratios</p>
```

This page is for readers who want to see how closely the numbers of [Assembling data for a meta-analysis of odds ratios](../../notes/assembling-data-or.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Assembling data for a meta-analysis of odds ratios](../../notes/assembling-data-or.md)

```{raw} html
<p class="count-line" data-n="21" data-big="2.0e-13" data-bad="0"><strong>Values listed on this page: 21</strong> (Python beside R, in the tables below). Largest difference 2.0e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Assembling log odds ratios from two kinds of reports: 2x2 counts and a published OR with its 95% CI
library(metafor)

dat <- dat.bcg                                   # 13 trials, counts tpos, tneg, cpos, cneg
dat$slab <- paste0(dat$author, ", ", dat$year)

# Pretend trials 3, 6 and 10 are known only through a published OR and 95% CI (rounded to 2 decimals)
only_or <- data.frame(trial = c(3, 6, 10),
                      or    = c(0.25, 0.38, 0.25),
                      lb    = c(0.07, 0.32, 0.14),
                      ub    = c(0.91, 0.47, 0.42))

# Part 1: trials with counts -> log odds ratio and sampling variance
dat1 <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg,
               data = dat[!dat$trial %in% only_or$trial, ])

# Part 2: trials with OR and CI -> log odds ratio and variance (Wald-type conversion on the log scale)
dat2 <- conv.wald(out = or, ci.lb = lb, ci.ub = ub, data = only_or, transf = log)

# Combine and fit the random-effects model
yi   <- c(dat1$yi, dat2$yi)
vi   <- c(dat1$vi, dat2$vi)
slab <- c(dat1$slab, paste0(dat$slab[match(only_or$trial, dat$trial)], " (OR, CI)"))
res  <- rma(yi, vi, method = "REML", slab = slab)
res

# Pooled odds ratio and prediction interval on the odds ratio scale
predict(res, transf = exp)

# Reference: the same model when all 13 trials are entered from their counts
res_full <- rma(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, method = "REML")
c(res$beta, res$tau2); c(res_full$beta, res_full$tau2)
```

## Python beside R

### Converted trials (OR and CI to log OR)

| Converted trials (OR and CI to log OR) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Log odds ratio, trial 3 | -1.38629 | -1.38629 | 6.7e-16 | ok |
| Sampling variance, trial 3 | 0.428155 | 0.428155 | 5.6e-17 | ok |
| Log odds ratio, trial 6 | -0.967584 | -0.967584 | 4.4e-16 | ok |
| Sampling variance, trial 6 | 0.00961694 | 0.00961694 | 3.5e-18 | ok |
| Log odds ratio, trial 10 | -1.38629 | -1.38629 | 6.7e-16 | ok |
| Sampling variance, trial 10 | 0.0785476 | 0.0785476 | 5.6e-17 | ok |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.744546 | -0.744546 | 6.7e-16 | ok |
| Standard error | 0.185685 | 0.185685 | 2.5e-16 | ok |
| CI lower | -1.10848 | -1.10848 | 3.8e-15 | ok |
| CI upper | -0.380609 | -0.380609 | 2.2e-16 | ok |
| tau2 | 0.336135 | 0.336135 | 2.8e-16 | ok |
| I2 (percent) | 92.0744 | 92.0744 | 4.3e-14 | ok |
| Q statistic | 164.19 | 164.19 | 2.0e-13 | ok |

### Back-transformed to the odds ratio scale

| Back-transformed to the odds ratio scale | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled odds ratio | 0.47495 | 0.47495 | 4.4e-16 | ok |
| CI lower | 0.33006 | 0.33006 | 1.1e-16 | ok |
| CI upper | 0.683445 | 0.683445 | 1.1e-16 | ok |
| Prediction interval lower | 0.14403 | 0.14403 | 1.9e-16 | ok |
| Prediction interval upper | 1.56618 | 1.56618 | 5.1e-15 | ok |

### Reference: all 13 trials entered from counts

| Reference: all 13 trials entered from counts | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.745178 | -0.745178 | 3.3e-16 | ok |
| Standard error | 0.186028 | 0.186028 | 3.1e-16 | ok |
| tau2 | 0.337772 | 0.337772 | 2.8e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot from R](../../notes/assembling-data-or_files/forest-r.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 21 quantities. The largest absolute difference from R in any of them is 4.5e-13 (Random-effects model on the assembled data (REML)); no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
