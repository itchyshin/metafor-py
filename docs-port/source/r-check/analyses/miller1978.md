# Numbers checked against R: Pooling proportions with the Freeman-Tukey double arcsine transformation

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Pooling proportions with the Freeman-Tukey double arcsine transformation</p>
```

This page is for readers who want to see how closely the numbers of [Pooling proportions with the Freeman-Tukey double arcsine transformation](../../analyses/miller1978.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Pooling proportions with the Freeman-Tukey double arcsine transformation](../../analyses/miller1978.md)

```{raw} html
<p class="count-line" data-n="16" data-big="4.3e-14" data-bad="0"><strong>Values listed on this page: 16</strong> (Python beside R, in the tables below). Largest difference 4.3e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Pooling proportions on the Freeman-Tukey double arcsine scale (our own small example: 8 samples)
library(metafor)

dat <- data.frame(sample = paste("Sample", 1:8),
                  xi = c(2, 14, 0, 15, 5, 22, 1, 19),      # number with the outcome
                  ni = c(20, 45, 12, 60, 30, 120, 9, 40)) # sample size

# Freeman-Tukey double arcsine transformed proportions and their sampling variances
dat <- escalc(measure = "PFT", xi = xi, ni = ni, data = dat)

# Random-effects model on the transformed scale
res <- rma(yi, vi, data = dat, method = "REML")
res

# Back-transform the pooled estimate to a proportion using the harmonic mean of the sample sizes
pred <- predict(res, transf = transf.ipft.hm, targs = list(ni = dat$ni))
pred

# Back-transform each sample on its own, using its own sample size
transf.ipft(dat$yi, dat$ni)

# Forest plot on the proportion scale; the harmonic mean of the sample sizes is used for every back-transformation
png("forest-r.png", width = 1000, height = 700, res = 150)
forest(res, slab = dat$sample, transf = transf.ipft.hm, targs = list(ni = dat$ni),
       refline = NA, xlab = "Proportion", header = TRUE)
dev.off()
```

## Python beside R

### Random-effects model (REML) on the double arcsine scale

| Random-effects model (REML) on the double arcsine scale | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Transformed proportions yi | 0.350662, 0.596073, 0.140517, ... (8 values) | 0.350662, 0.596073, 0.140517, ... (8 values) |  | not compared |
| Sampling variances vi | 0.0121951, 0.00549451, 0.02, ... (8 values) | 0.0121951, 0.00549451, 0.02, ... (8 values) |  | not compared |
| Estimate (pooled, transformed scale) | 0.479381 | 0.479381 | 5.0e-16 | ok |
| Standard error | 0.0594755 | 0.0594755 | 4.2e-17 | ok |
| z value | 8.06015 | 8.06015 | 1.8e-15 | ok |
| p value | 7.6201e-16 | 7.6201e-16 | 1.5e-29 | ok |
| CI lower | 0.362811 | 0.362811 | 4.4e-16 | ok |
| CI upper | 0.595951 | 0.595951 | 4.4e-16 | ok |
| tau^2 | 0.0194739 | 0.0194739 | 3.5e-17 | ok |
| I^2 (percent) | 75.0918 | 75.0918 | 4.3e-14 | ok |
| Q statistic (7 df) | 23.5731 | 23.5731 | 2.8e-14 | ok |
| p value of Q | 0.00135378 | 0.00135378 | 1.7e-18 | ok |
| Log-likelihood | 2.20115 | 2.20115 | 4.9e-15 | ok |

### Back-transformation to proportions

| Back-transformation to proportions | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled proportion (harmonic mean sample size) | 0.200559 | 0.200559 | 2.8e-16 | ok |
| Confidence interval lower | 0.110372 | 0.110372 | 1.8e-16 | ok |
| Confidence interval upper | 0.307158 | 0.307158 | 1.7e-16 | ok |
| Prediction interval lower | 0.0157319 | 0.0157319 | 2.8e-17 | ok |
| Prediction interval upper | 0.490926 | 0.490926 | 1.7e-16 | ok |
| Each sample back-transformed with its own n | 0.1, 0.311111, 0, ... (8 values) | 0.1, 0.311111, 0, ... (8 values) |  | not compared |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of eight proportions, R](../../analyses/miller1978_files/forest-r.png)

## Summary of the check

*About the counts.* The tables on this page list 16 values. The text below may count saved quantities that are not all listed in a table (it names 19), so its numbers can differ from the 16 listed here.

The tables above set the R 5.3-4 value beside the Python value for 19 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 4.3e-14, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json` and `results_Python.json`. The between-sample variance comes from an iterative optimiser, so it is the quantity most likely to
differ in the last digits; the closed-form quantities (the transformed values and variances) agree to rounding error.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
