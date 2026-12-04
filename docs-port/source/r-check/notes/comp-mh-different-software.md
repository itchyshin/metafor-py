# Numbers checked against R: Comparing the Mantel-Haenszel method across programs

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Comparing the Mantel-Haenszel method across programs</p>
```

This page is for readers who want to see how closely the numbers of [Comparing the Mantel-Haenszel method across programs](../../notes/comp-mh-different-software.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Comparing the Mantel-Haenszel method across programs](../../notes/comp-mh-different-software.md)

```{raw} html
<p class="count-line" data-n="75" data-big="5.0e-14" data-bad="0"><strong>Values listed on this page: 75</strong> (Python beside R, in the tables below). Largest difference 5.0e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Mantel-Haenszel pooling: rma.mh against a hand calculation (18 trials, treatment versus control, binary outcome)
library(metafor)
library(metadat)

dat <- dat.nielweise2007
dat$bi <- dat$n1i - dat$ai          # events ai/ci, non-events bi/di in the two arms
dat$di <- dat$n2i - dat$ci

# Built-in Mantel-Haenszel fits for the three common measures
fit_or <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR")
fit_rr <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RR")
fit_rd <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RD")
fit_or

# Scalar settings change only the study-level effect sizes and sampling variances, so they move Q but not the pooled estimate
fit_or_all  <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", to = "all")
fit_or_none <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", add = 0)
fit_or_keep <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", drop00 = FALSE)

# A vector of length two sends the second element to the Mantel-Haenszel sums themselves
# (first element: study-level effects and Q). Vary where the 1/2 goes in the sums and whether double-zero studies are kept there.
sums_grid <- expand.grid(to2 = c("none", "only0", "all"), keep2 = c(FALSE, TRUE), stringsAsFactors = FALSE)
sums_name <- paste0(sums_grid$to2, ifelse(sums_grid$keep2, "_keep", "_drop"))
fits_sums <- lapply(seq_len(nrow(sums_grid)), function(i)
  rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR",
         add = c(1/2, 1/2), to = c("only0", sums_grid$to2[i]), drop00 = c(TRUE, !sums_grid$keep2[i])))
names(fits_sums) <- sums_name
sapply(fits_sums, function(f) c(OR = exp(f$beta), se = f$se, Q = f$QE, k = f$k))

# The same estimates by hand from the sums over studies (Mantel-Haenszel point estimate; Robins-Breslow-Greenland variance for OR and RR, Sato's variance for RD)
mh_hand <- function(a, b, c, d, measure) {
  n1 <- a + b; n2 <- c + d; n <- n1 + n2
  if (measure == "OR") {
    Ri <- a * d / n; Si <- b * c / n; R <- sum(Ri); S <- sum(Si)
    P <- (a + d) / n; Q <- (b + c) / n
    v <- sum(P * Ri) / (2 * R^2) + sum(P * Si + Q * Ri) / (2 * R * S) + sum(Q * Si) / (2 * S^2)
    est <- log(R / S)
  } else if (measure == "RR") {
    R <- sum(a * n2 / n); S <- sum(c * n1 / n)
    v <- sum((n1 * n2 * (a + c) - a * c * n) / n^2) / (R * S)
    est <- log(R / S)
  } else {
    w <- sum(n1 * n2 / n)
    est <- sum((a * n2 - c * n1) / n) / w
    P <- (n1^2 * c - n2^2 * a + n1 * n2 * (n2 - n1) / 2) / n^2
    Q <- (a * (n2 - c) + c * (n1 - a)) / (2 * n)
    v <- (est * sum(P) + sum(Q)) / w^2
  }
  c(est = est, se = sqrt(v))
}
hand_or <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "OR")
hand_rr <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "RR")
hand_rd <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "RD")
rbind(OR = hand_or, RR = hand_rr, RD = hand_rd)

# Cochran-Mantel-Haenszel test and Tarone's test (odds ratio fit)
fit_or$CO; fit_or$COp; fit_or$TA; fit_or$TAp

# The same sums by hand after adding 1/2 to the cells ourselves: to2 is "none", "only0" (any zero cell) or "all"
hand_sums <- function(to2, keep2) {
  a <- dat$ai; b <- dat$bi; c <- dat$ci; d <- dat$di
  dbl <- (a == 0 & c == 0) | (b == 0 & d == 0)
  keep <- if (keep2) rep(TRUE, length(a)) else !dbl     # the double-zero test uses the uncorrected counts
  zero <- a == 0 | b == 0 | c == 0 | d == 0
  inc <- 1/2 * switch(to2, none = 0 * zero, only0 = zero, all = 1 + 0 * zero)
  mh_hand((a + inc)[keep], (b + inc)[keep], (c + inc)[keep], (d + inc)[keep], "OR")
}
hand_grid <- lapply(seq_len(nrow(sums_grid)), function(i) hand_sums(sums_grid$to2[i], sums_grid$keep2[i]))
names(hand_grid) <- sums_name
t(sapply(hand_grid, identity))
```

## Python beside R

### Odds ratio, default settings (log scale)

| Odds ratio, default settings (log scale) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -1.2087 | -1.2087 | 2.7e-15 | ok |
| Standard error | 0.222445 | 0.222445 | 1.4e-16 | ok |
| z value | -5.43371 | -5.43371 | 4.4e-15 | ok |
| p value | 5.5193e-08 | 5.5193e-08 | 7.3e-23 | ok |
| CI lower | -1.64469 | -1.64469 | 2.4e-15 | ok |
| CI upper | -0.77272 | -0.77272 | 0 | ok |
| Q statistic | 16.8637 | 16.8637 | 3.6e-14 | ok |
| p value of Q | 0.394472 | 0.394472 | 2.8e-16 | ok |
| Cochran-Mantel-Haenszel chi-square | 32.3545 | 32.3545 | 1.4e-14 | ok |
| Tarone chi-square | 25.6795 | 25.6795 | 5.0e-14 | ok |

### Risk ratio, default settings (log scale)

| Risk ratio, default settings (log scale) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -1.17777 | -1.17777 | 1.6e-15 | ok |
| Standard error | 0.218168 | 0.218168 | 8.3e-17 | ok |
| z value | -5.39846 | -5.39846 | 0 | ok |
| p value | 6.72136e-08 | 6.72136e-08 | 1.5e-22 | ok |
| CI lower | -1.60537 | -1.60537 | 3.3e-15 | ok |
| CI upper | -0.750171 | -0.750171 | 1.1e-16 | ok |
| Q statistic | 16.3881 | 16.3881 | 3.6e-15 | ok |
| p value of Q | 0.426215 | 0.426215 | 1.1e-16 | ok |

### Risk difference, default settings

| Risk difference, default settings | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -0.0242622 | -0.0242622 | ≤ 3.5e-18 | ok |
| Standard error | 0.00422431 | 0.00422431 | 4.3e-18 | ok |
| z value | -5.74347 | -5.74347 | 1.8e-15 | ok |
| p value | 9.27565e-09 | 9.27565e-09 | 6.6e-23 | ok |
| CI lower | -0.0325417 | -0.0325417 | 1.4e-17 | ok |
| CI upper | -0.0159827 | -0.0159827 | 2.1e-17 | ok |
| Q statistic | 56.2514 | 56.2514 | 7.1e-15 | ok |
| p value of Q | 2.21151e-06 | 2.21151e-06 | 0 | ok |

### What the continuity correction and the double-zero rule change

| Odds ratio, other settings: pooled log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Default | -1.2087 | -1.2087 | 2.7e-15 | ok |
| to = all | -1.2087 | -1.2087 | 2.7e-15 | ok |
| add = 0 | -1.2087 | -1.2087 | 2.7e-15 | ok |
| drop00 = FALSE | -1.2087 | -1.2087 | 2.7e-15 | ok |

| Odds ratio, other settings: Q statistic | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Default (1/2 added where a cell is zero, double-zero studies dropped) | 16.8637 | 16.8637 | 3.6e-14 | ok |
| 1/2 added to every study (to = all) | 18.701 | 18.701 | 0 | ok |
| No correction (add = 0) | 14.2992 | 14.2992 | 3.6e-14 | ok |
| Double-zero studies kept (drop00 = FALSE) | 17.1607 | 17.1607 | 2.5e-14 | ok |

| Correction inside the MH sums: pooled log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | -1.2087 | -1.2087 | 2.7e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | -1.14858 | -1.14858 | 2.2e-15 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | -1.03126 | -1.03126 | 2.9e-15 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | -1.2087 | -1.2087 | 2.7e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | -1.13792 | -1.13792 | 2.4e-15 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | -1.02295 | -1.02295 | 8.9e-16 | ok |

| Correction inside the MH sums: standard error | Python | R | Python minus R | Check |
|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 0.222445 | 0.222445 | 1.4e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 0.21443 | 0.21443 | 2.2e-16 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 0.199135 | 0.199135 | 0 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 0.222445 | 0.222445 | 1.4e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 0.212933 | 0.212933 | 2.8e-17 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 0.197976 | 0.197976 | 5.6e-17 | ok |

| Correction inside the MH sums: Q statistic | Python | R | Python minus R | Check |
|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 16.8637 | 16.8637 | 3.6e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 16.4064 | 16.4064 | 2.5e-14 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 15.8872 | 15.8872 | 3.6e-14 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 16.8637 | 16.8637 | 3.6e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 16.3389 | 16.3389 | 3.2e-14 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 15.8691 | 15.8691 | 2.0e-14 | ok |

| Correction inside the MH sums: Cochran-Mantel-Haenszel chi-square | Python | R | Python minus R | Check |
|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 32.3545 | 32.3545 | 1.4e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 31.0544 | 31.0544 | 2.8e-14 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 28.4406 | 28.4406 | 1.8e-14 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 32.3545 | 32.3545 | 1.4e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 30.8447 | 30.8447 | 2.1e-14 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 28.2704 | 28.2704 | 1.8e-14 | ok |

### The same numbers by hand

| By hand against rma.mh | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Odds ratio (log): estimate by hand | -1.2087 | -1.2087 | 3.3e-15 | ok |
| Odds ratio (log): standard error by hand | 0.222445 | 0.222445 | 1.9e-16 | ok |
| Risk ratio (log): estimate by hand | -1.17777 | -1.17777 | 1.6e-15 | ok |
| Risk ratio (log): standard error by hand | 0.218168 | 0.218168 | 5.6e-17 | ok |
| Risk difference: estimate by hand | -0.0242622 | -0.0242622 | 0 | ok |
| Risk difference: standard error by hand | 0.00422431 | 0.00422431 | 4.3e-18 | ok |

| Correction inside the MH sums: by hand | Python | R | Python minus R | Check |
|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17): estimate by hand | -1.2087 | -1.2087 | 3.3e-15 | ok |
| no 1/2 in the sums; double-zero studies dropped (k = 17): standard error by hand | 0.222445 | 0.222445 | 1.9e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17): estimate by hand | -1.14858 | -1.14858 | 2.7e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17): standard error by hand | 0.21443 | 0.21443 | 2.8e-16 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17): estimate by hand | -1.03126 | -1.03126 | 3.1e-15 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17): standard error by hand | 0.199135 | 0.199135 | 2.8e-17 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18): estimate by hand | -1.2087 | -1.2087 | 3.3e-15 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18): standard error by hand | 0.222445 | 0.222445 | 1.9e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18): estimate by hand | -1.13792 | -1.13792 | 2.4e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18): standard error by hand | 0.212933 | 0.212933 | 5.6e-17 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18): estimate by hand | -1.02295 | -1.02295 | 4.4e-16 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18): standard error by hand | 0.197976 | 0.197976 | 5.6e-17 | ok |

## Summary of the check

*About the counts.* The tables on this page list 75 values. The text below may count saved quantities that are not all listed in a table (it names 76), so its numbers can differ from the 75 listed here.

The tables above set the R 5.3-4 value beside the Python value for 76 quantities. The largest absolute difference from R in any of them is 5.0e-14; no quantity differs by more than 1e-6.
The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.
The Cochran-Mantel-Haenszel and Tarone statistics are reported by `rma.mh` only for the odds ratio, so they appear only in the odds ratio tables.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
