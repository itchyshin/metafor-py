# Numbers checked against R: Bootstrapping with meta-analytic models

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Bootstrapping with meta-analytic models</p>
```

This page is for readers who want to see how closely the numbers of [Bootstrapping with meta-analytic models](../../notes/bootstrapping-with-ma.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Bootstrapping with meta-analytic models](../../notes/bootstrapping-with-ma.md)

```{raw} html
<p class="count-line" data-n="17" data-big="2.7e-15" data-bad="0"><strong>Values listed on this page: 17</strong> (Python beside R, in the tables below). Largest difference 2.7e-15; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Bootstrapping a random-effects model: case resampling of studies and a parametric bootstrap
library(metafor)
B <- 500   # number of bootstrap replicates; the resamples come from files so that all languages use the same ones

fit1 <- function(y, v) {                      # REML fit; NA if the fit fails
  fit <- try(suppressWarnings(rma(y, v, method = "REML")), silent = TRUE)
  if (inherits(fit, "try-error")) c(NA, NA) else c(fit$beta[1], fit$tau2)
}

## A. Nonparametric bootstrap: resample whole studies with replacement (dat.bangertdrowns2004, 48 studies)
dat <- dat.bangertdrowns2004
res <- rma(yi, vi, data = dat, method = "REML")
idx <- as.matrix(read.csv("boot_idx.csv", header = FALSE))          # B x 48 resampled study numbers
boot_np <- t(sapply(1:B, function(b) fit1(dat$yi[idx[b, ]], dat$vi[idx[b, ]])))
colnames(boot_np) <- c("mu", "tau2")

apply(boot_np, 2, quantile, probs = c(0.025, 0.975), na.rm = TRUE)  # percentile intervals
c(boot_se = sd(boot_np[, "mu"], na.rm = TRUE), model_se = res$se)   # bootstrap vs model-based standard error
confint(res)$random["tau^2", ]                                      # Q-profile interval for tau2, for comparison

## B. Parametric bootstrap: simulate effects from the fitted model, keeping the observed sampling variances (dat.collins1985b)
dat2 <- escalc(measure = "OR", ai = pre.xti, bi = pre.nti - pre.xti, ci = pre.xci, di = pre.nci - pre.xci, data = dat.collins1985b)
res2 <- rma(yi, vi, data = dat2, method = "REML")
z <- as.matrix(read.csv("boot_z.csv", header = FALSE))              # B x 9 standard normal draws
boot_p <- t(sapply(1:B, function(b) fit1(res2$beta[1] + sqrt(res2$tau2 + dat2$vi) * z[b, ], dat2$vi)))
colnames(boot_p) <- c("mu", "tau2")

apply(boot_p, 2, quantile, probs = c(0.025, 0.975), na.rm = TRUE)
confint(res2)$random["tau^2", ]
```

## Python beside R

### A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data

| A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Overall mean | 0.22193 | 0.22193 | 2.8e-17 | ok |
| Standard error | 0.0460345 | 0.0460345 | 4.2e-17 | ok |
| tau2 | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| CI lower (Wald) | 0.131704 | 0.131704 | 1.4e-16 | ok |
| CI upper (Wald) | 0.312156 | 0.312156 | 1.1e-16 | ok |
| tau2, Q-profile CI lower | 0.0274119 | 0.0274119 | 5.6e-17 | ok |
| tau2, Q-profile CI upper | 0.152521 | 0.152521 | 2.8e-16 | ok |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates)

| A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Replicates that converged | 500 | 500 | 0 | ok |
| Bootstrap mean of overall mean | 0.219636 | 0.219636 | 0 | ok |
| Bootstrap SD of overall mean | 0.0537589 | 0.0537589 | ≤ 1.4e-17 | ok |
| Percentile limit, 2.5%, overall mean | 0.11959 | 0.11959 | ≤ 6.9e-17 | ok |
| Percentile limit, 97.5%, overall mean | 0.331921 | 0.331921 | ≤ 1.7e-16 | ok |
| Bootstrap mean of tau2 | 0.0503415 | 0.0503415 | ≤ 6.9e-18 | ok |
| Bootstrap SD of tau2 | 0.0260974 | 0.0260974 | ≤ 3.5e-18 | ok |
| Percentile limit, 2.5%, tau2 | 0.00675404 | 0.00675404 | ≤ 1.6e-17 | ok |
| Percentile limit, 97.5%, tau2 | 0.108157 | 0.108157 | ≤ 2.1e-16 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data

| B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Overall mean | -0.518103 | -0.518103 | 6.7e-16 | ok |
| Standard error | 0.223636 | 0.223636 | 8.3e-17 | ok |
| tau2 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| CI lower (Wald) | -0.956422 | -0.956422 | 1.1e-15 | ok |
| CI upper (Wald) | -0.0797842 | -0.0797842 | 1.8e-16 | ok |
| tau2, Q-profile CI lower | 0.0723132 | 0.0723132 | 9.7e-17 | ok |
| tau2, Q-profile CI upper | 2.20273 | 2.20273 | 2.7e-15 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates)

| B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Replicates that converged | 499 | 499 | 0 | ok |
| Bootstrap mean of overall mean | -0.522803 | -0.522803 | ≤ 2.2e-16 | ok |
| Bootstrap SD of overall mean | 0.222587 | 0.222587 | ≤ 5.6e-17 | ok |
| Percentile limit, 2.5%, overall mean | -0.923889 | -0.923889 | ≤ 4.4e-16 | ok |
| Percentile limit, 97.5%, overall mean | -0.0791286 | -0.0791286 | ≤ 1.8e-16 | ok |
| Bootstrap mean of tau2 | 0.284548 | 0.284548 | ≤ 1.1e-16 | ok |
| Bootstrap SD of tau2 | 0.207838 | 0.207838 | ≤ 1.1e-16 | ok |
| Percentile limit, 2.5%, tau2 | 6.97491e-07 | 6.97491e-07 | ≤ 5.1e-17 | ok |
| Percentile limit, 97.5%, tau2 | 0.774596 | 0.774596 | ≤ 6.7e-16 | ok |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): replicate by replicate (largest absolute difference from R over the 500 replicates)

| Quantity | Largest difference from R, Python | Check |
|---|---|---|
| Overall mean in each replicate | 6.7e-16 | ok |
| tau2 in each replicate | 4.0e-16 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): replicate by replicate (largest absolute difference from R over the 500 replicates)

| Quantity | Largest difference from R, Python | Check |
|---|---|---|
| Overall mean in each replicate | 4.7e-15 | ok |
| tau2 in each replicate | 3.6e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Bootstrap distributions from R](../../notes/bootstrapping-with-ma_files/hist-r.png)

## Summary of the check

*About the counts.* The tables on this page list 17 values. The text below may count saved quantities that are not all listed in a table (it names 40), so its numbers can differ from the 17 listed here.

The tables above set the R 5.3-4 value beside the Python value for 40 quantities. The largest absolute difference from R in any of them is at most 4.7e-15; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6.
Because R and Python read the same resamples, the individual replicates agree as well, not only the summaries; the same replicate failed to converge in both languages in the parametric part. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.
The percentile limits use linear interpolation between order statistics, which is the default of `quantile` in R and of `numpy.percentile`; other definitions would shift them slightly.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
