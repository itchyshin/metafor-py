# Standard errors of transformed estimates: the delta method

## Description

A model gives its estimates on a scale that is convenient for estimation: log risk ratios, Fisher z values, logits. Readers want them on the scale they understand. For a pooled estimate alone, the easy way is to transform the estimate and the two ends of its confidence interval; `predict(transf = exp)` does exactly this. That route gives no standard error on the new scale, and it cannot handle a quantity that mixes several coefficients, such as the predicted effect at a given latitude or the point at which a regression line crosses zero.

The delta method fills the gap. It approximates the variance of a smooth function of the coefficients from the gradient of that function and the covariance matrix of the coefficients. In metafor it is `deltamethod()`: give it a fitted model (or a coefficient vector and its covariance matrix) and a function, and it returns the transformed values with standard errors, z values, p values, confidence intervals and the full covariance matrix of the transformed values. This page uses the 13 BCG vaccine trials (`dat.bcg`, log risk ratios, random effects, with and without absolute latitude as a moderator) and runs the same steps in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute the log risk ratios and fit two models: an intercept-only random-effects model and one with absolute latitude as a moderator.
2. Part A. Take the average risk ratio, exp(b), from the intercept-only model. Compare the delta-method standard error and interval with the standard error you get by hand (exp(b) times the standard error of b) and with the interval from `predict(transf = exp)`.
3. Part B. Predict the risk ratio at an absolute latitude of 30 from the two-coefficient model, exp(b1 + 30 b2). Compare first-order and second-order variances with `predict`.
4. Part C. Return several quantities from one function, to get their joint covariance matrix, and estimate the latitude at which the regression line for the log risk ratio crosses zero, -b1/b2: a ratio of coefficients, where the first-order approximation is known to be rough.
5. Pass a coefficient vector and its covariance matrix instead of a model.
6. Part D. Evaluate a whole curve at ten latitudes in one call and draw the delta-method band next to the interval obtained by transforming the log-scale interval.

The tool you want in R is `deltamethod()`. It calls the `calculus` package for derivatives, and that package was not installed where the R numbers on this page were produced, so the R snippet contains a short hand-made function with the same formula (first-order and second-order variance) and numerical derivatives from `numDeriv`. The R call you would normally write is left as a comment. This is explained again in the section on what is not yet available.

### R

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

### Python

```python
# Standard errors of transformed estimates: the delta method, BCG vaccine trials
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf

raw = metadat.load("dat.bcg", as_frame=True)
dat = mf.escalc("RR", ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)
ablat = np.asarray(raw["ablat"], float)
res0 = mf.rma(yi, vi)                            # random-effects model, log risk ratios
res1 = mf.rma(yi, vi, mods=ablat)                # the same with absolute latitude as moderator

## A. Average risk ratio from the intercept-only model: exp(b)
dm_a = mf.deltamethod(res0, fun=lambda b: np.exp(b))
pr_a = mf.predict(res0, transf=np.exp)           # interval transformed from the log scale
by_hand = np.exp(mf.coef(res0)) * res0.se        # by hand: exp(b) * se(b)

## B. Predicted risk ratio at an absolute latitude of 30 degrees
fun_b = lambda b: np.exp(b[0] + 30 * b[1])
dm_b1 = mf.deltamethod(res1, fun=fun_b)
dm_b2 = mf.deltamethod(res1, fun=fun_b, order=2)
pr_b = mf.predict(res1, newmods=[30], transf=np.exp)

## C. Several transformed quantities at once, and a ratio of coefficients
dm_c = mf.deltamethod(res1, fun=lambda b: np.array([np.exp(b[0] + 20 * b[1]), np.exp(b[0] + 40 * b[1]), np.exp(20 * b[1])]))
fun_d = lambda b: -b[0] / b[1]                   # latitude where the log risk ratio is zero
dm_d1 = mf.deltamethod(res1, fun=fun_d)
dm_d2 = mf.deltamethod(res1, fun=fun_d, order=2)

## The plain-vector interface gives the same answer as passing the model. coef() returns a named
## vector that deltamethod() would take for a model, so convert it to an array first.
dm_v = mf.deltamethod(np.asarray(mf.coef(res1), float), vcov=mf.vcov(res1), fun=fun_b)

## D. A whole curve over a latitude grid; band from the delta method versus the transformed interval
grid = np.arange(10, 56, 5, dtype=float)
dm_g = mf.deltamethod(res1, fun=lambda b: np.exp(b[0] + grid * b[1]))
pr_g = mf.predict(res1, newmods=grid, transf=np.exp)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.fill_between(grid, dm_g.tab["ci_lb"], dm_g.tab["ci_ub"], color="#4C78A8", alpha=0.35, label="Delta-method band")
ax.plot(grid, pr_g.ci_lb, "k--", lw=1, label="Transformed interval")
ax.plot(grid, pr_g.ci_ub, "k--", lw=1)
ax.plot(grid, dm_g.tab["coef"], "k", lw=2, label="Estimate")
ax.axhline(1, color="grey")
ax.set(xlabel="Absolute latitude", ylabel="Risk ratio", ylim=(0.1, 2.4))
ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig("deltamethod-band_Python.png", dpi=200); plt.close(fig)
```

### Julia

```julia
# Standard errors of transformed estimates: the delta method, BCG vaccine trials
using Metafor, Metadat, DataFrames
import CairoMakie as CM

raw = Metadat.dat_bcg()
dat = escalc("RR"; ai = raw.tpos, bi = raw.tneg, ci = raw.cpos, di = raw.cneg)
yi, vi = Float64.(dat.yi), Float64.(dat.vi)
ablat = Float64.(raw.ablat)
res0 = rma(yi, vi)                                  # random-effects model, log risk ratios
res1 = rma(yi, vi; mods = ablat)                    # the same with absolute latitude as moderator

## A. Average risk ratio from the intercept-only model: exp(b)
dm_a = deltamethod(res0; fun = b -> exp(b[1]))
pr_a = predict(res0; transf = exp)                  # interval transformed from the log scale
by_hand = exp(res0.beta[1]) * res0.se[1]            # by hand: exp(b) * se(b)

## B. Predicted risk ratio at an absolute latitude of 30 degrees
fun_b = b -> exp(b[1] + 30 * b[2])
dm_b1 = deltamethod(res1; fun = fun_b)
dm_b2 = deltamethod(res1; fun = fun_b, order = 2)
pr_b = predict(res1; newmods = [30.0], transf = exp)

## C. Several transformed quantities at once, and a ratio of coefficients
dm_c = deltamethod(res1; fun = b -> [exp(b[1] + 20 * b[2]), exp(b[1] + 40 * b[2]), exp(20 * b[2])])
fun_d = b -> -b[1] / b[2]                           # latitude where the log risk ratio is zero
dm_d1 = deltamethod(res1; fun = fun_d)
dm_d2 = deltamethod(res1; fun = fun_d, order = 2)

## The plain-vector interface gives the same answer as passing the model
dm_v = deltamethod(Float64.(coef(res1)), Matrix(vcov(res1)); fun = fun_b)

## D. A whole curve over a latitude grid; band from the delta method versus the transformed interval
grid = collect(10.0:5.0:55.0)
dm_g = deltamethod(res1; fun = b -> exp.(b[1] .+ grid .* b[2]))
pr_g = predict(res1; newmods = grid, transf = exp)

fig = CM.Figure(size = (700, 450))
ax = CM.Axis(fig[1, 1]; xlabel = "Absolute latitude", ylabel = "Risk ratio", limits = (nothing, nothing, 0.1, 2.4),
             xgridvisible = false, ygridvisible = false)
CM.band!(ax, grid, dm_g.tab.ci_lb, dm_g.tab.ci_ub; color = (:steelblue, 0.35), label = "Delta-method band")
CM.lines!(ax, grid, pr_g.ci_lb; color = :black, linestyle = :dash, linewidth = 1, label = "Transformed interval")
CM.lines!(ax, grid, pr_g.ci_ub; color = :black, linestyle = :dash, linewidth = 1)
CM.lines!(ax, grid, dm_g.tab.coef; color = :black, linewidth = 2, label = "Estimate")
CM.hlines!(ax, [1.0]; color = :gray)
CM.axislegend(ax; position = :rt, framevisible = false)
CM.save("deltamethod-band_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`deltamethod.R`, `deltamethod.py`, `deltamethod.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`. In Python the function receives the coefficient vector as an array and indexes it from 0 (`b[0]`, `b[1]`); in R and Julia the first coefficient is `b[1]`. A function that returns an array (Part C and D) gives several transformed values at once. Printing a result uses the `print()` method in R, the `print` of the object in Python, and `print_deltamethod(stdout, x)` in Julia.

## Results

Part A. The average risk ratio is 0.4894. The delta-method standard error is 0.0880 and the delta interval is 0.3170 to 0.6619; the interval that `predict(transf = exp)` returns is 0.3441 to 0.6962. The two intervals differ because the delta interval is symmetric around the estimate on the risk ratio scale, while the transformed interval is symmetric on the log scale and therefore skewed on the ratio scale. By hand, exp(b) times se(b) gives the same standard error as the delta method, which is the first-order formula for a single coefficient.

### A. Average risk ratio, exp(b), from the intercept-only model

| A. Average risk ratio, exp(b), from the intercept-only model | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.489421 | 0.489421 | 0.489421 | 1.7e-16 | ok |
| Standard error | 0.0879888 | 0.0879888 | 0.0879888 | 7.3e-15 | ok |
| z value | 5.56231 | 5.56231 | 5.56231 | 8.3e-14 | ok |
| p value | 2.66232e-08 | 2.66232e-08 | 2.66232e-08 | 7.0e-20 | ok |
| CI lower | 0.316966 | 0.316966 | 0.316966 | 1.4e-14 | ok |
| CI upper | 0.661876 | 0.661876 | 0.661876 | 1.5e-14 | ok |
| By hand: exp(b) times se(b) | 0.0879888 | 0.0879888 | 0.0879888 | 1.4e-17 | ok |
| predict(transf = exp): estimate | 0.489421 | 0.489421 | 0.489421 | 1.7e-16 | ok |
| predict(transf = exp): CI lower | 0.344074 | 0.344074 | 0.344074 | 6.1e-16 | ok |
| predict(transf = exp): CI upper | 0.696166 | 0.696166 | 0.696166 | 5.6e-16 | ok |

Part B. At latitude 30 the predicted risk ratio is 0.5371, with a first-order standard error of 0.0574 (interval 0.4245 to 0.6497); the second-order standard error is 0.0576. `predict` gives the interval 0.4355 to 0.6623. The function is smooth and the coefficients are estimated well enough that the second-order term barely matters here.

### B. Predicted risk ratio at absolute latitude 30

| B. Predicted risk ratio at absolute latitude 30 | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| Order 1: estimate | 0.537092 | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Order 1: standard error | 0.0574298 | 0.0574298 | 0.0574298 | 8.4e-11 | ok |
| Order 1: z value | 9.35215 | 9.35215 | 9.35215 | 1.5e-09 | ok |
| Order 1: p value | 8.58839e-21 | 8.58839e-21 | 8.58839e-21 | 1.1e-27 | ok |
| Order 1: ci lower | 0.424532 | 0.424532 | 0.424532 | 1.7e-10 | ok |
| Order 1: ci upper | 0.649653 | 0.649653 | 0.649653 | 1.7e-10 | ok |
| Order 2: estimate | 0.537092 | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Order 2: standard error | 0.0575937 | 0.0575937 | 0.0575937 | 2.1e-10 | ok |
| Order 2: z value | 9.32553 | 9.32553 | 9.32553 | 3.7e-09 | ok |
| Order 2: p value | 1.10428e-20 | 1.10428e-20 | 1.10428e-20 | 3.6e-27 | ok |
| Order 2: ci lower | 0.424211 | 0.424211 | 0.424211 | 4.2e-10 | ok |
| Order 2: ci upper | 0.649974 | 0.649974 | 0.649974 | 4.2e-10 | ok |
| predict(transf = exp): estimate | 0.537092 | 0.537092 | 0.537092 | 5.6e-16 | ok |
| predict(transf = exp): CI lower | 0.435544 | 0.435544 | 0.435544 | 8.9e-16 | ok |
| predict(transf = exp): CI upper | 0.662316 | 0.662316 | 0.662316 | 1.1e-16 | ok |

Part C. Standard errors of the three risk-ratio quantities are 0.0963, 0.0496 and 0.0804. The latitude at which the fitted log risk ratio is zero is 8.64 degrees, with a first-order standard error of 6.69 (interval -4.5 to 21.8) and a second-order standard error of 7.03 (interval -5.1 to 22.4). The interval is very wide because the slope is only about four standard errors from zero, so the ratio -b1/b2 is poorly determined.

### C. Three transformed quantities at once, and the latitude with no effect

| C. Three transformed quantities at once, and the latitude with no effect | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| RR at latitude 20: estimate | 0.718515 | 0.718515 | 0.718515 | 4.4e-16 | ok |
| RR at latitude 20: standard error | 0.0962684 | 0.0962684 | 0.0962684 | 9.9e-11 | ok |
| RR at latitude 40: estimate | 0.401478 | 0.401478 | 0.401478 | 3.9e-16 | ok |
| RR at latitude 40: standard error | 0.0496127 | 0.0496127 | 0.0496127 | 1.5e-09 | ok |
| RR ratio, 40 versus 20: estimate | 0.558761 | 0.558761 | 0.558761 | 5.6e-16 | ok |
| RR ratio, 40 versus 20: standard error | 0.0804119 | 0.0804119 | 0.0804119 | 1.3e-10 | ok |
| Covariance of RR at 20 and RR at 40 | 0.00180461 | 0.00180461 | 0.00180461 | 1.7e-10 | ok |
| Covariance of RR at 20 and the ratio | -0.00469547 | -0.00469547 | -0.00469547 | 5.8e-12 | ok |
| Latitude at which log RR is 0, order 1: estimate | 8.64089 | 8.64089 | 8.64089 | 8.2e-15 | ok |
| Latitude at which log RR is 0, order 1: standard error | 6.69112 | 6.69112 | 6.69112 | 4.5e-07 | ok |
| Latitude at which log RR is 0, order 1: CI lower | -4.47346 | -4.47347 | -4.47347 | 1.3e-06 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 1: CI upper | 21.7552 | 21.7553 | 21.7553 | 2.7e-07 | ok |
| Latitude at which log RR is 0, order 2: estimate | 8.64089 | 8.64089 | 8.64089 | 8.2e-15 | ok |
| Latitude at which log RR is 0, order 2: standard error | 7.03038 | 7.03024 | 7.03024 | 2.0e-05 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 2: CI lower | -5.1384 | -5.13813 | -5.13813 | 5.2e-05 | DIFFERENCE over 1e-6 |
| Latitude at which log RR is 0, order 2: CI upper | 22.4202 | 22.4199 | 22.4199 | 1.2e-05 | DIFFERENCE over 1e-6 |

Part D. At latitude 10 the delta-method band has width 0.703 and the transformed interval 0.719; at latitude 55 the widths are 0.205 and 0.210. The two bands are close but not the same: the delta band is symmetric around the estimate on the risk ratio scale, while the transformed interval is skewed upwards, and it can never go below zero.

### D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval

| D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| Estimate at latitude 10 | 0.96122 | 0.96122 | 0.96122 | 1.9e-15 | ok |
| Delta-method standard error at latitude 10 | 0.179376 | 0.179376 | 0.179376 | 4.9e-12 | ok |
| Delta-method CI lower at latitude 10 | 0.609649 | 0.609649 | 0.609649 | 9.7e-12 | ok |
| Delta-method CI upper at latitude 10 | 1.31279 | 1.31279 | 1.31279 | 7.4e-12 | ok |
| Transformed CI lower at latitude 10 | 0.666772 | 0.666772 | 0.666772 | 7.8e-16 | ok |
| Transformed CI upper at latitude 10 | 1.3857 | 1.3857 | 1.3857 | 1.4e-15 | ok |
| Estimate at latitude 30 | 0.537092 | 0.537092 | 0.537092 | 5.6e-16 | ok |
| Delta-method standard error at latitude 30 | 0.0574298 | 0.0574298 | 0.0574298 | 8.4e-11 | ok |
| Delta-method CI lower at latitude 30 | 0.424532 | 0.424532 | 0.424532 | 1.7e-10 | ok |
| Delta-method CI upper at latitude 30 | 0.649653 | 0.649653 | 0.649653 | 1.7e-10 | ok |
| Transformed CI lower at latitude 30 | 0.435544 | 0.435544 | 0.435544 | 8.9e-16 | ok |
| Transformed CI upper at latitude 30 | 0.662316 | 0.662316 | 0.662316 | 1.1e-16 | ok |
| Estimate at latitude 55 | 0.259467 | 0.259467 | 0.259467 | 5.0e-16 | ok |
| Delta-method standard error at latitude 55 | 0.0521798 | 0.0521798 | 0.0521798 | 8.0e-09 | ok |
| Delta-method CI lower at latitude 55 | 0.157196 | 0.157196 | 0.157196 | 1.6e-08 | ok |
| Delta-method CI upper at latitude 55 | 0.361737 | 0.361737 | 0.361737 | 1.6e-08 | ok |
| Transformed CI lower at latitude 55 | 0.174945 | 0.174945 | 0.174945 | 6.9e-16 | ok |
| Transformed CI upper at latitude 55 | 0.384823 | 0.384823 | 0.384823 | 5.0e-16 | ok |

![Risk ratio against latitude with the delta-method band, R](deltamethod-band_R.png)

![Risk ratio against latitude with the delta-method band, Python](deltamethod-band_Python.png)

![Risk ratio against latitude with the delta-method band, Julia](deltamethod-band_Julia.png)

Part E. Passing the coefficient vector and covariance matrix gives the same standard error at latitude 30 as passing the model (largest difference 0e+00 in Python and Julia). In Python the vector has to be converted with `np.asarray()` first, see the section on what is not yet available.

## Compared with R

The tables set the R value beside the Python and Julia value for 59 quantities. The check column uses the scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6. The largest scaled difference is 5.2e-05, and 4 quantities exceed the tolerance.

Almost all quantities agree to better than 1e-6, most to 1e-8 or better, so the Python and Julia versions of `deltamethod()` reproduce the hand-made R computation of the same formula (not R's own `deltamethod()`, which could not be run). The exceptions all come from one function, -b1/b2, the ratio of two coefficients that is evaluated near a small slope. There the three languages use different numerical derivatives: the R snippet uses `numDeriv`, whose result for this function matches the exact closed-form derivative (standard errors 6.691120249 and 7.030377539); Python and Julia use central finite differences of accuracy order 4 (their source describes this as a stand-in for the `calculus` derivatives; we did not run `calculus`, so whether it would give the same numbers here is untested), and return 6.691123 and 6.691123 (order 1) and 7.030240 and 7.030240 (order 2). Python and Julia agree with each other to 4e-14 (order 1) and 4e-12 (order 2), and are off from the exact values by 3.0e-06 (order 1) and 1.4e-04 (order 2). In relative terms the order-2 standard error is off by 2.0e-05. The deviation is small, but it is a real gap: the closed-form value is the more accurate one here, so these Python and Julia finite-difference results are possibly slightly inaccurate for a ratio of coefficients with a small denominator. We did not test why (the step size of the finite differences is one candidate, but this is untested), and we could not run R's own `deltamethod()` (`calculus` is not installed, see below), so we do not know whether R's function shows the same gap. The comparison is against hand-made R code, not against R's function.

## How to read it

- **First order.** The variance is J V J', with J the gradient (one row per transformed value) and V the covariance matrix of the coefficients. For one coefficient it reduces to the familiar rule: the standard error of exp(b) is exp(b) times the standard error of b.
- **Second order.** Adding a curvature term, half the trace of H V H V for the Hessian H, matters when the function bends strongly over the range of plausible coefficients. It changed the standard error at latitude 30 from 0.0574 to 0.0576 and the one of the zero crossing from 6.69 to 7.03.
- **Intervals.** A delta interval is estimate plus or minus 1.96 standard errors on the new scale. Prefer the transformed interval from `predict` when the transformation is monotone and only one coefficient is involved, since it respects the range of the new scale; use the delta method when several coefficients enter, or when you need the covariance between the transformed values.
- **Ratios of coefficients.** The delta method is least trustworthy for a ratio whose denominator might be near zero. A profile-likelihood or bootstrap interval is a safer way to report the zero-crossing latitude here.
- **The covariance matrix is part of the result.** `vcov()` of the result returns it, and `coef()` returns the transformed values. Tested in Python and Julia; not tested in R, because R's `deltamethod()` could not be run here.

## Not yet available

- **R side, this machine:** R's own `deltamethod()` was called for real (`probe_R.R`, output in `probe_R.txt`) and stopped with "Please install the 'calculus' package to use this function", both when given the model and when given a coefficient vector with its covariance matrix. The R numbers on this page therefore come from the hand-made function shown above, which uses the same formula with `numDeriv` derivatives. The page does not show R's own output, and we did not install `calculus`.
- **Python:** `deltamethod(coef(res), vcov(res), fun)` fails with "Cannot extract coefficients via coef() from 'x'", because the named vector returned by `coef()` is treated as a model object. Converting with `np.asarray(coef(res), float)` works. In Julia `coef()` returns a plain vector and the call runs as it is (tested, `probe_Julia.jl`). For R we could only test the start of the path: `coef()` gives a named numeric vector and metafor's internal vector check accepts it, but the full call stops at the missing `calculus` package, so whether R accepts it end to end is untested. The Python test is in `probe_Python.py`.
- Nothing else needed for this page is missing in Python and Julia: `coef()`, `vcov()` and `se()` on the result, second-order variances and vector-valued functions all run there (tested). None of this is tested in R, for the reason above.

## Credit

Inspired by the documentation of `deltamethod()` in the metafor package (function manual: https://wviechtb.github.io/metafor/reference/deltamethod.html); see it for the R version. Data: the BCG vaccine trials of Colditz et al. (1994).
