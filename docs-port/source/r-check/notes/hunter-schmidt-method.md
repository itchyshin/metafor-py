# Numbers checked against R: Hunter and Schmidt estimator for correlations

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Hunter and Schmidt estimator for correlations</p>
```

This page is for readers who want to see how closely the numbers of [Hunter and Schmidt estimator for correlations](../../notes/hunter-schmidt-method.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Hunter and Schmidt estimator for correlations](../../notes/hunter-schmidt-method.md)

```{raw} html
<p class="count-line" data-n="35" data-big="1.8e-12" data-bad="0"><strong>Values listed on this page: 35</strong> (Python beside R, in the tables below). Largest difference 1.8e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Hunter-Schmidt estimator for correlations: McDaniel (1994) validity data, 160 correlations
library(metafor)
library(metadat)

# Raw correlations as the effect size; the default sampling variance uses each study's own r
dat <- escalc(measure = "COR", ri = ri, ni = ni, data = dat.mcdaniel1994)

# Three estimators of tau^2, same inverse-variance weights in the mean
res.reml <- rma(yi, vi, data = dat, method = "REML")
res.dl   <- rma(yi, vi, data = dat, method = "DL")
res.hs   <- rma(yi, vi, data = dat, method = "HS")

# Hunter-Schmidt tradition: weight the studies by sample size
res.hsn <- rma(yi, vi, data = dat, method = "HS", weights = ni)

# Sampling variances from the average correlation (vtype = "AV"), also with sample-size weights
dat.av   <- escalc(measure = "COR", ri = ri, ni = ni, data = dat.mcdaniel1994, vtype = "AV")
res.hsav <- rma(yi, vi, data = dat.av, method = "HS", weights = ni)

# What the weights are: the model-implied weights as percentages, first three studies
w.iv <- weights(res.hs)[1:3]
w.n  <- weights(res.hsn)[1:3]

# Hunter-Schmidt "bare-bones" calculation by hand
n    <- dat$ni
rbar <- sum(n * dat$ri) / sum(n)                     # sample-size weighted mean correlation
s2r  <- sum(n * (dat$ri - rbar)^2) / sum(n)          # observed variance of the correlations
s2e  <- (1 - rbar^2)^2 / (mean(n) - 1)               # expected sampling-error variance
tau2.bare <- s2r - s2e

# metafor's HS estimator by hand: (weighted RSS - k) / sum of weights
wi <- 1 / dat$vi
mu <- sum(wi * dat$yi) / sum(wi)
tau2.hand <- (sum(wi * (dat$yi - mu)^2) - length(dat$yi)) / sum(wi)

# Funnel plot of the correlations
png("funnel_R.png", width = 7, height = 5.5, units = "in", res = 150)
funnel(res.hs, xlab = "Correlation", level = c(90, 95, 99), shade = c("white", "gray85", "gray70"), refline = coef(res.hs))
dev.off()
```

## Python beside R

### Three estimators of tau^2 (inverse-variance weights)

| Three estimators of tau^2 (inverse-variance weights) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, REML | 0.0331027 | 0.0331027 | 1.4e-17 | ok |
| tau^2, DL | 0.15461 | 0.15461 | 1.1e-16 | ok |
| tau^2, HS | 0.138303 | 0.138303 | 1.1e-16 | ok |
| Mean correlation, REML | 0.244376 | 0.244376 | 5.0e-16 | ok |
| Mean correlation, DL | 0.241389 | 0.241389 | 0 | ok |
| Mean correlation, HS | 0.241501 | 0.241501 | 1.4e-16 | ok |
| Standard error of the mean, HS | 0.0309372 | 0.0309372 | 3.1e-17 | ok |
| z value, HS | 7.80617 | 7.80617 | 4.4e-15 | ok |
| CI lower, HS | 0.180865 | 0.180865 | 3.3e-16 | ok |
| CI upper, HS | 0.302136 | 0.302136 | 5.6e-17 | ok |
| Q statistic (159 df) | 6136.92 | 6136.92 | 1.8e-12 | ok |
| I^2 (percent), HS | 97.1125 | 97.1125 | 2.8e-14 | ok |
| H^2, HS | 34.6315 | 34.6315 | 1.4e-14 | ok |

### HS with sample-size weights (weights = ni)

| HS with sample-size weights (weights = ni) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2 | 0.138303 | 0.138303 | 1.1e-16 | ok |
| Mean correlation | 0.200486 | 0.200486 | 2.2e-16 | ok |
| Standard error | 0.0804651 | 0.0804651 | 2.8e-17 | ok |
| z value | 2.49159 | 2.49159 | 1.8e-15 | ok |
| p value | 0.0127172 | 0.0127172 | 6.2e-17 | ok |
| CI lower | 0.0427774 | 0.0427774 | 2.1e-16 | ok |
| CI upper | 0.358195 | 0.358195 | 1.7e-16 | ok |

### Sampling variances from the average correlation (vtype = AV)

| Sampling variances from the average correlation (vtype = AV) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| vi, study 1 | 0.00755104 | 0.00755104 | 4.3e-18 | ok |
| vi, study 2 | 0.00980028 | 0.00980028 | 1.7e-18 | ok |
| vi, study 3 | 0.0135474 | 0.0135474 | 6.9e-18 | ok |
| tau^2 (HS, weights = ni) | 0.0179103 | 0.0179103 | 1.4e-17 | ok |
| Mean correlation | 0.200486 | 0.200486 | 2.2e-16 | ok |
| Standard error | 0.0295064 | 0.0295064 | 1.7e-17 | ok |

### Weights and the by-hand calculations

| Weights and the by-hand calculations | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Weight of study 1, inverse variance (percent) | 0.653316 | 0.653316 | 5.6e-16 | ok |
| Weight of study 2, inverse variance (percent) | 0.642937 | 0.642937 | 0 | ok |
| Weight of study 1, weights = ni (percent) | 0.487244 | 0.487244 | 5.6e-17 | ok |
| Weight of study 2, weights = ni (percent) | 0.376327 | 0.376327 | 3.3e-16 | ok |
| Sample-size weighted mean correlation | 0.200486 | 0.200486 | 1.7e-16 | ok |
| Observed variance of the correlations | 0.0239156 | 0.0239156 | 3.8e-17 | ok |
| Expected sampling-error variance | 0.0058761 | 0.0058761 | 0 | ok |
| Bare-bones tau^2 (observed minus expected) | 0.0180395 | 0.0180395 | 3.1e-17 | ok |
| HS tau^2 computed by hand | 0.138303 | 0.138303 | 2.8e-17 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Funnel plot drawn in R](../../notes/hunter-schmidt-method_files/funnel_R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 35 quantities. The largest absolute difference from R in any of them is 1.8e-12;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.
Every quantity on this page is closed-form, so agreement is at rounding level.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
