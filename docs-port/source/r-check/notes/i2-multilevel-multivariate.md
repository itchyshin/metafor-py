# Numbers checked against R: I^2 for multilevel and multivariate models

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / I^2 for multilevel and multivariate models</p>
```

This page is for readers who want to see how closely the numbers of [I^2 for multilevel and multivariate models](../../notes/i2-multilevel-multivariate.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: I^2 for multilevel and multivariate models](../../notes/i2-multilevel-multivariate.md)

```{raw} html
<p class="count-line" data-n="35" data-big="1.5e-05" data-bad="1"><strong>Values listed on this page: 35</strong> (Python beside R, in the tables below). Largest difference 1.5e-05; 1 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# I^2 for multilevel and multivariate models, from the sampling covariance matrix V
library(metafor)
library(metadat)

# Typical sampling variance s2, random-effects variance tau2, I^2 and H^2 for a fitted rma.mv model.
# V is the sampling covariance matrix given to rma.mv. With `group` (one label per effect size) the same
# quantities are also returned for each group, using the rows of that group only.
i2.mv <- function(res, V, group = NULL, p.group = 1) {
  W   <- chol2inv(chol(V))                        # inverse of V from its Cholesky factor
  WX  <- W %*% model.matrix(res)
  A   <- solve(crossprod(model.matrix(res), WX))  # (X' W X)^-1
  dP  <- diag(W) - rowSums((WX %*% A) * WX)       # diagonal of P, without forming the k x k matrix P
  ex  <- diag(vcov(res, type = "obs")) - diag(V)  # part of each marginal variance that is not sampling variance
  est <- function(i, p) {
    s2 <- (length(i) - p) / sum(dP[i]); tau2 <- mean(ex[i])
    c(s2 = s2, tau2 = tau2, I2 = 100 * tau2 / (tau2 + s2), H2 = (tau2 + s2) / s2)
  }
  out <- as.list(est(seq_len(res$k), res$p))
  if (!is.null(group)) out$by <- t(sapply(split(seq_len(res$k), group), est, p = p.group))
  out
}

# 1. BCG trials, one random effect: compare with the I^2 that rma() reports
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
uni   <- rma(yi, vi, data = dat)
mv    <- rma.mv(yi, vi, random = ~ 1 | trial, data = dat)
i2.a  <- i2.mv(mv, diag(dat$vi))
uni.m <- rma(yi, vi, mods = ~ year, data = dat)                        # moderator: publication year
mv.m  <- rma.mv(yi, vi, mods = ~ year, random = ~ 1 | trial, data = dat)
i2.b  <- i2.mv(mv.m, diag(dat$vi))

# 2. Three-level model: schools nested in districts, I^2 divided over the levels
dat2 <- dat.konstantopoulos2011
mv3  <- rma.mv(yi, vi, random = ~ 1 | district / school, data = dat2)
i2.c <- i2.mv(mv3, diag(dat2$vi))
tot3 <- i2.c$tau2 + i2.c$s2
I2.level <- 100 * mv3$sigma2 / tot3             # district level, school level
I2.district <- I2.level[1]
I2.school   <- I2.level[2]

# 3. Two outcomes per trial, block-diagonal V (periodontal disease trials), I^2 overall and per outcome
dat3 <- dat.berkey1998
V <- bldiag(lapply(split(dat3[, c("v1i", "v2i")], dat3$trial), as.matrix))
mv.u <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat3)
i2.d  <- i2.mv(mv.u, V, group = dat3$outcome)
i2.d0 <- i2.mv(mv.u, diag(diag(V)))             # same fit, but the covariances inside V are dropped
```

## Python beside R

### Example 1: BCG trials, one random effect

| Example 1: BCG trials, one random effect | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2 from rma() (REML) | 0.313243 | 0.313243 | 1.7e-16 | ok |
| sigma^2 from rma.mv (REML) | 0.313244 | 0.313244 | 5.5e-11 | ok |
| I^2 (percent) reported by rma() | 92.2214 | 92.2214 | 2.8e-14 | ok |
| I^2 (percent) from the P formula after rma.mv | 92.2214 | 92.2214 | 1.3e-09 | ok |
| Typical sampling variance s^2 | 0.0264212 | 0.0264212 | 3.1e-17 | ok |
| H^2 from the P formula | 12.8558 | 12.8558 | 2.1e-09 | ok |

### Example 1 with publication year as a moderator

| Example 1 with publication year as a moderator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2 from rma() (REML) | 0.266556 | 0.266556 | 7.4e-13 | ok |
| sigma^2 from rma.mv (REML) | 0.266556 | 0.266556 | 3.8e-07 | ok |
| Residual I^2 (percent) reported by rma() | 87.6936 | 87.6936 | 1.1e-10 | ok |
| Residual I^2 (percent) from the P formula | 87.6936 | 87.6936 | 1.5e-05 | DIFFERENCE over 1e-6 |
| Typical sampling variance s^2 | 0.0374069 | 0.0374069 | 3.9e-14 | ok |

### Example 2: schools within districts (56 effect sizes)

| Example 2: schools within districts (56 effect sizes) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma^2, districts | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| sigma^2, schools within districts | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Typical sampling variance s^2 | 0.00494471 | 0.00494471 | 4.3e-18 | ok |
| I^2 for districts (percent) | 63.3248 | 63.3248 | 1.7e-08 | ok |
| I^2 for schools (percent) | 31.8625 | 31.8625 | 1.6e-08 | ok |
| Total I^2 (percent) | 95.1873 | 95.1873 | 1.0e-09 | ok |

### Example 3: two outcomes per trial (10 effect sizes, block-diagonal V)

| Example 3: two outcomes per trial (10 effect sizes, block-diagonal V) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Dimension of V (rows) | 10 | 10 | 0 | ok |
| Sum of all elements of V | 0.1002 | 0.1002 | 1.4e-17 | ok |
| V[1, 1] | 0.0075 | 0.0075 | 0 | ok |
| V[1, 2], covariance within trial 1 | 0.003 | 0.003 | 0 | ok |
| tau^2, first outcome | 0.0326513 | 0.0326513 | 2.2e-11 | ok |
| tau^2, second outcome | 0.011733 | 0.011733 | 4.5e-12 | ok |
| Correlation of the random effects | 0.608799 | 0.608799 | 2.1e-10 | ok |
| Mean, first outcome | -0.339215 | -0.339215 | 4.2e-12 | ok |
| Mean, second outcome | 0.353428 | 0.353428 | 6.9e-13 | ok |
| Typical sampling variance s^2 | 0.00242968 | 0.00242968 | 3.5e-18 | ok |
| Average random-effects variance | 0.0221922 | 0.0221922 | 1.3e-11 | ok |
| I^2 (percent), averaged over the effect sizes | 90.132 | 90.132 | 5.2e-09 | ok |
| Typical sampling variance, first outcome | 0.00177027 | 0.00177027 | 0 | ok |
| Typical sampling variance, second outcome | 0.00387197 | 0.00387197 | 4.3e-19 | ok |
| I^2 (percent), first outcome | 94.8571 | 94.8571 | 3.2e-09 | ok |
| I^2 (percent), second outcome | 75.1876 | 75.1876 | 7.2e-09 | ok |
| Typical sampling variance with the covariances of V set to zero | 0.00290846 | 0.00290846 | 4.3e-18 | ok |
| I^2 (percent) with the covariances of V set to zero | 88.4128 | 88.4128 | 6.0e-09 | ok |

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 35 quantities. The largest absolute difference from R in any of them is 1.5e-05;
1 quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.
The variance components of the `rma.mv` fits come from a numerical optimiser, so they agree less tightly than the closed-form quantities (V, s^2).
The flagged row is the residual I^2 of the model with year as moderator: the R `rma.mv` estimate of sigma^2 is 0.2665562 against 0.2665558 (Python), and the `rma()` value of tau^2 is 0.2665558. Python agrees with `rma()` more closely than R `rma.mv` does; the unscaled year (values near 1950) probably makes the optimisation less well conditioned, which we did not test. The I^2 is affected only in the fifth decimal.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
