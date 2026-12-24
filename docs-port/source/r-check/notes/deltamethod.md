# Numbers checked against R: Standard errors of transformed estimates: the delta method

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Standard errors of transformed estimates: the delta method</p>
```

This page is for readers who want to see how closely the numbers of [Standard errors of transformed estimates: the delta method](../../notes/deltamethod.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Standard errors of transformed estimates: the delta method](../../notes/deltamethod.md)

```{raw} html
<p class="count-line" data-n="59" data-big="5.2e-05" data-bad="4"><strong>Values listed on this page: 59</strong> (Python beside R, in the tables below). Largest difference 5.2e-05; 4 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Standard errors of transformed estimates: the delta method, BCG vaccine trials
library(metafor)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res0 <- rma(yi, vi, data = dat)                  # random-effects model, log risk ratios
res1 <- rma(yi, vi, mods = ~ ablat, data = dat)  # the same with absolute latitude as moderator

## Hand-made delta method (order 1 or 2) with numerical derivatives. Only needed because
## metafor::deltamethod() requires the calculus package, which was not installed here.
dm_hand <- function(b, V, fun, order = 1) {
  est <- fun(b)
  J <- numDeriv::jacobian(fun, b)
  v <- J %*% V %*% t(J)
  if (order == 2) {
    H <- lapply(seq_along(est), function(a) numDeriv::hessian(function(x) fun(x)[a], b))
    for (a in seq_along(est)) for (c in seq_along(est))
      v[a, c] <- v[a, c] + 0.5 * sum(diag(H[[a]] %*% V %*% H[[c]] %*% V))
  }
  se <- sqrt(diag(v))
  z <- est / se
  list(coef = est, se = se, zval = z, pval = 2 * pnorm(-abs(z)),
       ci_lb = est - qnorm(0.975) * se, ci_ub = est + qnorm(0.975) * se, vcov = v)
}

## A. Average risk ratio from the intercept-only model: exp(b)
fun_a <- function(b) exp(b)
# with calculus installed: dm_a <- deltamethod(res0, fun = fun_a)
dm_a <- dm_hand(coef(res0), vcov(res0), fun_a)
pr_a <- predict(res0, transf = exp)              # interval transformed from the log scale
dm_a$coef * res0$se                              # by hand: exp(b) * se(b)

## B. Predicted risk ratio at an absolute latitude of 30 degrees
fun_b <- function(b) exp(b[1] + 30 * b[2])
dm_b1 <- dm_hand(coef(res1), vcov(res1), fun_b)
dm_b2 <- dm_hand(coef(res1), vcov(res1), fun_b, order = 2)
pr_b <- predict(res1, newmods = 30, transf = exp)

## C. Several transformed quantities at once, and a ratio of coefficients
fun_c <- function(b) c(rr20 = exp(b[1] + 20 * b[2]), rr40 = exp(b[1] + 40 * b[2]), ratio = exp(20 * b[2]))
dm_c <- dm_hand(coef(res1), vcov(res1), fun_c)
fun_d <- function(b) -b[1] / b[2]                # latitude where the log risk ratio is zero
dm_d1 <- dm_hand(coef(res1), vcov(res1), fun_d)
dm_d2 <- dm_hand(coef(res1), vcov(res1), fun_d, order = 2)

## D. A whole curve over a latitude grid; band from the delta method versus the transformed interval
grid <- seq(10, 55, by = 5)
fun_g <- function(b) exp(b[1] + grid * b[2])
dm_g <- dm_hand(coef(res1), vcov(res1), fun_g)
pr_g <- predict(res1, newmods = grid, transf = exp)

png("deltamethod-band_R.png", width = 7, height = 4.5, units = "in", res = 200)
plot(grid, dm_g$coef, type = "n", ylim = c(0.1, 2.4), xlab = "Absolute latitude", ylab = "Risk ratio")
polygon(c(grid, rev(grid)), c(dm_g$ci_lb, rev(dm_g$ci_ub)), col = "#4C78A855", border = NA)
lines(grid, pr_g$ci.lb, lty = 2); lines(grid, pr_g$ci.ub, lty = 2)
lines(grid, dm_g$coef, lwd = 2); abline(h = 1, col = "grey50")
legend("topright", c("Estimate", "Delta-method band", "Transformed interval"), lty = c(1, NA, 2),
       lwd = c(2, NA, 1), pch = c(NA, 15, NA), col = c("black", "#4C78A8AA", "black"), bty = "n")
dev.off()
```

## Python beside R

### A. Average risk ratio, exp(b), from the intercept-only model

| A. Average risk ratio, exp(b), from the intercept-only model | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Estimate | 0.489421 | 0.489421 | 1.7e-16 | ok |
| Standard error | 0.0879888 | 0.0879888 | 5.6e-15 | ok |
| z value | 5.56231 | 5.56231 | 6.4e-14 | ok |
| p value | 2.66232e-08 | 2.66232e-08 | 5.3e-20 | ok |
| CI lower | 0.316966 | 0.316966 | 1.1e-14 | ok |
| CI upper | 0.661876 | 0.661876 | 1.1e-14 | ok |
| By hand: exp(b) times se(b) | 0.0879888 | 0.0879888 | 1.4e-17 | ok |
| predict(transf = exp): estimate | 0.489421 | 0.489421 | 1.7e-16 | ok |
| predict(transf = exp): CI lower | 0.344074 | 0.344074 | 3.3e-16 | ok |
| predict(transf = exp): CI upper | 0.696166 | 0.696166 | 0 | ok |

### B. Predicted risk ratio at absolute latitude 30

| B. Predicted risk ratio at absolute latitude 30 | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Order 1: estimate | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Order 1: standard error | 0.0574298 | 0.0574298 | 8.4e-11 | ok |
| Order 1: z value | 9.35215 | 9.35215 | 1.5e-09 | ok |
| Order 1: p value | 8.58839e-21 | 8.58839e-21 | 1.1e-27 | ok |
| Order 1: ci lower | 0.424532 | 0.424532 | 1.7e-10 | ok |
| Order 1: ci upper | 0.649653 | 0.649653 | 1.7e-10 | ok |
| Order 2: estimate | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Order 2: standard error | 0.0575937 | 0.0575937 | 2.1e-10 | ok |
| Order 2: z value | 9.32553 | 9.32553 | 3.7e-09 | ok |
| Order 2: p value | 1.10428e-20 | 1.10428e-20 | 3.6e-27 | ok |
| Order 2: ci lower | 0.424211 | 0.424211 | 4.2e-10 | ok |
| Order 2: ci upper | 0.649974 | 0.649974 | 4.2e-10 | ok |
| predict(transf = exp): estimate | 0.537092 | 0.537092 | 5.6e-16 | ok |
| predict(transf = exp): CI lower | 0.435544 | 0.435544 | 8.9e-16 | ok |
| predict(transf = exp): CI upper | 0.662316 | 0.662316 | 1.1e-16 | ok |

### C. Three transformed quantities at once, and the latitude with no effect

| C. Three transformed quantities at once, and the latitude with no effect | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| RR at latitude 20: estimate | 0.718515 | 0.718515 | 1.1e-16 | ok |
| RR at latitude 20: standard error | 0.0962684 | 0.0962684 | 9.9e-11 | ok |
| RR at latitude 40: estimate | 0.401478 | 0.401478 | 1.1e-16 | ok |
| RR at latitude 40: standard error | 0.0496127 | 0.0496127 | 1.5e-09 | ok |
| RR ratio, 40 versus 20: estimate | 0.558761 | 0.558761 | 2.2e-16 | ok |
| RR ratio, 40 versus 20: standard error | 0.0804119 | 0.0804119 | 1.3e-10 | ok |
| Covariance of RR at 20 and RR at 40 | 0.00180461 | 0.00180461 | 1.7e-10 | ok |
| Covariance of RR at 20 and the ratio | -0.00469547 | -0.00469547 | 5.8e-12 | ok |
| Latitude at which log RR is 0, order 1: estimate | 8.64089 | 8.64089 | 3.3e-15 | ok |
| Latitude at which log RR is 0, order 1: standard error | 6.69112 | 6.69112 | 4.5e-07 | ok |
| Latitude at which log RR is 0, order 1: CI lower | -4.47347 | -4.47346 | 1.3e-06 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 1: CI upper | 21.7553 | 21.7552 | 2.7e-07 | ok |
| Latitude at which log RR is 0, order 2: estimate | 8.64089 | 8.64089 | 3.3e-15 | ok |
| Latitude at which log RR is 0, order 2: standard error | 7.03024 | 7.03038 | 2.0e-05 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 2: CI lower | -5.13813 | -5.1384 | 5.2e-05 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 2: CI upper | 22.4199 | 22.4202 | 1.2e-05 | DIFFERENCE over 1e-6 |

### D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval

| D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Estimate at latitude 10 | 0.96122 | 0.96122 | 7.8e-16 | ok |
| Delta-method standard error at latitude 10 | 0.179376 | 0.179376 | 4.9e-12 | ok |
| Delta-method CI lower at latitude 10 | 0.609649 | 0.609649 | 9.7e-12 | ok |
| Delta-method CI upper at latitude 10 | 1.31279 | 1.31279 | 7.4e-12 | ok |
| Transformed CI lower at latitude 10 | 0.666772 | 0.666772 | 4.4e-16 | ok |
| Transformed CI upper at latitude 10 | 1.3857 | 1.3857 | 1.4e-15 | ok |
| Estimate at latitude 30 | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Delta-method standard error at latitude 30 | 0.0574298 | 0.0574298 | 8.4e-11 | ok |
| Delta-method CI lower at latitude 30 | 0.424532 | 0.424532 | 1.7e-10 | ok |
| Delta-method CI upper at latitude 30 | 0.649653 | 0.649653 | 1.7e-10 | ok |
| Transformed CI lower at latitude 30 | 0.435544 | 0.435544 | 8.9e-16 | ok |
| Transformed CI upper at latitude 30 | 0.662316 | 0.662316 | 1.1e-16 | ok |
| Estimate at latitude 55 | 0.259467 | 0.259467 | 1.7e-16 | ok |
| Delta-method standard error at latitude 55 | 0.0521798 | 0.0521798 | 8.0e-09 | ok |
| Delta-method CI lower at latitude 55 | 0.157196 | 0.157196 | 1.6e-08 | ok |
| Delta-method CI upper at latitude 55 | 0.361737 | 0.361737 | 1.6e-08 | ok |
| Transformed CI lower at latitude 55 | 0.174945 | 0.174945 | 8.3e-17 | ok |
| Transformed CI upper at latitude 55 | 0.384823 | 0.384823 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Risk ratio against latitude with the delta-method band, R](../../notes/deltamethod_files/deltamethod-band_R.png)

## Summary of the check

*About the counts.* The tables on this page list 59 values. The text below may count saved quantities that are not all listed in a table (it names 4, 59), so its numbers can differ from the 59 listed here.

> **Note on the R example.** R's own `deltamethod()` could not be run here (the `calculus` package is not installed); the R values come from hand-written R code of the same formula.

The tables set the R value beside the Python value for 59 quantities. The check column uses the scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6. The largest scaled difference is 5.2e-05, and 4 quantities exceed the tolerance.

Almost all quantities agree to better than 1e-6, most to 1e-8 or better, so the Python version of `deltamethod()` reproduces the hand-made R computation of the same formula (not R's own `deltamethod()`, which could not be run). The exceptions all come from one function, -b1/b2, the ratio of two coefficients that is evaluated near a small slope. There R and Python use different numerical derivatives: the R snippet uses `numDeriv`, whose result for this function matches the exact closed-form derivative (standard errors 6.691120249 and 7.030377539); Python uses central finite differences of accuracy order 4 (its source describes this as a stand-in for the `calculus` derivatives; we did not run `calculus`, so whether it would give the same numbers here is untested), and returns 6.691123 (order 1) and 7.030240 (order 2). These are off from the exact values by 3.0e-06 (order 1) and 1.4e-04 (order 2). In relative terms the order-2 standard error is off by 2.0e-05. The deviation is small, but it is a real gap: the closed-form value is the more accurate one here, so the Python finite-difference result is possibly slightly inaccurate for a ratio of coefficients with a small denominator. We did not test why (the step size of the finite differences is one candidate, but this is untested), and we could not run R's own `deltamethod()` (`calculus` is not installed, see below), so we do not know whether R's function shows the same gap. The comparison is against hand-made R code, not against R's function.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
