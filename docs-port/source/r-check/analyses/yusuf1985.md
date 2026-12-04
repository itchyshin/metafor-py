# Numbers checked against R: Peto's method for sparse trials: beta blockers after a heart attack

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Peto&#x27;s method for sparse trials: beta blockers after a heart attack</p>
```

This page is for readers who want to see how closely the numbers of [Peto's method for sparse trials: beta blockers after a heart attack](../../analyses/yusuf1985.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Peto's method for sparse trials: beta blockers after a heart attack](../../analyses/yusuf1985.md)

```{raw} html
<p class="count-line" data-n="48" data-big="4.8e-14" data-bad="0"><strong>Values listed on this page: 48</strong> (Python beside R, in the tables below). Largest difference 4.8e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Peto's method for sparse 2x2 tables: beta blockers after myocardial infarction (short-term oral trials)
library(metafor)
library(metadat)

# Keep the trials of the short-term oral beta blocker table; one trial has no counts, so drop it
d <- subset(dat.yusuf1985, table == "6" & !is.na(ai))
d$bi <- d$n1i - d$ai          # treated patients without the event
d$di <- d$n2i - d$ci          # control patients without the event
nrow(d)
summary(d$n1i / d$n2i)        # how unbalanced are the two arms?

# Fit the Peto one-step model (an equal-effects model for the log odds ratio)
fit <- rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = d, slab = trial)
fit
predict(fit, transf = exp)    # pooled odds ratio with its 95% confidence interval

# The same estimate from an inverse-variance equal-effects model on the Peto effect sizes
# (add = 0: trials with no events in either arm have no usable effect size and are left out)
d2 <- escalc(measure = "PETO", ai = ai, bi = bi, ci = ci, di = di, data = d, add = 0)
fit2 <- rma(yi, vi, data = d2, method = "EE")
fit2

# Likelihood of the log odds ratio, one curve per trial. llplot() needs the BiasedUrn package for the
# conditional (noncentral hypergeometric) likelihood; the function below computes the same likelihood
# in base R, using the same plotting window as llplot (the 99.99% interval of each trial).
cond_lik <- function(theta, a, b, c, d) {
  theta <- min(max(theta, log(1e-12)), log(1e12))
  m1 <- a + b; m2 <- c + d; n <- a + c
  x <- max(0, n - m2):min(m1, n)
  lw <- lchoose(m1, x) + lchoose(m2, n - x) + x * theta
  exp(lw[x == a] - (max(lw) + log(sum(exp(lw - max(lw))))))
}
ll_curves <- function(d, xlim = NULL, xvals = 1000, scale = TRUE, level = 99.99) {
  a <- d$ai; b <- d$bi; c <- d$ci; dd <- d$di
  drop <- (a == 0 & c == 0) | (b == 0 & dd == 0)          # trials with no information on the odds ratio
  a <- a[!drop]; b <- b[!drop]; c <- c[!drop]; dd <- dd[!drop]
  es <- escalc(measure = "OR", ai = a, bi = b, ci = c, di = dd)  # +1/2 only for trials with a zero cell
  z <- qnorm((1 - level / 100) / 2, lower.tail = FALSE)
  lb <- es$yi - z * sqrt(es$vi); ub <- es$yi + z * sqrt(es$vi)
  if (is.null(xlim)) xlim <- c(min(lb), max(ub))
  xs <- seq(xlim[1], xlim[2], length.out = xvals)
  lls <- t(sapply(seq_along(a), function(i) sapply(xs, cond_lik, a[i], b[i], c[i], dd[i])))
  if (scale) lls <- t(sapply(seq_len(nrow(lls)), function(i) lls[i, ] / sum(diff(xs) * (lls[i, -1] + lls[i, -xvals]) / 2)))
  for (i in seq_len(nrow(lls))) lls[i, xs < lb[i] | xs > ub[i]] <- NA
  list(x = xs, lls = lls)
}
cv <- ll_curves(d)            # scaled likelihoods (each curve has area 1)
png("likelihood-r.png", width = 1400, height = 560, res = 150)
par(mfrow = c(1, 2), mar = c(4.2, 4.2, 2, 1))
matplot(cv$x, t(cv$lls), type = "l", lty = 1, col = "grey35", xlab = "Log odds ratio",
        ylab = "Scaled likelihood", main = "Equal area")
abline(v = 0, lwd = 2)
cu <- ll_curves(d, scale = FALSE)
matplot(cu$x, t(cu$lls), type = "l", lty = 1, col = "grey35", xlab = "Log odds ratio",
        ylab = "Likelihood", main = "Unscaled")
abline(v = 0, lwd = 2)
dev.off()
```

## Python beside R

### Data summary

| Data summary | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trials analysed | 21 | 21 | 0 | ok |
| Events, treated arm (total) | 165 | 165 | 0 | ok |
| Events, control arm (total) | 165 | 165 | 0 | ok |
| Group-size ratio, minimum | 0.913043 | 0.913043 | 4.4e-16 | ok |
| Group-size ratio, first quartile | 0.991228 | 0.991228 | 4.4e-16 | ok |
| Group-size ratio, median | 1.03125 | 1.03125 | 0 | ok |
| Group-size ratio, mean | 1.09964 | 1.09964 | 1.3e-15 | ok |
| Group-size ratio, third quartile | 1.125 | 1.125 | 0 | ok |
| Group-size ratio, maximum | 2.00775 | 2.00775 | 4.0e-15 | ok |

### Peto model, rma.peto (log odds ratio scale)

| Peto model, rma.peto (log odds ratio scale) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log odds ratio) | -0.0691676 | -0.0691676 | 4.2e-17 | ok |
| Standard error | 0.119381 | 0.119381 | 1.5e-16 | ok |
| z value | -0.579387 | -0.579387 | 3.3e-16 | ok |
| p value | 0.562328 | 0.562328 | 3.3e-16 | ok |
| CI lower | -0.30315 | -0.30315 | 2.2e-16 | ok |
| CI upper | 0.164814 | 0.164814 | 8.3e-17 | ok |
| Q statistic (17 df) | 10.8275 | 10.8275 | 4.8e-14 | ok |
| p value of the Q test | 0.86539 | 0.86539 | 4.4e-16 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |
| H^2 | 0.636911 | 0.636911 | 1.1e-16 | ok |
| Trials in the model, k | 21 | 21 | 0 | ok |
| Pooled odds ratio, exp(estimate) | 0.93317 | 0.93317 | 4.4e-16 | ok |
| Odds ratio CI lower (predict, transf = exp) | 0.738489 | 0.738489 | 5.6e-16 | ok |
| Odds ratio CI upper (predict, transf = exp) | 1.17917 | 1.17917 | 2.0e-15 | ok |

### Inverse-variance equal-effects model on the Peto effect sizes

| Inverse-variance equal-effects model on the Peto effect sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trial 1 effect size yi | -0.0450514 | -0.0450514 | 2.8e-17 | ok |
| Trial 1 sampling variance vi | 0.183424 | 0.183424 | 1.4e-16 | ok |
| Sum of yi over usable trials | -3.44053 | -3.44053 | 4.4e-16 | ok |
| Sum of vi over usable trials | 9.09581 | 9.09581 | 1.8e-15 | ok |
| Trials dropped (no events in either arm) | 3 | 3 | 0 | ok |
| Trials in the fit, k | 18 | 18 | 0 | ok |
| Estimate (log odds ratio) | -0.0691676 | -0.0691676 | 5.6e-17 | ok |
| Standard error | 0.119381 | 0.119381 | 1.7e-16 | ok |
| p value | 0.562328 | 0.562328 | 5.6e-16 | ok |
| CI lower | -0.30315 | -0.30315 | 2.8e-16 | ok |
| CI upper | 0.164814 | 0.164814 | 5.6e-17 | ok |
| Q statistic (17 df) | 10.8275 | 10.8275 | 4.8e-14 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |

### Likelihood curves

| Likelihood curves on a common grid (18 trials, 401 points from -2 to 2) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| unscaled: sum over trials at log OR = -0.5 | 3.08104 | 3.08104 | 0 | ok |
| unscaled: sum over trials at log OR = 0 | 3.52322 | 3.52322 | 6.7e-15 | ok |
| unscaled: sum over trials at log OR = 0.5 | 2.57087 | 2.57087 | 3.1e-15 | ok |
| unscaled: trial 1 at log OR = 0 | 0.169125 | 0.169125 | 5.8e-16 | ok |
| unscaled: trial 5 at log OR = 0 | 0.113353 | 0.113353 | 3.9e-16 | ok |
| unscaled: curves drawn | 18 | 18 | 0 | ok |
| equal-area: sum over trials at log OR = -0.5 | 7.96062 | 7.96062 | 2.7e-15 | ok |
| equal-area: sum over trials at log OR = 0 | 10.8083 | 10.8083 | 2.0e-14 | ok |
| equal-area: sum over trials at log OR = 0.5 | 6.52609 | 6.52609 | 2.0e-14 | ok |
| equal-area: trial 1 at log OR = 0 | 0.921388 | 0.921388 | 7.8e-16 | ok |
| equal-area: trial 5 at log OR = 0 | 1.1467 | 1.1467 | 6.4e-15 | ok |
| equal-area: curves drawn | 18 | 18 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R: equal-area and unscaled likelihood curves](../../analyses/yusuf1985_files/likelihood-r.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 48 quantities. The largest absolute difference from R in any of them is
9.0e-13; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. The largest difference
among the likelihood values is 9.0e-13. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
