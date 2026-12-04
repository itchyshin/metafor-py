# Numbers checked against R: Location-scale models: predictors of heterogeneity

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Location-scale models: predictors of heterogeneity</p>
```

This page is for readers who want to see how closely the numbers of [Location-scale models: predictors of heterogeneity](../../analyses/location-scale.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Location-scale models: predictors of heterogeneity](../../analyses/location-scale.md)

```{raw} html
<p class="count-line" data-n="104" data-big="1.0e-03" data-bad="2"><strong>Values listed on this page: 104</strong> (Python beside R, in the tables below). Largest difference 1.0e-03; 2 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Location-scale models: predictors of the amount of heterogeneity (48 studies of writing-to-learn interventions)
library(metafor)

dat <- dat.bangertdrowns2004       # yi = standardized mean difference, vi = sampling variance, ni = sample size, meta = 0/1, ...
dat$logn <- log(dat$ni)

# The usual random-effects model: one tau^2 for all studies
res0 <- rma(yi, vi, data = dat)
res0

# The same model written as a location-scale model: log(tau^2) = alpha
res1 <- rma(yi, vi, scale = ~ 1, data = dat)
res1
exp(res1$alpha)                    # equals tau^2 of the usual model

# Scale part with a predictor: log(tau^2) = alpha1 + alpha2 * log(n)
res2 <- rma(yi, vi, scale = ~ logn, data = dat)
res2

# Does the predictor improve the model? Likelihood ratio test, and the Wald-type test from the fit
lrt <- anova(res2, res1)
lrt
c(QS = res2$QS, p = res2$QSp)

# tau^2 implied by the model at chosen sample sizes (exp() undoes the log link)
sizes <- c(25, 50, 100, 200, 400)
tau2_at <- predict(res2, newscale = log(sizes), transf = exp)
tau2_at

# Profile likelihood: intervals for the scale coefficients and the profile of the slope
ci_a1 <- confint(res2, alpha = 1)
ci_a2 <- confint(res2, alpha = 2)
prof  <- profile(res2, alpha = 2, plot = FALSE)

# Permutation test (1000 random permutations; the seed makes the run repeatable)
perm <- permutest(res2, iter = 1000, seed = 1234)
perm

# Predictors in both parts: metacognitive prompts (meta) for the mean, log(n) and meta for the heterogeneity
res3 <- rma(yi, vi, mods = ~ meta, scale = ~ logn + meta, data = dat)
res3
wald3 <- anova(res3, att = 2:3)                                     # joint test of the two scale slopes
tau2_meta <- predict(res3, newscale = cbind(log(100), c(0, 1)), transf = exp)   # tau^2 at n = 100, without and with prompts
mean_meta <- predict(res3, newmods = c(0, 1))                       # mean effect without and with prompts

# Other settings: maximum likelihood, and t and F tests
res2_ml   <- rma(yi, vi, scale = ~ logn, data = dat, method = "ML")
res2_knha <- rma(yi, vi, scale = ~ logn, data = dat, test = "knha")

# Figure 1: tau^2 as a function of sample size, with a 95% band and the observed sample sizes
grid <- exp(seq(log(16), log(550), length.out = 100))
band <- predict(res2, newscale = log(grid), transf = exp)
png("tau2_by_n_R.png", width = 7, height = 4.8, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(grid, band$pred, type = "n", log = "xy", ylim = c(0.002, 1), las = 1, xlab = "Sample size of the study (log scale)",
     ylab = expression(paste("Estimated ", tau^2, " (log scale)")))
polygon(c(grid, rev(grid)), c(band$ci.lb, rev(band$ci.ub)), col = "grey85", border = NA)
lines(grid, band$pred, lwd = 2)
abline(h = res0$tau2, lty = 2)
rug(dat$ni)
legend("topright", c("location-scale model", "usual model (one value)"), lty = c(1, 2), lwd = c(2, 1), bty = "n")
dev.off()

# Figure 2: profile likelihood of the slope for log(n)
png("profile_alpha_R.png", width = 7, height = 4.5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(prof$alpha, prof$ll, type = "o", pch = 19, las = 1, xlab = "Slope of log(n) in the scale part", ylab = "Restricted log-likelihood")
abline(h = logLik(res2) - qchisq(0.95, df = 1) / 2, lty = 2)
abline(v = c(ci_a2$random[1, ]), lty = c(1, 3, 3))
dev.off()
```

## Python beside R

### Usual model and the same model in location-scale form (48 studies)

| Usual model and the same model in location-scale form (48 studies) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Usual model: mean effect | 0.22193 | 0.22193 | 2.8e-17 | ok |
| Usual model: standard error | 0.0460345 | 0.0460345 | 4.2e-17 | ok |
| Usual model: tau^2 | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| Usual model: restricted log-likelihood | -18.4943 | -18.4943 | 2.1e-14 | ok |
| Scale intercept only: mean effect | 0.221929 | 0.221929 | 1.6e-11 | ok |
| Scale intercept only: alpha | -2.99696 | -2.99696 | 8.0e-10 | ok |
| Scale intercept only: standard error of alpha | 0.460314 | 0.460314 | 2.1e-10 | ok |
| Scale intercept only: exp(alpha) | 0.0499386 | 0.0499386 | 4.0e-11 | ok |
| Scale intercept only: restricted log-likelihood | -18.4943 | -18.4943 | 7.1e-15 | ok |

### Heterogeneity modelled by log sample size

| Heterogeneity modelled by log sample size | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean effect | 0.170757 | 0.170757 | 3.7e-13 | ok |
| Standard error | 0.0412009 | 0.0412009 | 1.4e-12 | ok |
| CI lower | 0.0900044 | 0.0900044 | 2.4e-12 | ok |
| CI upper | 0.251509 | 0.251509 | 3.1e-12 | ok |
| Scale intercept: estimate | 1.51414 | 1.51414 | 1.1e-10 | ok |
| Scale intercept: standard error | 2.35818 | 2.35818 | 1.0e-08 | ok |
| Scale intercept: z value | 0.642079 | 0.642079 | 2.8e-09 | ok |
| Scale intercept: p value | 0.520822 | 0.520822 | 1.8e-09 | ok |
| Scale intercept: CI lower | -3.1078 | -3.1078 | 2.0e-08 | ok |
| Scale intercept: CI upper | 6.13608 | 6.13608 | 2.0e-08 | ok |
| Scale slope of log(n): estimate | -0.96586 | -0.96586 | 1.9e-12 | ok |
| Scale slope of log(n): standard error | 0.527801 | 0.527801 | 2.3e-09 | ok |
| Scale slope of log(n): z value | -1.82997 | -1.82997 | 7.9e-09 | ok |
| Scale slope of log(n): p value | 0.0672542 | 0.0672542 | 1.2e-09 | ok |
| Scale slope of log(n): CI lower | -2.00033 | -2.00033 | 4.5e-09 | ok |
| Scale slope of log(n): CI upper | 0.0686101 | 0.0686101 | 4.5e-09 | ok |
| Wald-type test of the slope (QS, 1 df) | 3.3488 | 3.3488 | 2.9e-08 | ok |
| Wald-type test: p value | 0.0672542 | 0.0672542 | 1.2e-09 | ok |
| Likelihood ratio test against one tau^2 | 3.12763 | 3.12763 | 1.2e-14 | ok |
| Likelihood ratio test: p value | 0.0769753 | 0.0769753 | 4.7e-16 | ok |
| Restricted log-likelihood | -16.9305 | -16.9305 | 1.1e-14 | ok |

### tau^2 implied at chosen sample sizes

| tau^2 implied at chosen sample sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| n = 25: tau^2 | 0.202939 | 0.202939 | 2.3e-11 | ok |
| n = 25: CI lower | 0.0483164 | 0.0483164 | 2.5e-10 | ok |
| n = 25: CI upper | 0.85239 | 0.85239 | 4.2e-09 | ok |
| n = 50: tau^2 | 0.1039 | 0.1039 | 1.2e-11 | ok |
| n = 50: CI lower | 0.0423655 | 0.0423655 | 7.3e-11 | ok |
| n = 50: CI upper | 0.254809 | 0.254809 | 3.8e-10 | ok |
| n = 100: tau^2 | 0.0531938 | 0.0531938 | 6.2e-12 | ok |
| n = 100: CI lower | 0.0248668 | 0.0248668 | 7.2e-12 | ok |
| n = 100: CI upper | 0.113789 | 0.113789 | 6.5e-12 | ok |
| n = 200: tau^2 | 0.0272338 | 0.0272338 | 3.2e-12 | ok |
| n = 200: CI lower | 0.00841268 | 0.00841268 | 2.5e-11 | ok |
| n = 200: CI upper | 0.0881619 | 0.0881619 | 2.4e-10 | ok |
| n = 400: tau^2 | 0.013943 | 0.013943 | 1.7e-12 | ok |
| n = 400: CI lower | 0.00232409 | 0.00232409 | 1.4e-11 | ok |
| n = 400: CI upper | 0.0836482 | 0.0836482 | 5.0e-10 | ok |

### Profile likelihood and permutation test for the scale part

| Profile likelihood and permutation test for the scale part | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Scale intercept: profile CI lower | -3.67051 | -3.67051 | 3.8e-06 | DIFFERENCE over 1e-6 |
| Scale intercept: profile CI upper | 6.5433 | 6.5433 | 1.8e-15 | ok |
| Scale slope: profile CI lower | -2.17704 | -2.17704 | 3.6e-15 | ok |
| Scale slope: profile CI upper | 0.119595 | 0.119595 | 4.2e-15 | ok |
| Log-likelihood with the slope fixed at -2.325 | -19.2025 | -19.2025 | 1.4e-08 | ok |
| Log-likelihood with the slope fixed at -1.610 | -17.5942 | -17.5942 | 5.2e-09 | ok |
| Log-likelihood with the slope fixed at -0.894 | -16.9397 | -16.9397 | 8.0e-11 | ok |
| Log-likelihood with the slope fixed at -0.179 | -18.0048 | -18.0048 | 8.7e-09 | ok |
| Log-likelihood with the slope fixed at 0.394 | -19.7145 | -19.7145 | 1.9e-08 | ok |
| Permutation p value: mean effect | 0.001 | 0.001 | 0 | ok |
| Permutation p value: scale intercept | 0.76 | 0.761 | 1.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value: scale slope | 0.056 | 0.056 | 0 | ok |
| Permutation p value: test of the scale slope (QS) | 0.056 | 0.056 | 0 | ok |

### Predictors in both parts (46 studies with complete data)

| Predictors in both parts (46 studies with complete data) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean part: intercept (no prompts) | 0.0890324 | 0.0890324 | 1.3e-12 | ok |
| Mean part: slope of prompts | 0.175679 | 0.175679 | 8.0e-12 | ok |
| Mean part: standard error of the slope | 0.0900305 | 0.0900305 | 1.2e-12 | ok |
| Mean part: p value of the slope | 0.0510176 | 0.0510176 | 7.5e-12 | ok |
| Scale part: intercept | 0.729505 | 0.729505 | 5.4e-10 | ok |
| Scale part: standard error of the intercept | 3.19022 | 3.19022 | 1.3e-07 | ok |
| Scale part: p value of the intercept | 0.819126 | 0.819126 | 7.1e-09 | ok |
| Scale part: slope of log(n) | -1.05237 | -1.05237 | 9.2e-11 | ok |
| Scale part: standard error of the slope of log(n) | 0.681531 | 0.681531 | 2.4e-08 | ok |
| Scale part: p value of the slope of log(n) | 0.122556 | 0.122556 | 1.3e-08 | ok |
| Scale part: slope of prompts | 1.84389 | 1.84389 | 1.1e-10 | ok |
| Scale part: standard error of the slope of prompts | 1.05962 | 1.05962 | 1.7e-08 | ok |
| Scale part: p value of the slope of prompts | 0.0818351 | 0.0818351 | 4.9e-09 | ok |
| Joint test of the two scale slopes (QS, 2 df) | 5.12365 | 5.12365 | 1.7e-07 | ok |
| Joint test: p value | 0.0771638 | 0.0771638 | 6.6e-09 | ok |
| Mean effect without prompts | 0.0890324 | 0.0890324 | 1.3e-12 | ok |
| Mean effect without prompts: CI lower | 0.00741866 | 0.00741866 | 2.0e-12 | ok |
| Mean effect without prompts: CI upper | 0.170646 | 0.170646 | 5.1e-13 | ok |
| Mean effect with prompts | 0.264712 | 0.264712 | 9.3e-12 | ok |
| Mean effect with prompts: CI lower | 0.108263 | 0.108263 | 6.3e-12 | ok |
| Mean effect with prompts: CI upper | 0.42116 | 0.42116 | 1.2e-11 | ok |
| tau^2 at n = 100 without prompts | 0.0162956 | 0.0162956 | 1.8e-12 | ok |
| tau^2 at n = 100 without prompts: CI lower | 0.00261017 | 0.00261017 | 7.2e-11 | ok |
| tau^2 at n = 100 without prompts: CI upper | 0.101736 | 0.101736 | 2.8e-09 | ok |
| tau^2 at n = 100 with prompts | 0.103006 | 0.103006 | 4.9e-13 | ok |
| tau^2 at n = 100 with prompts: CI lower | 0.0383383 | 0.0383383 | 7.8e-11 | ok |
| tau^2 at n = 100 with prompts: CI upper | 0.276754 | 0.276754 | 5.6e-10 | ok |

### Other settings for the log(n) model

| Other settings for the log(n) model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Maximum likelihood: mean effect | 0.167765 | 0.167765 | 1.1e-11 | ok |
| Maximum likelihood: standard error | 0.0402434 | 0.0402434 | 4.0e-12 | ok |
| Maximum likelihood: CI lower | 0.0888896 | 0.0888896 | 3.3e-12 | ok |
| Maximum likelihood: CI upper | 0.246641 | 0.246641 | 1.9e-11 | ok |
| Maximum likelihood: scale slope | -1.02521 | -1.02521 | 2.3e-10 | ok |
| Maximum likelihood: standard error of the slope | 0.539062 | 0.539062 | 2.2e-09 | ok |
| Maximum likelihood: p value of the slope | 0.0571917 | 0.0571917 | 9.5e-10 | ok |
| Maximum likelihood: slope CI lower | -2.08175 | -2.08175 | 4.5e-09 | ok |
| Maximum likelihood: slope CI upper | 0.0313309 | 0.0313309 | 4.0e-09 | ok |
| t and F tests: mean effect | 0.170757 | 0.170757 | 3.7e-13 | ok |
| t and F tests: standard error | 0.0416441 | 0.0416441 | 7.0e-14 | ok |
| t and F tests: CI lower | 0.0869797 | 0.0869797 | 2.3e-13 | ok |
| t and F tests: CI upper | 0.254534 | 0.254534 | 5.1e-13 | ok |
| t and F tests: scale slope | -0.96586 | -0.96586 | 1.9e-12 | ok |
| t and F tests: standard error of the slope | 0.527801 | 0.527801 | 2.3e-09 | ok |
| t and F tests: p value of the slope | 0.0737386 | 0.0737386 | 1.2e-09 | ok |
| t and F tests: slope CI lower | -2.02827 | -2.02827 | 4.6e-09 | ok |
| t and F tests: slope CI upper | 0.0965474 | 0.0965475 | 4.6e-09 | ok |

| Option | Python | R | Python minus R |
|---|---|---|---|
| a transformation inside the formula, `scale = ~ log(ni)` | runs | runs | 1.0e-08 |
| `link = "identity"` (tau^2 linear in the predictors) | not implemented when run (available since) | runs, but no standard errors for the scale part (Hessian could not be inverted) |  |
| `optbeta = TRUE` (undocumented R option) | not implemented when run (available since) | runs |  |
| `randhet = TRUE` (undocumented R option) | not implemented when run (available since) | runs |  |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Estimated tau^2 against sample size, R](../../analyses/location-scale_files/tau2_by_n_R.png)

![Profile likelihood of the scale slope, R](../../analyses/location-scale_files/profile_alpha_R.png)

## Summary of the check

*About the counts.* The tables on this page list 104 values. The text below may count saved quantities that are not all listed in a table (it names 103), so its numbers can differ from the 104 listed here.

The tables set the R 5.3-4 value beside the Python value for 103 quantities. 2 of them differ from R by more than 1e-6 (the tolerance of the check column); the largest difference is 1.0e-03.
All model fits, tests, predictions and profile values agree to better than 1e-6. The differences are in two places.

- **Lower profile limit of the scale intercept.** R gives -3.670512; Python gives -3.670508, a difference of 3.8e-06. The limit is found by a root search on a flat
  part of the profile, and the searches stop at slightly different points. The other three limits agree to better than 1e-6.
- **Permutation p values of the scale part.** Python runs the same 1000 permutations as R (the `seed` argument reproduces the R draws), and the 1000 refitted scale coefficients agree with R to
  1.7e-06. In permutation number 590 the permuted data give a slope of almost exactly zero (-0.000036) and a nearly singular Hessian.
  R still returns a test statistic for the intercept there (-2.984); Python returns none for that permutation. R therefore counts 761 of 1000 permutations as at least as extreme for the scale intercept,
  and Python 760 of 1000 (0.760). For the slope the counts are the same (56), so R and Python both give 0.056.
  In 22 other permutations with a slope close to zero, the intercept statistic differs from R by more than 1e-4 (at most 0.012), again because of the near-singular Hessian; none of these changes a count.
  The p value of interest, the one for the slope, is 0.056 in both to the precision a permutation test has.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
