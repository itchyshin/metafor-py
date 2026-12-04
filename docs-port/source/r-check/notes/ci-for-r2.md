# Numbers checked against R: Confidence intervals for R2 in a meta-regression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Confidence intervals for R2 in a meta-regression</p>
```

This page is for readers who want to see how closely the numbers of [Confidence intervals for R2 in a meta-regression](../../notes/ci-for-r2.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Confidence intervals for R2 in a meta-regression](../../notes/ci-for-r2.md)

```{raw} html
<p class="count-line" data-n="23" data-big="4.8e-13" data-bad="0"><strong>Values listed on this page: 23</strong> (Python beside R, in the tables below). Largest difference 4.8e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Bootstrap confidence intervals for R2 in a meta-regression (study-level case resampling)
library(metafor)
library(metadat)

dat <- dat.bangertdrowns2004
dat <- dat[complete.cases(dat[, c("yi", "vi", "length", "meta")]), ]   # 44 studies with all variables
k <- nrow(dat)

# Full-data fit: R2 is the percent reduction in tau^2 relative to the model without moderators
fit0 <- rma(yi, vi, data = dat, method = "REML")
fit1 <- rma(yi, vi, mods = ~ length + meta, data = dat, method = "REML")
c(tau2_re = fit0$tau2, tau2_mod = fit1$tau2, R2 = fit1$R2)

# R2 of the same model for any set of rows (NA if the fit fails)
r2_of <- function(rows) {
  fit <- try(suppressWarnings(rma(yi, vi, mods = ~ length + meta, data = dat[rows, ], method = "REML")), silent = TRUE)
  if (inherits(fit, "try-error")) NA_real_ else fit$R2
}

# Case bootstrap: whole studies are resampled; the indices are read from a shared file so every language uses the same resamples
idx <- as.matrix(read.csv("boot-indices.csv", header = FALSE))
boot <- apply(idx, 1, r2_of)
est <- fit1$R2
boot_ok <- boot[!is.na(boot)]

# Percentile, basic and BCa intervals (95%)
alpha <- c(0.025, 0.975)
ci_pct <- quantile(boot_ok, alpha, type = 7, names = FALSE)
ci_basic <- 2 * est - rev(ci_pct)
# BCa: bias correction from the share of resamples below the estimate, acceleration from a leave-one-out jackknife
z0 <- qnorm(mean(boot_ok < est))
jack <- sapply(seq_len(k), function(i) r2_of(setdiff(seq_len(k), i)))
L <- (k - 1) * (est - jack)
acc <- sum(L^3) / (6 * sum(L^2)^1.5)
zq <- qnorm(alpha)
adj <- pnorm(z0 + (z0 + zq) / (1 - acc * (z0 + zq)))
ci_bca <- quantile(boot_ok, adj, type = 7, names = FALSE)
rbind(percentile = ci_pct, basic = ci_basic, bca = ci_bca)
c(mean = mean(boot_ok), sd = sd(boot_ok), share_zero = mean(boot_ok == 0), failed = sum(is.na(boot)))

# Figure: distribution of the bootstrap R2 with the three intervals marked
png("ci-for-r2-R.png", width = 1600, height = 1100, res = 200)
hist(boot_ok, breaks = seq(0, ceiling(max(boot_ok) / 5) * 5, by = 2.5), col = "grey85", border = "white",
     main = "Bootstrap distribution of R2", xlab = "R2 (percent)", ylab = "Number of resamples")
abline(v = est, lwd = 2)
abline(v = ci_pct, lty = 2, col = "firebrick", lwd = 2)
abline(v = ci_bca, lty = 3, col = "steelblue", lwd = 2)
legend("topright", c("Estimate", "Percentile 95%", "BCa 95%"), lty = c(1, 2, 3), lwd = 2, col = c("black", "firebrick", "steelblue"), bty = "n")
dev.off()
```

## Python beside R

### Full-data fit (44 studies)

| Full-data fit (44 studies) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Among-study variance, no moderators | 0.0466754 | 0.0466754 | 1.4e-17 | ok |
| Residual among-study variance, with moderators | 0.0413234 | 0.0413234 | 1.4e-17 | ok |
| R2 (percent) | 11.4666 | 11.4666 | 7.1e-15 | ok |
| Omnibus test QM (2 df) | 7.26412 | 7.26412 | 1.4e-14 | ok |
| p value of QM | 0.0264616 | 0.0264616 | 9.0e-17 | ok |
| Coefficient: Intercept | 0.0274432 | 0.0274432 | 2.5e-16 | ok |
| Standard error: Intercept | 0.0835807 | 0.0835807 | 2.8e-17 | ok |
| Coefficient: length | 0.0111547 | 0.0111547 | 2.1e-17 | ok |
| Standard error: length | 0.00742564 | 0.00742564 | 8.7e-19 | ok |
| Coefficient: meta | 0.16849 | 0.16849 | 1.9e-16 | ok |
| Standard error: meta | 0.0963624 | 0.0963624 | 4.2e-17 | ok |

### Bootstrap summaries (2000 resamples)

| Bootstrap summaries (2000 resamples) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean of the bootstrap R2 | 21.0567 | 21.0567 | 1.1e-13 | ok |
| Standard deviation | 20.1447 | 20.1447 | 4.8e-13 | ok |
| Share of resamples with R2 = 0 | 0.216 | 0.216 | 0 | ok |
| Failed fits | 0 | 0 | 0 | ok |

### 95% intervals for R2 (percent)

| 95% intervals for R2 (percent) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Percentile: lower | 0 | 0 | 0 | ok |
| Percentile: upper | 69.5653 | 69.5653 | 2.8e-14 | ok |
| Basic: lower | -46.6321 | -46.6321 | 1.4e-13 | ok |
| Basic: upper | 22.9331 | 22.9331 | 1.1e-13 | ok |
| BCa: lower | 0 | 0 | 0 | ok |
| BCa: upper | 52.6764 | 52.6764 | 1.1e-13 | ok |
| BCa bias correction z0 | -0.243007 | -0.243007 | 2.2e-16 | ok |
| BCa acceleration | -0.0144823 | -0.0144823 | 7.5e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Bootstrap distribution of R2, drawn in R](../../notes/ci-for-r2_files/ci-for-r2-R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 23 quantities; the largest absolute difference from R in any of them is at most 6.6e-13, and none differs by more than 1e-6.
Resample by resample, the largest absolute difference between R2 values from the 2000 refits is 3.5e-10 (Python against R), and over the 44 leave-one-out refits it is 1.6e-13.
No fit failed in any language. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
