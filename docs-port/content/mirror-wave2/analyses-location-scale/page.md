# Location-scale models: predictors of heterogeneity

## Description

A meta-regression asks whether a study characteristic predicts the size of the effect. A location-scale model asks a second question as well:
does a study characteristic predict how much the true effects differ from each other? The model has two parts.

- **Location**: the mean of the true effects, `mu_i = x_i' beta`, exactly as in a meta-regression.
- **Scale**: the heterogeneity variance, `log(tau^2_i) = z_i' alpha`. The log link keeps every `tau^2_i` positive. A positive coefficient means more heterogeneity as the predictor rises;
  `exp(alpha)` is the factor by which `tau^2` changes for a one-unit increase.

In metafor the scale part is requested with the `scale` argument of `rma`. This page works through one data set, `dat.bangertdrowns2004` from the metadat companion packages:
48 studies of writing-to-learn interventions, with the standardized mean difference in academic achievement as the effect size (Bangert-Drowns, Hurley and Wilkinson, 2004).
The scale predictors are the sample size of the study and whether the intervention included prompts for metacognitive reflection (`meta`).
An earlier page of this documentation (different tau^2 across subgroups) treats the special case of one categorical predictor; here the predictor is continuous, and both parts get predictors.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the usual random-effects model, then the same model with `scale = ~ 1`. The single scale coefficient is `log(tau^2)`.
2. Add the logarithm of the sample size to the scale part.
3. Test the predictor: a likelihood ratio test with `anova` (both models are REML fits with the same location part, so the comparison is valid), and the Wald-type test `QS` that the fit reports.
4. Turn the coefficients into `tau^2` values at chosen sample sizes with `predict(..., newscale = ..., transf = exp)`.
5. Check the Wald-type results against profile likelihood intervals (`confint`, `profile`) and a permutation test (`permutest`).
6. Put predictors in both parts: prompts for the mean; log sample size and prompts for the heterogeneity. Test the two scale slopes jointly with `anova(..., att = 2:3)`.
7. Refit with maximum likelihood and with t and F tests (`test = "knha"`).

In Python the data are a pandas `DataFrame` and formulas are strings; `np.log` and `np.exp` play the role of R's `log` and `exp`. In Julia the data are a DataFrames.jl table, formulas are strings, and `exp` is passed as the transformation.
The figures are drawn with base R graphics, matplotlib and Makie from the numbers that `predict` and `profile` return.

### R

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

### Python

```python
# Location-scale models: predictors of the amount of heterogeneity (48 studies of writing-to-learn interventions)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from scipy.stats import chi2
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.bangertdrowns2004"))   # yi = standardized mean difference, vi = sampling variance, ni = sample size, meta = 0/1, ...
dat = dat.assign(logn=np.log(dat["ni"]))

# The usual random-effects model: one tau^2 for all studies
res0 = mf.rma("yi", "vi", data=dat)
print(res0)

# The same model written as a location-scale model: log(tau^2) = alpha
res1 = mf.rma("yi", "vi", scale="~ 1", data=dat)
print(res1)
print(np.exp(res1.alpha))          # equals tau^2 of the usual model

# Scale part with a predictor: log(tau^2) = alpha1 + alpha2 * log(n)
res2 = mf.rma("yi", "vi", scale="~ logn", data=dat)
print(res2)

# Does the predictor improve the model? Likelihood ratio test, and the Wald-type test from the fit
lrt = mf.anova(res2, res1)
print(lrt)
print(pd.Series({"QS": float(res2.QS), "p": float(res2.QSp)}))

# tau^2 implied by the model at chosen sample sizes (exp undoes the log link)
sizes = np.array([25, 50, 100, 200, 400])
tau2_at = mf.predict(res2, newscale=np.log(sizes), transf=np.exp)
print(tau2_at)

# Profile likelihood: intervals for the scale coefficients and the profile of the slope
ci_a1 = mf.confint(res2, alpha=1)
ci_a2 = mf.confint(res2, alpha=2)
prof = mf.profile(res2, alpha=2, plot=False, progbar=False)

# Permutation test (1000 random permutations; the seed makes the run repeatable)
perm = mf.permutest(res2, iter=1000, seed=1234)
print(perm)

# Predictors in both parts: metacognitive prompts (meta) for the mean, log(n) and meta for the heterogeneity
res3 = mf.rma("yi", "vi", mods="~ meta", scale="~ logn + meta", data=dat)
print(res3)
wald3 = mf.anova(res3, att=[2, 3])                                   # joint test of the two scale slopes
tau2_meta = mf.predict(res3, newscale=np.column_stack([np.log([100, 100]), [0, 1]]), transf=np.exp)   # tau^2 at n = 100, without and with prompts
mean_meta = mf.predict(res3, newmods=[0, 1])                         # mean effect without and with prompts

# Other settings: maximum likelihood, and t and F tests
res2_ml = mf.rma("yi", "vi", scale="~ logn", data=dat, method="ML")
res2_knha = mf.rma("yi", "vi", scale="~ logn", data=dat, test="knha")

# Figure 1: tau^2 as a function of sample size, with a 95% band and the observed sample sizes
grid = np.geomspace(16, 550, 100)
band = mf.predict(res2, newscale=np.log(grid), transf=np.exp)
fig, ax = plt.subplots(figsize=(7, 4.8))
ax.fill_between(grid, np.ravel(band.ci_lb), np.ravel(band.ci_ub), color="0.85", lw=0)
ax.plot(grid, np.ravel(band.pred), color="black", lw=2, label="location-scale model")
ax.axhline(float(res0.tau2), color="black", ls="--", lw=1, label="usual model (one value)")
ax.plot(dat["ni"], np.full(len(dat), 0.002), "|", color="black", ms=10)
ax.set(xscale="log", yscale="log", ylim=(0.002, 1), xlabel="Sample size of the study (log scale)", ylabel=r"Estimated $\tau^2$ (log scale)")
ax.set_xticks([20, 50, 100, 200, 500], labels=["20", "50", "100", "200", "500"])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("tau2_by_n_Python.png", dpi=200)
plt.close(fig)

# Figure 2: profile likelihood of the slope for log(n)
est, lb, ub = np.asarray(ci_a2.random, float)[0]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(prof["alpha"], prof["ll"], "o-", color="black")
ax.axhline(float(mf.logLik(res2)) - chi2.ppf(0.95, df=1) / 2, ls="--", color="black", lw=1)
ax.axvline(est, color="black", lw=1)
for bound in (lb, ub):
    ax.axvline(bound, color="black", ls=":", lw=1)
ax.set(xlabel="Slope of log(n) in the scale part", ylabel="Restricted log-likelihood")
fig.tight_layout()
fig.savefig("profile_alpha_Python.png", dpi=200)
plt.close(fig)
```

### Julia

```julia
# Location-scale models: predictors of the amount of heterogeneity (48 studies of writing-to-learn interventions)
using Metafor, Metadat, DataFrames, CairoMakie

dat = DataFrame(dat_bangertdrowns2004())   # yi = standardized mean difference, vi = sampling variance, ni = sample size, meta = 0/1, ...
dat.logn = log.(dat.ni)

# The usual random-effects model: one tau^2 for all studies
res0 = rma(dat.yi, dat.vi)
res0

# The same model written as a location-scale model: log(tau^2) = alpha
res1 = rma(dat.yi, dat.vi; scale = "~ 1", data = dat)
res1
exp.(res1.alpha)                   # equals tau^2 of the usual model

# Scale part with a predictor: log(tau^2) = alpha1 + alpha2 * log(n)
res2 = rma(dat.yi, dat.vi; scale = "~ logn", data = dat)
res2

# Does the predictor improve the model? Likelihood ratio test, and the Wald-type test from the fit
lrt = anova(res2, res1)
lrt
(QS = res2.QS, p = res2.QSp)

# tau^2 implied by the model at chosen sample sizes (exp undoes the log link)
sizes = [25, 50, 100, 200, 400]
tau2_at = predict(res2; newscale = log.(sizes), transf = exp)
tau2_at

# Profile likelihood: intervals for the scale coefficients and the profile of the slope
ci_a1 = confint(res2; alpha = 1)
ci_a2 = confint(res2; alpha = 2)
prof  = profile(res2; alpha = 2, plot = false)

# Permutation test (1000 random permutations; the seed makes the run repeatable)
perm = permutest(res2; iter = 1000, seed = 1234)
perm["pval"], perm["pval.alpha"], perm["QSp"]

# Predictors in both parts: metacognitive prompts (meta) for the mean, log(n) and meta for the heterogeneity
res3 = rma(dat.yi, dat.vi; mods = "~ meta", scale = "~ logn + meta", data = dat)
res3
wald3 = anova(res3; att = 2:3)                                       # joint test of the two scale slopes
tau2_meta = predict(res3; newscale = [log(100) 0; log(100) 1], transf = exp)   # tau^2 at n = 100, without and with prompts
mean_meta = predict(res3; newmods = [0, 1])                          # mean effect without and with prompts

# Other settings: maximum likelihood, and t and F tests
res2_ml   = rma(dat.yi, dat.vi; scale = "~ logn", data = dat, method = "ML")
res2_knha = rma(dat.yi, dat.vi; scale = "~ logn", data = dat, test = "knha")

# Figure 1: tau^2 as a function of sample size, with a 95% band and the observed sample sizes
grid = exp.(range(log(16), log(550); length = 100))
band = predict(res2; newscale = log.(grid), transf = exp)
fig = Figure(size = (700, 480))
ax = Axis(fig[1, 1]; xscale = log10, yscale = log10, xlabel = "Sample size of the study (log scale)", ylabel = "Estimated τ² (log scale)",
          limits = (15, 600, 0.002, 1), xticks = [20, 50, 100, 200, 500], yticks = [0.002, 0.01, 0.05, 0.2, 1])
band!(ax, grid, vec(band.ci_lb), vec(band.ci_ub); color = (:grey, 0.3))
lines!(ax, grid, vec(band.pred); color = :black, linewidth = 2, label = "location-scale model")
hlines!(ax, res0.tau2; color = :black, linestyle = :dash, label = "usual model (one value)")
scatter!(ax, dat.ni, fill(0.0022, length(dat.ni)); marker = :vline, color = :black, markersize = 12)
axislegend(ax; position = :rt, framevisible = false)
save("tau2_by_n_Julia.png", fig; px_per_unit = 2)

# Figure 2: profile likelihood of the slope for log(n)
est, lb, ub = ci_a2.random[1, :]
fig = Figure(size = (700, 450))
ax = Axis(fig[1, 1]; xlabel = "Slope of log(n) in the scale part", ylabel = "Restricted log-likelihood")
scatterlines!(ax, prof.alpha, prof.ll; color = :black)
hlines!(ax, logLik(res2) - 3.841459 / 2; color = :black, linestyle = :dash)     # 3.841459: 95th percentile of chi-square with 1 df
vlines!(ax, est; color = :black)
vlines!(ax, [lb, ub]; color = :black, linestyle = :dot)
save("profile_alpha_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`location-scale.R`, `location-scale.py`, `location-scale.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The scripts `option_tests.*` try the options listed under "Not yet available", and `perm_check.*` save the 1000 permutation fits of each language for the comparison described below.

## Results

The usual model gives a mean effect of 0.222 and one heterogeneity variance, tau^2 = 0.0499. With the log of the sample size in the scale part, the slope is -0.966
(standard error 0.528): the estimated tau^2 falls from 0.203 for a study of 25 participants to 0.053 for 100 and 0.014 for 400. The evidence for this trend is weak.
The Wald-type test gives p = 0.067, the likelihood ratio test p = 0.077, the permutation test p = 0.056, and the profile likelihood interval for the slope
(-2.18 to 0.12) includes zero. The mean effect drops to 0.171, because the model now treats large studies as more consistent and gives them more weight.

### Usual model and the same model in location-scale form (48 studies)

| Usual model and the same model in location-scale form (48 studies) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Usual model: mean effect | 0.22193 | 0.22193 | 0.22193 | 2.8e-17 | ok |
| Usual model: standard error | 0.0460345 | 0.0460345 | 0.0460345 | 4.9e-17 | ok |
| Usual model: tau^2 | 0.0499411 | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| Usual model: restricted log-likelihood | -18.4943 | -18.4943 | -18.4943 | 2.1e-14 | ok |
| Scale intercept only: mean effect | 0.221929 | 0.221929 | 0.221929 | 4.6e-11 | ok |
| Scale intercept only: alpha | -2.99696 | -2.99696 | -2.99696 | 2.2e-09 | ok |
| Scale intercept only: standard error of alpha | 0.460314 | 0.460314 | 0.460314 | 5.7e-10 | ok |
| Scale intercept only: exp(alpha) | 0.0499386 | 0.0499386 | 0.0499386 | 1.1e-10 | ok |
| Scale intercept only: restricted log-likelihood | -18.4943 | -18.4943 | -18.4943 | 2.5e-14 | ok |

### Heterogeneity modelled by log sample size

| Heterogeneity modelled by log sample size | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean effect | 0.170757 | 0.170757 | 0.170757 | 2.3e-11 | ok |
| Standard error | 0.0412009 | 0.0412009 | 0.0412009 | 2.5e-12 | ok |
| CI lower | 0.0900044 | 0.0900044 | 0.0900044 | 1.8e-11 | ok |
| CI upper | 0.251509 | 0.251509 | 0.251509 | 2.8e-11 | ok |
| Scale intercept: estimate | 1.51414 | 1.51414 | 1.51414 | 2.2e-09 | ok |
| Scale intercept: standard error | 2.35818 | 2.35818 | 2.35818 | 3.5e-08 | ok |
| Scale intercept: z value | 0.642079 | 0.642079 | 0.642079 | 8.6e-09 | ok |
| Scale intercept: p value | 0.520822 | 0.520822 | 0.520822 | 5.6e-09 | ok |
| Scale intercept: CI lower | -3.1078 | -3.1078 | -3.1078 | 6.6e-08 | ok |
| Scale intercept: CI upper | 6.13608 | 6.13608 | 6.13608 | 7.1e-08 | ok |
| Scale slope of log(n): estimate | -0.96586 | -0.96586 | -0.96586 | 4.7e-10 | ok |
| Scale slope of log(n): standard error | 0.527801 | 0.527801 | 0.527801 | 7.7e-09 | ok |
| Scale slope of log(n): z value | -1.82997 | -1.82997 | -1.82997 | 2.6e-08 | ok |
| Scale slope of log(n): p value | 0.0672542 | 0.0672542 | 0.0672542 | 3.9e-09 | ok |
| Scale slope of log(n): CI lower | -2.00033 | -2.00033 | -2.00033 | 1.6e-08 | ok |
| Scale slope of log(n): CI upper | 0.0686101 | 0.0686101 | 0.0686101 | 1.5e-08 | ok |
| Wald-type test of the slope (QS, 1 df) | 3.3488 | 3.3488 | 3.3488 | 9.5e-08 | ok |
| Wald-type test: p value | 0.0672542 | 0.0672542 | 0.0672542 | 3.9e-09 | ok |
| Likelihood ratio test against one tau^2 | 3.12763 | 3.12763 | 3.12763 | 4.5e-14 | ok |
| Likelihood ratio test: p value | 0.0769753 | 0.0769753 | 0.0769753 | 2.2e-15 | ok |
| Restricted log-likelihood | -16.9305 | -16.9305 | -16.9305 | 1.1e-14 | ok |

### tau^2 implied at chosen sample sizes

| tau^2 implied at chosen sample sizes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| n = 25: tau^2 | 0.202939 | 0.202939 | 0.202939 | 1.4e-10 | ok |
| n = 25: CI lower | 0.0483164 | 0.0483164 | 0.0483164 | 8.4e-10 | ok |
| n = 25: CI upper | 0.85239 | 0.85239 | 0.85239 | 1.6e-08 | ok |
| n = 50: tau^2 | 0.1039 | 0.1039 | 0.1039 | 3.7e-11 | ok |
| n = 50: CI lower | 0.0423655 | 0.0423655 | 0.0423655 | 2.5e-10 | ok |
| n = 50: CI upper | 0.254809 | 0.254809 | 0.254809 | 1.7e-09 | ok |
| n = 100: tau^2 | 0.0531938 | 0.0531938 | 0.0531938 | 6.2e-12 | ok |
| n = 100: CI lower | 0.0248668 | 0.0248668 | 0.0248668 | 8.2e-12 | ok |
| n = 100: CI upper | 0.113789 | 0.113789 | 0.113789 | 4.6e-11 | ok |
| n = 200: tau^2 | 0.0272338 | 0.0272338 | 0.0272338 | 7.8e-12 | ok |
| n = 200: CI lower | 0.00841268 | 0.00841268 | 0.00841268 | 7.4e-11 | ok |
| n = 200: CI upper | 0.0881619 | 0.0881619 | 0.0881619 | 7.2e-10 | ok |
| n = 400: tau^2 | 0.013943 | 0.013943 | 0.013943 | 8.5e-12 | ok |
| n = 400: CI lower | 0.00232409 | 0.00232409 | 0.00232409 | 4.6e-11 | ok |
| n = 400: CI upper | 0.0836482 | 0.0836482 | 0.0836482 | 1.6e-09 | ok |

### Profile likelihood and permutation test for the scale part

| Profile likelihood and permutation test for the scale part | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Scale intercept: profile CI lower | -3.67051 | -3.67051 | -3.67051 | 3.8e-06 | DIFFERENCE over 1e-6 |
| Scale intercept: profile CI upper | 6.5433 | 6.5433 | 6.5433 | 1.1e-14 | ok |
| Scale slope: profile CI lower | -2.17704 | -2.17704 | -2.17704 | 6.3e-14 | ok |
| Scale slope: profile CI upper | 0.119595 | 0.119595 | 0.119595 | 4.2e-15 | ok |
| Log-likelihood with the slope fixed at -2.325 | -19.2025 | -19.2025 | -19.2025 | 4.8e-08 | ok |
| Log-likelihood with the slope fixed at -1.610 | -17.5942 | -17.5942 | -17.5942 | 1.9e-08 | ok |
| Log-likelihood with the slope fixed at -0.894 | -16.9397 | -16.9397 | -16.9397 | 1.5e-10 | ok |
| Log-likelihood with the slope fixed at -0.179 | -18.0048 | -18.0048 | -18.0048 | 2.8e-08 | ok |
| Log-likelihood with the slope fixed at 0.394 | -19.7145 | -19.7145 | -19.7145 | 6.2e-08 | ok |
| Permutation p value: mean effect | 0.001 | 0.001 | 0.001 | 0 | ok |
| Permutation p value: scale intercept | 0.761 | 0.76 | 0.760761 | 1.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value: scale slope | 0.056 | 0.056 | 0.0560561 | 5.6e-05 | DIFFERENCE over 1e-6 |
| Permutation p value: test of the scale slope (QS) | 0.056 | 0.056 | 0.0560561 | 5.6e-05 | DIFFERENCE over 1e-6 |

### Predictors in both parts (46 studies with complete data)

| Predictors in both parts (46 studies with complete data) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean part: intercept (no prompts) | 0.0890324 | 0.0890324 | 0.0890324 | 6.2e-12 | ok |
| Mean part: slope of prompts | 0.175679 | 0.175679 | 0.175679 | 4.1e-11 | ok |
| Mean part: standard error of the slope | 0.0900305 | 0.0900305 | 0.0900305 | 7.8e-12 | ok |
| Mean part: p value of the slope | 0.0510176 | 0.0510176 | 0.0510176 | 3.4e-11 | ok |
| Scale part: intercept | 0.729505 | 0.729505 | 0.729505 | 1.9e-09 | ok |
| Scale part: standard error of the intercept | 3.19022 | 3.19022 | 3.19022 | 1.3e-07 | ok |
| Scale part: p value of the intercept | 0.819126 | 0.819126 | 0.819126 | 7.1e-09 | ok |
| Scale part: slope of log(n) | -1.05237 | -1.05237 | -1.05237 | 4.7e-10 | ok |
| Scale part: standard error of the slope of log(n) | 0.681531 | 0.681531 | 0.681531 | 2.4e-08 | ok |
| Scale part: p value of the slope of log(n) | 0.122556 | 0.122556 | 0.122556 | 1.3e-08 | ok |
| Scale part: slope of prompts | 1.84389 | 1.84389 | 1.84389 | 2.9e-10 | ok |
| Scale part: standard error of the slope of prompts | 1.05962 | 1.05962 | 1.05962 | 1.7e-08 | ok |
| Scale part: p value of the slope of prompts | 0.0818351 | 0.0818351 | 0.0818351 | 4.9e-09 | ok |
| Joint test of the two scale slopes (QS, 2 df) | 5.12365 | 5.12365 | 5.12365 | 1.7e-07 | ok |
| Joint test: p value | 0.0771638 | 0.0771638 | 0.0771638 | 6.6e-09 | ok |
| Mean effect without prompts | 0.0890324 | 0.0890324 | 0.0890324 | 6.2e-12 | ok |
| Mean effect without prompts: CI lower | 0.00741866 | 0.00741866 | 0.00741866 | 2.0e-12 | ok |
| Mean effect without prompts: CI upper | 0.170646 | 0.170646 | 0.170646 | 1.2e-11 | ok |
| Mean effect with prompts | 0.264712 | 0.264712 | 0.264712 | 4.7e-11 | ok |
| Mean effect with prompts: CI lower | 0.108263 | 0.108263 | 0.108263 | 3.3e-11 | ok |
| Mean effect with prompts: CI upper | 0.42116 | 0.42116 | 0.42116 | 6.2e-11 | ok |
| tau^2 at n = 100 without prompts | 0.0162956 | 0.0162956 | 0.0162956 | 4.1e-12 | ok |
| tau^2 at n = 100 without prompts: CI lower | 0.00261017 | 0.00261017 | 0.00261017 | 7.2e-11 | ok |
| tau^2 at n = 100 without prompts: CI upper | 0.101736 | 0.101736 | 0.101736 | 2.8e-09 | ok |
| tau^2 at n = 100 with prompts | 0.103006 | 0.103006 | 0.103006 | 4.2e-12 | ok |
| tau^2 at n = 100 with prompts: CI lower | 0.0383383 | 0.0383383 | 0.0383383 | 8.0e-11 | ok |
| tau^2 at n = 100 with prompts: CI upper | 0.276754 | 0.276754 | 0.276754 | 5.6e-10 | ok |

### Other settings for the log(n) model

| Other settings for the log(n) model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Maximum likelihood: mean effect | 0.167765 | 0.167765 | 0.167765 | 1.1e-11 | ok |
| Maximum likelihood: standard error | 0.0402434 | 0.0402434 | 0.0402434 | 4.0e-12 | ok |
| Maximum likelihood: CI lower | 0.0888896 | 0.0888896 | 0.0888896 | 3.3e-12 | ok |
| Maximum likelihood: CI upper | 0.246641 | 0.246641 | 0.246641 | 1.9e-11 | ok |
| Maximum likelihood: scale slope | -1.02521 | -1.02521 | -1.02521 | 2.3e-10 | ok |
| Maximum likelihood: standard error of the slope | 0.539062 | 0.539062 | 0.539062 | 2.2e-09 | ok |
| Maximum likelihood: p value of the slope | 0.0571917 | 0.0571917 | 0.0571917 | 9.5e-10 | ok |
| Maximum likelihood: slope CI lower | -2.08175 | -2.08175 | -2.08175 | 4.5e-09 | ok |
| Maximum likelihood: slope CI upper | 0.0313309 | 0.0313309 | 0.0313309 | 4.0e-09 | ok |
| t and F tests: mean effect | 0.170757 | 0.170757 | 0.170757 | 2.3e-11 | ok |
| t and F tests: standard error | 0.0416441 | 0.0416441 | 0.0416441 | 4.1e-12 | ok |
| t and F tests: CI lower | 0.0869797 | 0.0869797 | 0.0869797 | 1.5e-11 | ok |
| t and F tests: CI upper | 0.254534 | 0.254534 | 0.254534 | 3.2e-11 | ok |
| t and F tests: scale slope | -0.96586 | -0.96586 | -0.96586 | 4.7e-10 | ok |
| t and F tests: standard error of the slope | 0.527801 | 0.527801 | 0.527801 | 7.7e-09 | ok |
| t and F tests: p value of the slope | 0.0737386 | 0.0737386 | 0.0737386 | 3.9e-09 | ok |
| t and F tests: slope CI lower | -2.02827 | -2.02827 | -2.02827 | 1.6e-08 | ok |
| t and F tests: slope CI upper | 0.0965475 | 0.0965474 | 0.0965475 | 1.5e-08 | ok |

![Estimated tau^2 against sample size, R](tau2_by_n_R.png)

![Estimated tau^2 against sample size, Python](tau2_by_n_Python.png)

![Estimated tau^2 against sample size, Julia](tau2_by_n_Julia.png)

The line is the tau^2 implied by the location-scale model, the grey band its 95% interval, and the dashed line the single tau^2 of the usual model. The ticks mark the sample sizes of the 48 studies.

![Profile likelihood of the scale slope, R](profile_alpha_R.png)

![Profile likelihood of the scale slope, Python](profile_alpha_Python.png)

![Profile likelihood of the scale slope, Julia](profile_alpha_Julia.png)

The solid vertical line is the estimate, the dotted lines are the 95% profile likelihood limits, and the dashed line is the log-likelihood at which the limits are read off.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 103 quantities. 4 of them differ from R by more than 1e-6 (the tolerance of the check column); the largest difference is 1.0e-03.
All model fits, tests, predictions and profile values agree to better than 1e-6. The differences are in two places.

- **Lower profile limit of the scale intercept.** R gives -3.670512; Python and Julia both give -3.670508, a difference of 3.8e-06. The limit is found by a root search on a flat
  part of the profile, and the searches stop at slightly different points. The other three limits agree to better than 1e-6.
- **Permutation p values of the scale part.** All three languages run the same 1000 permutations (the `seed` argument reproduces the R draws in Python and in Julia), and the 1000 refitted scale coefficients agree with R to
  1.7e-06 (Python) and 1.2e-06 (Julia). In permutation number 590 the permuted data give a slope of almost exactly zero (-0.000036) and a nearly singular Hessian.
  R still returns a test statistic for the intercept there (-2.984); Python and Julia return none for that permutation. R therefore counts 761 of 1000 permutations as at least as extreme for the scale intercept,
  Python counts 760 of 1000 (0.760) and Julia 760 of the 999 with a statistic (0.7608). For the slope the counts are the same (56), so R and Python give 0.056 and Julia gives 56/999 = 0.0561.
  In 22 (Python) and 20 (Julia) other permutations with a slope close to zero, the intercept statistic differs from R by more than 1e-4 (at most 0.012 and 0.009), again because of the near-singular Hessian; none of these changes a count.
  The p value of interest, the one for the slope, is 0.056 in all three to the precision a permutation test has.

## How to read it

- **What the slope means.** With `log(tau^2) = a1 + a2 * log(n)`, tau^2 is proportional to `n` raised to the power `a2`. The estimate, -0.97, is close to -1, the value at which tau^2 is inversely
  proportional to the sample size, as the sampling variance already is. Small studies would then be more variable in their true effects as well as in their sampling error. The interval is wide (-2.18 to 0.12), so this is a suggestion.
- **Why the mean changes.** The weight of a study is `1 / (v_i + tau^2_i)`. Under the usual model every study gets the same tau^2 added; under the location-scale model large studies get a smaller one and so relatively more weight.
  The large studies here have smaller effects, and the mean moves from 0.222 to 0.171. A scale predictor can therefore change the conclusion about the mean, and that deserves a look whenever the predictor is related to the effects.
- **Wald, likelihood ratio, permutation.** Scale coefficients are estimated on the log scale from few studies, and their sampling distribution is far from normal: compare the symmetric Wald interval for the slope
  (-2.00 to 0.07) with the profile interval (-2.18 to 0.12). Prefer the profile interval and the likelihood ratio or permutation test.
- **Both parts.** Studies with metacognitive prompts have a larger mean effect (0.265 against 0.089) and, at a sample size of 100, a larger estimated tau^2 (0.103 against 0.016), but the intervals overlap widely
  and the joint test of the two scale slopes gives p = 0.077. Two studies with a missing value for `meta` are dropped, so this model uses 46 studies and cannot be compared with the earlier ones by a likelihood ratio test.
- **How many studies are needed.** The scale part needs many more studies than the location part to be estimated well. With 48 studies even one scale predictor is estimated imprecisely; the three-coefficient scale model is shown for the method.
- **A value of zero.** The log link cannot represent tau^2 = 0 exactly. If the heterogeneity vanishes for some studies, the scale coefficients drift towards minus infinity and the fit may not converge.

## Not yet available

Each option below was tried in R, Python and Julia on the log(n) model (`option_tests.*`) when this page was written. "Python minus R" and "Julia minus R" give the largest absolute difference in the coefficients and standard errors. Three of the options listed as not implemented in the table (`link = "identity"`, `optbeta` and `randhet`) have been added to both packages since; the text below says what was checked afterwards. The table is the record of the run that made this page and was not re-run.

| Option | R | Python | Julia | Python minus R | Julia minus R |
|---|---|---|---|---|---|
| a transformation inside the formula, `scale = ~ log(ni)` | runs | runs | runs | 1.0e-08 | 3.5e-08 |
| `link = "identity"` (tau^2 linear in the predictors) | runs, but no standard errors for the scale part (Hessian could not be inverted) | not implemented when run (available since) | not implemented when run (available since) |  |  |
| `optbeta = TRUE` (undocumented R option) | runs | not implemented when run (available since) | not implemented when run (available since) |  |  |
| `randhet = TRUE` (undocumented R option) | runs | not implemented when run (available since) | not implemented when run (available since) |  |  |

- **`link = "identity"`** raised a "not implemented" error in Python and in Julia when this page was run. It is available in both now (with the default optimiser `nlminb`; another optimiser still raises a not-implemented error). A second person compared it with R on fresh cases: 28 cases for Python and 24 calls for Julia, equal to R, including R's own message "Error when trying to invert the Hessian." and the missing standard errors that go with it. R fits it for these data but reports no standard errors for the scale part.
- **`optbeta = TRUE`** was not available in either package when this page was run; it is now (checked against fresh R cases as for the identity link). It is an undocumented option of the R function; in R it changed the standard error of the mean effect here and left the scale coefficients as they were.
- **`randhet = TRUE`** was not available in either package when this page was run; it is now (checked against fresh R cases as for the identity link). It is also undocumented in R, where it switched the fit to maximum likelihood and added a variance parameter (printed as omega^2, estimated at zero here).
- **Permutation p values** follow R except in permutations where the permuted fit has a near-singular Hessian, as measured above: Python and Julia then return no test statistic for that permutation, and Julia divides by the number of permutations that have one.

Everything else on this page, including `predict` with `newscale`, `confint` and `profile` for the scale coefficients, `anova` with `att`, and transformations inside formulas, runs in all three languages.

## Credit

Inspired by the location-scale model examples of the metafor project (https://www.metafor-project.org/doku.php/metafor and the `rma` help page, https://wviechtb.github.io/metafor/reference/rma.uni.html); see the original for the R version. References: Viechtbauer, W. and Lopez-Lopez, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods, 13, 697-715.
Bangert-Drowns, R. L., Hurley, M. M. and Wilkinson, B. (2004). The effects of school-based writing-to-learn interventions on academic achievement: a meta-analysis. Review of Educational Research, 74, 29-58.
