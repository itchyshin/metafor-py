# Numbers checked against R: Selection models: step functions and smooth weight functions

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Selection models: step functions and smooth weight functions</p>
```

This page is for readers who want to see how closely the numbers of [Selection models: step functions and smooth weight functions](../../analyses/selection-models.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Selection models: step functions and smooth weight functions](../../analyses/selection-models.md)

```{raw} html
<p class="count-line" data-n="168" data-big="1.1e-09" data-bad="0"><strong>Values listed on this page: 168</strong> (Python beside R, in the tables below). Largest difference 1.1e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Selection models for publication bias: step functions and smooth weight functions
library(metafor)

# Part 1. 81 effects from studies of whether the colour red makes a person look more attractive
dat <- dat.lehmann2018                    # yi = standardized mean difference, vi = its sampling variance
res <- rma(yi, vi, data = dat, method = "ML")   # selection models are fitted by maximum likelihood
res

# Step functions: studies with a one-sided p value above a cutpoint are less likely to be published
sel1 <- selmodel(res, type = "stepfun", steps = 0.025)             # one cutpoint
sel2 <- selmodel(res, type = "stepfun", steps = c(0.025, 0.5))     # two cutpoints
sel1
sel2
anova(sel1, sel2)                         # does the second cutpoint improve the fit?

# Profile likelihood for the relative weight of the non-significant studies in the one-cutpoint model
ci_delta <- confint(sel1, delta = 2)
ci_tau2  <- confint(sel1, tau2 = TRUE)
prof <- profile(sel1, delta = 2, xlim = c(0.1, 2), steps = 20, plot = FALSE)

# The same step model with the weights forced to fall as p rises
sel3  <- selmodel(res, type = "stepfun", steps = c(0.025, 0.10, 0.5))
sel3d <- selmodel(res, type = "stepfun", steps = c(0.025, 0.10, 0.5), decreasing = TRUE)

# Smooth weight functions: the weight changes gradually with the p value
types  <- c("beta", "halfnorm", "negexp", "logistic", "power")
smooth <- lapply(types, function(type) selmodel(res, type = type))
names(smooth) <- types
smooth$halfnorm

# One table for all models
models <- c(list(none = res, step1 = sel1, step2 = sel2), smooth)
tab <- data.frame(estimate = sapply(models, function(m) m$beta[1]),
                  ci.lb    = sapply(models, function(m) m$ci.lb),
                  ci.ub    = sapply(models, function(m) m$ci.ub),
                  tau2     = sapply(models, function(m) m$tau2),
                  AIC      = sapply(models, AIC),
                  LRT.pval = sapply(models, function(m) if (is.null(m$LRTp)) NA else m$LRTp))
round(tab, 4)

# Estimated selection functions (plot() returns the curve; here they are drawn together)
pdf(NULL)
curves <- lapply(c(list(step2 = sel2), smooth[c("halfnorm", "negexp", "logistic", "power")]), plot)
invisible(dev.off())
cols <- c("black", "#1b6ca8", "#d95f02", "#2a9d5c", "#9b59b6")
png("selection_functions_R.png", width = 7.5, height = 5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(NA, xlim = c(0, 1), ylim = c(0, 1.05), xlab = "One-sided p value", ylab = "Relative likelihood of selection", las = 1)
for (i in seq_along(curves)) lines(curves[[i]]$xs, curves[[i]]$ys, col = cols[i], lwd = 2, type = if (i == 1) "s" else "l")
rug(sel1$pvals)
legend("topright", c("step (0.025, 0.5)", "half-normal", "negative exponential", "logistic", "power"), col = cols, lwd = 2, bty = "n")
dev.off()

# Profile likelihood of the weight parameter, with the 95% cut-off line
png("profile_delta_R.png", width = 7, height = 4.5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(prof$delta, prof$ll, type = "o", pch = 19, las = 1, xlab = "Relative weight of studies with p > 0.025", ylab = "Log-likelihood")
abline(h = logLik(sel1) - qchisq(0.95, df = 1) / 2, lty = 2)
abline(v = c(ci_delta$random[1, ]), lty = c(1, 3, 3))
dev.off()

# Part 2. Sensitivity analysis with fixed weights: 23 trials of practice facilitation
bas <- dat.baskerville2012
res_b <- rma(smd, sei = se, data = bas, method = "ML")
steps <- c(0.05, 0.10, 0.50, 1)
moderate <- selmodel(res_b, type = "stepfun", steps = steps, delta = c(1, 0.9, 0.7, 0.5))
severe   <- selmodel(res_b, type = "stepfun", steps = steps, delta = c(1, 0.7, 0.5, 0.3))
moderate
severe
sel_b <- selmodel(res_b, type = "stepfun", steps = 0.025)   # an estimated weight, for comparison
```

## Python beside R

### Red and attractiveness: no selection and step functions (81 effects)

| Red and attractiveness: no selection and step functions (81 effects) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| No selection: mean effect | 0.206854 | 0.206854 | 8.3e-17 | ok |
| No selection: CI lower | 0.119051 | 0.119051 | 4.3e-16 | ok |
| No selection: CI upper | 0.294657 | 0.294657 | 2.8e-16 | ok |
| No selection: tau^2 | 0.100869 | 0.100869 | 2.4e-16 | ok |
| No selection: log-likelihood | -45.3467 | -45.3467 | 1.4e-14 | ok |
| Effects with one-sided p of 0.025 or less | 25 | 25 | 0 | ok |
| One cutpoint: mean effect | 0.1328 | 0.1328 | 3.2e-14 | ok |
| One cutpoint: standard error | 0.0655245 | 0.0655245 | 2.0e-11 | ok |
| One cutpoint: CI lower | 0.00437388 | 0.00437388 | 4.0e-11 | ok |
| One cutpoint: CI upper | 0.261225 | 0.261225 | 4.0e-11 | ok |
| One cutpoint: tau^2 | 0.0811283 | 0.0811283 | 2.5e-14 | ok |
| One cutpoint: weight of interval 2 | 0.548454 | 0.548454 | 1.4e-13 | ok |
| One cutpoint: standard error of weight 2 | 0.249511 | 0.249511 | 8.4e-11 | ok |
| One cutpoint: test of the weights (LRT) | 1.76462 | 1.76462 | 4.4e-14 | ok |
| One cutpoint: p value of the test | 0.184049 | 0.184049 | 9.2e-15 | ok |
| One cutpoint: log-likelihood | -44.4644 | -44.4644 | 7.1e-15 | ok |
| One cutpoint: AIC | 94.9287 | 94.9287 | 1.1e-13 | ok |
| Two cutpoints: mean effect | 0.0725095 | 0.0725095 | 7.3e-11 | ok |
| Two cutpoints: standard error | 0.09004 | 0.09004 | 5.4e-11 | ok |
| Two cutpoints: CI lower | -0.103966 | -0.103966 | 3.2e-11 | ok |
| Two cutpoints: CI upper | 0.248985 | 0.248985 | 1.8e-10 | ok |
| Two cutpoints: tau^2 | 0.0841995 | 0.0841995 | 1.7e-12 | ok |
| Two cutpoints: weight of interval 2 | 0.50223 | 0.50223 | 4.6e-11 | ok |
| Two cutpoints: weight of interval 3 | 0.341002 | 0.341002 | 1.5e-11 | ok |
| Two cutpoints: standard error of weight 2 | 0.2337 | 0.2337 | 1.7e-10 | ok |
| Two cutpoints: standard error of weight 3 | 0.229157 | 0.229157 | 1.9e-10 | ok |
| Two cutpoints: test of the weights (LRT) | 2.71822 | 2.71822 | 3.1e-14 | ok |
| Two cutpoints: p value of the test | 0.256889 | 0.256889 | 3.7e-15 | ok |
| Two cutpoints: log-likelihood | -43.9876 | -43.9876 | 2.1e-14 | ok |
| Two cutpoints: AIC | 95.9751 | 95.9751 | 4.3e-14 | ok |
| Three cutpoints: mean effect | 0.0701209 | 0.0701209 | 8.1e-11 | ok |
| Three cutpoints: standard error | 0.0972526 | 0.0972526 | 1.5e-10 | ok |
| Three cutpoints: CI lower | -0.120491 | -0.120491 | 3.8e-10 | ok |
| Three cutpoints: CI upper | 0.260732 | 0.260732 | 2.2e-10 | ok |
| Three cutpoints: tau^2 | 0.0838447 | 0.0838447 | 7.1e-13 | ok |
| Three cutpoints: weight of interval 2 | 0.507125 | 0.507125 | 2.6e-13 | ok |
| Three cutpoints: weight of interval 3 | 0.493367 | 0.493367 | 2.6e-12 | ok |
| Three cutpoints: weight of interval 4 | 0.335251 | 0.335251 | 8.8e-13 | ok |
| Three cutpoints: test of the weights (LRT) | 2.72235 | 2.72235 | 4.4e-16 | ok |
| Three cutpoints: p value of the test | 0.436443 | 0.436443 | 3.3e-16 | ok |
| Three cutpoints: log-likelihood | -43.9855 | -43.9855 | 2.8e-14 | ok |
| Three cutpoints: AIC | 97.971 | 97.971 | 4.3e-14 | ok |
| Three cutpoints, decreasing: mean effect | 0.0698141 | 0.0698141 | 6.4e-12 | ok |
| Three cutpoints, decreasing: standard error | 0.0971306 | 0.0971306 | 1.7e-10 | ok |
| Three cutpoints, decreasing: CI lower | -0.120558 | -0.120558 | 3.4e-10 | ok |
| Three cutpoints, decreasing: CI upper | 0.260187 | 0.260187 | 3.3e-10 | ok |
| Three cutpoints, decreasing: tau^2 | 0.0838003 | 0.0838003 | 4.8e-12 | ok |
| Three cutpoints, decreasing: weight of interval 2 | 0.507763 | 0.507763 | 2.0e-11 | ok |
| Three cutpoints, decreasing: weight of interval 3 | 0.492275 | 0.492275 | 8.5e-11 | ok |
| Three cutpoints, decreasing: weight of interval 4 | 0.334509 | 0.334509 | 4.3e-11 | ok |
| Three cutpoints, decreasing: test of the weights (LRT) | 2.72228 | 2.72228 | 5.1e-12 | ok |
| Three cutpoints, decreasing: p value of the test | 0.436454 | 0.436454 | 8.5e-13 | ok |
| Three cutpoints, decreasing: log-likelihood | -43.9855 | -43.9855 | 2.5e-12 | ok |
| Three cutpoints, decreasing: AIC | 97.9711 | 97.9711 | 5.0e-12 | ok |
| Two against one cutpoint: LRT | 0.953598 | 0.953598 | 7.1e-14 | ok |
| Two against one cutpoint: p value | 0.328805 | 0.328805 | 1.5e-14 | ok |

### Profile likelihood for the one-cutpoint model

| Profile likelihood for the one-cutpoint model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Weight of studies with p > 0.025: estimate | 0.548454 | 0.548454 | 1.4e-13 | ok |
| Weight of studies with p > 0.025: CI lower | 0.222243 | 0.222243 | 1.8e-15 | ok |
| Weight of studies with p > 0.025: CI upper | 1.32834 | 1.32834 | 1.3e-14 | ok |
| tau^2: estimate | 0.0811283 | 0.0811283 | 2.5e-14 | ok |
| tau^2: CI lower | 0.0406534 | 0.0406534 | 3.2e-16 | ok |
| tau^2: CI upper | 0.14764 | 0.14764 | 6.9e-16 | ok |
| Log-likelihood with the weight fixed at 0.1 | -51.1165 | -51.1165 | 7.8e-14 | ok |
| Log-likelihood with the weight fixed at 0.5 | -44.485 | -44.485 | 7.1e-15 | ok |
| Log-likelihood with the weight fixed at 1 | -45.3467 | -45.3467 | 4.3e-14 | ok |
| Log-likelihood with the weight fixed at 1.5 | -46.952 | -46.952 | 3.6e-14 | ok |
| Log-likelihood with the weight fixed at 2 | -48.5848 | -48.5848 | 2.1e-14 | ok |

### Red and attractiveness: smooth weight functions

| Red and attractiveness: smooth weight functions | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Half-normal: mean effect | 0.0847758 | 0.0847758 | 3.5e-13 | ok |
| Half-normal: standard error | 0.0775717 | 0.0775717 | 1.7e-10 | ok |
| Half-normal: CI lower | -0.0672621 | -0.0672621 | 3.2e-10 | ok |
| Half-normal: CI upper | 0.236814 | 0.236814 | 3.3e-10 | ok |
| Half-normal: tau^2 | 0.128898 | 0.128898 | 1.6e-13 | ok |
| Half-normal: delta | 1.02889 | 1.02889 | 1.3e-12 | ok |
| Half-normal: standard error of delta | 0.493423 | 0.493423 | 7.4e-10 | ok |
| Half-normal: test of selection (LRT) | 1.65213 | 1.65213 | 4.9e-15 | ok |
| Half-normal: p value of the test | 0.198669 | 0.198669 | 4.2e-15 | ok |
| Half-normal: AIC | 95.0412 | 95.0412 | 4.3e-14 | ok |
| Negative exponential: mean effect | 0.111813 | 0.111813 | 9.7e-12 | ok |
| Negative exponential: standard error | 0.120092 | 0.120092 | 7.6e-13 | ok |
| Negative exponential: CI lower | -0.123563 | -0.123563 | 1.1e-11 | ok |
| Negative exponential: CI upper | 0.34719 | 0.34719 | 8.2e-12 | ok |
| Negative exponential: tau^2 | 0.110805 | 0.110805 | 2.1e-13 | ok |
| Negative exponential: delta | 0.744129 | 0.744129 | 1.0e-11 | ok |
| Negative exponential: standard error of delta | 0.815545 | 0.815545 | 2.6e-10 | ok |
| Negative exponential: test of selection (LRT) | 0.836074 | 0.836074 | 4.4e-16 | ok |
| Negative exponential: p value of the test | 0.360522 | 0.360522 | 2.8e-16 | ok |
| Negative exponential: AIC | 95.8573 | 95.8573 | 4.3e-14 | ok |
| Logistic: mean effect | 0.0993335 | 0.0993335 | 1.2e-12 | ok |
| Logistic: standard error | 0.122962 | 0.122962 | 1.7e-10 | ok |
| Logistic: CI lower | -0.141668 | -0.141668 | 3.3e-10 | ok |
| Logistic: CI upper | 0.340335 | 0.340335 | 3.3e-10 | ok |
| Logistic: tau^2 | 0.114737 | 0.114737 | 2.7e-13 | ok |
| Logistic: delta | 1.30606 | 1.30606 | 1.1e-11 | ok |
| Logistic: standard error of delta | 1.05481 | 1.05481 | 1.1e-09 | ok |
| Logistic: test of selection (LRT) | 1.01385 | 1.01385 | 6.0e-14 | ok |
| Logistic: p value of the test | 0.313982 | 0.313982 | 1.1e-14 | ok |
| Logistic: AIC | 95.6795 | 95.6795 | 4.3e-14 | ok |
| Power: mean effect | -0.257856 | -0.257856 | 5.3e-13 | ok |
| Power: standard error | 0.282852 | 0.282852 | 5.3e-10 | ok |
| Power: CI lower | -0.812236 | -0.812236 | 1.0e-09 | ok |
| Power: CI upper | 0.296524 | 0.296524 | 1.0e-09 | ok |
| Power: tau^2 | 0.2623 | 0.2623 | 6.1e-14 | ok |
| Power: delta | 0.589091 | 0.589091 | 8.9e-13 | ok |
| Power: standard error of delta | 0.207643 | 0.207643 | 2.9e-10 | ok |
| Power: test of selection (LRT) | 9.83306 | 9.83306 | 6.0e-14 | ok |
| Power: p value of the test | 0.00171403 | 0.00171403 | 5.2e-17 | ok |
| Power: AIC | 86.8603 | 86.8603 | 5.7e-14 | ok |
| Beta: mean effect | 0.525658 | 0.525658 | 2.2e-13 | ok |
| Beta: standard error | 0.38446 | 0.38446 | 1.1e-11 | ok |
| Beta: CI lower | -0.227871 | -0.227871 | 2.2e-11 | ok |
| Beta: CI upper | 1.27919 | 1.27919 | 2.1e-11 | ok |
| Beta: tau^2 | 0.535495 | 0.535495 | 5.3e-13 | ok |
| Beta: delta 1 | 1.31546 | 1.31546 | 8.1e-14 | ok |
| Beta: standard error of delta 1 | 0.0870372 | 0.0870372 | 1.8e-11 | ok |
| Beta: delta 2 | 1.52446 | 1.52446 | 9.1e-14 | ok |
| Beta: standard error of delta 2 | 0.206012 | 0.206012 | 1.0e-10 | ok |
| Beta: test of selection (LRT) | 22.6306 | 22.6306 | 6.8e-14 | ok |
| Beta: p value of the test | 1.21851e-05 | 1.21851e-05 | 2.5e-19 | ok |
| Beta: AIC | 76.0628 | 76.0628 | 1.4e-14 | ok |

### Estimated relative likelihood of selection at chosen p values

| Estimated relative likelihood of selection at chosen p values | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Step (0.025, 0.5), p near 0.025 | 1 | 1 | 0 | ok |
| Step (0.025, 0.5), p near 0.1 | 0.50223 | 0.50223 | 4.6e-11 | ok |
| Step (0.025, 0.5), p near 0.5 | 0.50223 | 0.50223 | 4.6e-11 | ok |
| Step (0.025, 0.5), p near 1 | 0.341002 | 0.341002 | 1.5e-11 | ok |
| Half-normal, p near 0.025 | 0.999356 | 0.999356 | 6.7e-16 | ok |
| Half-normal, p near 0.1 | 0.989743 | 0.989743 | 1.3e-14 | ok |
| Half-normal, p near 0.5 | 0.772798 | 0.772798 | 2.6e-13 | ok |
| Half-normal, p near 1 | 0.357404 | 0.357404 | 4.7e-13 | ok |
| Negative exponential, p near 0.025 | 0.98155 | 0.98155 | 2.5e-13 | ok |
| Negative exponential, p near 0.1 | 0.928219 | 0.928219 | 9.5e-13 | ok |
| Negative exponential, p near 0.5 | 0.689053 | 0.689053 | 3.5e-12 | ok |
| Negative exponential, p near 1 | 0.475148 | 0.475148 | 4.9e-12 | ok |
| Logistic, p near 0.025 | 0.983659 | 0.983659 | 1.4e-13 | ok |
| Logistic, p near 0.1 | 0.934725 | 0.934725 | 5.7e-13 | ok |
| Logistic, p near 0.5 | 0.68432 | 0.68432 | 2.6e-12 | ok |
| Logistic, p near 1 | 0.426294 | 0.426294 | 3.8e-12 | ok |
| Power, p near 0.025 | 0.985176 | 0.985176 | 2.2e-14 | ok |
| Power, p near 0.1 | 0.939753 | 0.939753 | 8.8e-14 | ok |
| Power, p near 0.5 | 0.66437 | 0.66437 | 4.1e-13 | ok |
| Power, p near 1 | 0.00113382 | 0.00113382 | 1.2e-14 | ok |

### Practice facilitation: fixed weights (23 trials)

| Practice facilitation: fixed weights (23 trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| No selection: mean effect | 0.555211 | 0.555211 | 3.3e-16 | ok |
| No selection: CI lower | 0.431201 | 0.431201 | 5.6e-17 | ok |
| No selection: CI upper | 0.679221 | 0.679221 | 5.6e-16 | ok |
| No selection: tau^2 | 0.0162192 | 0.0162192 | 2.1e-17 | ok |
| Moderate selection: mean effect | 0.517329 | 0.517329 | 1.2e-14 | ok |
| Moderate selection: standard error | 0.0688775 | 0.0688775 | 1.7e-12 | ok |
| Moderate selection: CI lower | 0.382331 | 0.382331 | 3.4e-12 | ok |
| Moderate selection: CI upper | 0.652326 | 0.652326 | 3.3e-12 | ok |
| Moderate selection: tau^2 | 0.0166091 | 0.0166091 | 7.7e-15 | ok |
| Moderate selection: log-likelihood | -4.97404 | -4.97404 | 1.8e-15 | ok |
| Severe selection: mean effect | 0.481969 | 0.481969 | 5.7e-15 | ok |
| Severe selection: standard error | 0.0692661 | 0.0692661 | 3.1e-13 | ok |
| Severe selection: CI lower | 0.34621 | 0.34621 | 6.1e-13 | ok |
| Severe selection: CI upper | 0.617729 | 0.617729 | 6.2e-13 | ok |
| Severe selection: tau^2 | 0.0161908 | 0.0161908 | 1.9e-14 | ok |
| Severe selection: log-likelihood | -3.6844 | -3.6844 | 4.4e-15 | ok |
| Estimated weight, one cutpoint: mean effect | 0.469033 | 0.469033 | 1.3e-13 | ok |
| Estimated weight, one cutpoint: standard error | 0.0923737 | 0.0923737 | 2.8e-11 | ok |
| Estimated weight, one cutpoint: CI lower | 0.287984 | 0.287984 | 5.5e-11 | ok |
| Estimated weight, one cutpoint: CI upper | 0.650082 | 0.650082 | 5.4e-11 | ok |
| Estimated weight, one cutpoint: tau^2 | 0.00769356 | 0.00769356 | 1.2e-13 | ok |
| Estimated weight, one cutpoint: log-likelihood | -5.97974 | -5.97974 | 1.1e-14 | ok |
| Estimated weight, one cutpoint: weight of p > 0.025 | 0.440444 | 0.440444 | 3.2e-13 | ok |
| Estimated weight, one cutpoint: p value of the test | 0.224993 | 0.224993 | 6.7e-15 | ok |

| Option | Python | R | Python minus R |
|---|---|---|---|
| `type = "stepcon"` (step function with constrained weights) | not implemented when this page was run (fits now; see the update below) | needs the Rsolnp package (not installed here) |  |
| optimizer "BFGS" (the default) | runs | runs | 1.4e-13 |
| optimizer "Nelder-Mead" | runs | runs | 1.1e-15 |
| optimizer "nlminb" | runs | runs | 6.5e-11 |
| optimizer "nlm" | not implemented | runs |  |
| optimizer "bobyqa" | not implemented | runs |  |
| optimizer "ucminf" | not implemented | did not converge |  |
| optimizer "nloptr" | not implemented | runs |  |
| plot with `ci = "wald"` | runs | runs | 1.7e-10 |
| plot with a bootstrap interval, seed 1234 | runs | runs | 1.6e-10 |
| plot with a bootstrap interval, R-style draws passed as `dsim` | not tested | (reference) |  |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Estimated selection functions, R](../../analyses/selection-models_files/selection_functions_R.png)

![Profile likelihood of the weight in the one-cutpoint model, R](../../analyses/selection-models_files/profile_delta_R.png)

## Summary of the check

*About the counts.* The tables on this page list 168 values. The text below may count saved quantities that are not all listed in a table (it names 163), so its numbers can differ from the 168 listed here.

The tables set the R 5.3-4 value beside the Python value for 163 quantities. The largest absolute difference from R in any of them is 1.1e-09;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.
The tables do not show every stored number. Over all 316 finite values in the results files that can be compared with R (including z values, p values and standard errors of tau^2), the largest absolute difference is 2.3e-09 (halfnorm, zval), so the 1e-6 conclusion holds there too.
Python maximises the same likelihood as R with its own implementation of the BFGS optimiser. Differences of about 1e-9 are plausibly optimiser tolerance, but this was not tested here.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
