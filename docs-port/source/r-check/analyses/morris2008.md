# Numbers checked against R: Standardized mean change in pre-post studies

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Standardized mean change in pre-post studies</p>
```

This page is for readers who want to see how closely the numbers of [Standardized mean change in pre-post studies](../../analyses/morris2008.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Standardized mean change in pre-post studies](../../analyses/morris2008.md)

```{raw} html
<p class="count-line" data-n="20" data-big="3.3e-13" data-bad="0"><strong>Values listed on this page: 20</strong> (Python beside R, in the tables below). Largest difference 3.3e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Standardized mean change for pre-post designs (SMCR), with our own small example: 7 studies
library(metafor)

dat <- data.frame(study = 1:7,
                  n      = c(20, 35, 48, 15, 62, 28, 40),                  # participants measured before and after
                  m_pre  = c(24.5, 31.2, 18.7, 42.0, 27.3, 35.8, 22.1),    # mean before
                  m_post = c(27.9, 33.0, 22.5, 47.8, 29.1, 42.0, 24.0),    # mean after
                  sd_pre = c(6.1, 7.4, 5.2, 9.8, 6.6, 8.1, 5.9),           # SD before (the standardizer)
                  ri     = c(0.62, 0.48, 0.71, 0.55, 0.66, 0.40, 0.58))    # correlation between before and after scores

# Standardized mean change using the pre-test SD, with the small-sample bias correction built in
dat <- escalc(measure = "SMCR", m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = ri, data = dat)

# The correction factor itself: exact and approximate versions, for n - 1 degrees of freedom
J_exact  <- cmicalc(dat$n - 1)
J_approx <- cmicalc(dat$n - 1, method = "approx")

# Uncorrected standardized mean change, and the correction applied by hand
d_raw <- (dat$m_post - dat$m_pre) / dat$sd_pre
cbind(d_raw, J_exact, by_hand = J_exact * d_raw, escalc = dat$yi)

# Random-effects model
res <- rma(yi, vi, data = dat, method = "REML")
res

# Sensitivity: replace the study-specific correlations by a single assumed value of 0.5
dat5 <- escalc(measure = "SMCR", m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = rep(0.5, 7), data = dat[1:7, 1:6])
res5 <- rma(yi, vi, data = dat5, method = "REML")
res5

# Forest plot
png("forest-r.png", width = 1000, height = 650, res = 150)
forest(res, slab = paste("Study", dat$study), xlab = "Standardized mean change", header = TRUE)
dev.off()
```

## Python beside R

### Effect sizes and correction factors

| Effect sizes and correction factors | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Standardized mean change yi (corrected) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) |  | not compared |
| Sampling variances vi | 0.0451565, 0.0305223, 0.0174689, ... (7 values) | 0.0451565, 0.0305223, 0.0174689, ... (7 values) |  | not compared |
| Uncorrected change (post - pre) / SD pre | 0.557377, 0.243243, 0.730769, ... (7 values) | 0.557377, 0.243243, 0.730769, ... (7 values) |  | not compared |
| Correction factor, exact | 0.95991, 0.97775, 0.983943, ... (7 values) | 0.95991, 0.97775, 0.983943, ... (7 values) |  | not compared |
| Correction factor, approximate | 0.96, 0.977778, 0.983957, ... (7 values) | 0.96, 0.977778, 0.983957, ... (7 values) |  | not compared |
| Uncorrected change times exact factor (by hand) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) |  | not compared |

### Random-effects model with the observed correlations (REML)

| Random-effects model with the observed correlations (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.456357 | 0.456357 | 2.5e-15 | ok |
| Standard error | 0.0875475 | 0.0875475 | 2.9e-16 | ok |
| z value | 5.21268 | 5.21268 | 1.2e-14 | ok |
| p value | 1.86127e-07 | 1.86127e-07 | 8.6e-21 | ok |
| CI lower | 0.284768 | 0.284768 | 1.8e-15 | ok |
| CI upper | 0.627947 | 0.627947 | 3.2e-15 | ok |
| tau^2 | 0.0239311 | 0.0239311 | 2.9e-16 | ok |
| I^2 (percent) | 47.0677 | 47.0677 | 2.4e-13 | ok |
| Q statistic (6 df) | 11.1568 | 11.1568 | 1.1e-13 | ok |
| Log-likelihood | 0.459825 | 0.459825 | 2.1e-14 | ok |

### Sensitivity model with all correlations set to 0.5

| Sensitivity model with all correlations set to 0.5 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.452911 | 0.452911 | 2.1e-15 | ok |
| Standard error | 0.0875198 | 0.0875198 | 2.9e-16 | ok |
| z value | 5.17495 | 5.17495 | 7.1e-15 | ok |
| p value | 2.27968e-07 | 2.27968e-07 | 7.3e-21 | ok |
| CI lower | 0.281375 | 0.281375 | 1.1e-15 | ok |
| CI upper | 0.624447 | 0.624447 | 2.2e-15 | ok |
| tau^2 | 0.0195038 | 0.0195038 | 3.3e-16 | ok |
| I^2 (percent) | 37.4079 | 37.4079 | 3.3e-13 | ok |
| Q statistic (6 df) | 9.05218 | 9.05218 | 5.7e-14 | ok |
| Log-likelihood | 0.42374 | 0.42374 | 2.0e-14 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of standardized mean changes, R](../../analyses/morris2008_files/forest-r.png)

## Summary of the check

*About the counts.* The tables on this page list 20 values. The text below may count saved quantities that are not all listed in a table (it names 26), so its numbers can differ from the 20 listed here.

The tables above set the R 5.3-4 value beside the Python value for 26 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 9.0e-13, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json` and `results_Python.json`. The between-study variance comes from an iterative optimiser, so it is the quantity most likely to
differ in the last digits; the closed-form quantities (effect sizes, variances and correction factors) agree to rounding error.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
