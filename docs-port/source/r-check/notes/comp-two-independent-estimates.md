# Numbers checked against R: Comparing estimates of independent meta-analyses

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Comparing estimates of independent meta-analyses</p>
```

This page is for readers who want to see how closely the numbers of [Comparing estimates of independent meta-analyses](../../notes/comp-two-independent-estimates.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Comparing estimates of independent meta-analyses](../../notes/comp-two-independent-estimates.md)

```{raw} html
<p class="count-line" data-n="38" data-big="4.9e-11" data-bad="0"><strong>Values listed on this page: 38</strong> (Python beside R, in the tables below). Largest difference 4.9e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Comparing the pooled effects of two independent groups of studies (BCG vaccine trials, split by latitude)
library(metafor)
library(metadat)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
dat$lat <- ifelse(dat$ablat < 33, "low", "high")   # our own split of the trials: below / above 33 degrees latitude
table(dat$lat)

# Approach 1: fit the two groups separately, then z-test the difference of the two estimates
fit_lo <- rma(yi, vi, data = dat, subset = lat == "low",  method = "REML")
fit_hi <- rma(yi, vi, data = dat, subset = lat == "high", method = "REML")
b_diff  <- coef(fit_lo) - coef(fit_hi)
se_diff <- sqrt(fit_lo$se^2 + fit_hi$se^2)
z_diff  <- b_diff / se_diff
p_diff  <- 2 * pnorm(abs(z_diff), lower.tail = FALSE)
c(diff = unname(b_diff), se = se_diff, z = unname(z_diff), p = unname(p_diff))

# Approach 2: one model with the group as moderator (the heterogeneity variance is shared by the groups)
fit_mod <- rma(yi, vi, mods = ~ lat, data = dat, method = "REML")
c(coef(fit_mod), QM = fit_mod$QM, QMp = fit_mod$QMp)

# Approach 3: one model with a separate heterogeneity variance per group (struct = "DIAG"), group means as coefficients
fit_diag <- rma.mv(yi, vi, mods = ~ 0 + lat, random = ~ lat | trial, struct = "DIAG", data = dat, method = "REML")
c(coef(fit_diag), tau2 = fit_diag$tau2)
anova(fit_diag, X = c(-1, 1))   # test of (low - high) with the group-specific variances

# Is a separate variance per group needed? Compare ML fits with common and with separate variances
fit_common <- rma.mv(yi, vi, mods = ~ 0 + lat, random = ~ 1 | trial, data = dat, method = "ML")
fit_sep    <- rma.mv(yi, vi, mods = ~ 0 + lat, random = ~ lat | trial, struct = "DIAG", data = dat, method = "ML")
anova(fit_common, fit_sep)
```

## Python beside R

### Approach 1: separate fits and a z-test

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| low-latitude trials, pooled estimate | -0.374283 | -0.374283 | 3.3e-16 | ok |
| low-latitude trials, standard error | 0.186535 | 0.186535 | 1.7e-16 | ok |
| low-latitude trials, tau2 | 0.126939 | 0.126939 | 2.8e-17 | ok |
| low-latitude trials, CI lower | -0.739884 | -0.739884 | 5.6e-16 | ok |
| low-latitude trials, CI upper | -0.00868139 | -0.00868139 | 2.8e-16 | ok |
| high-latitude trials, pooled estimate | -0.933527 | -0.933527 | 0 | ok |
| high-latitude trials, standard error | 0.232263 | 0.232263 | 2.5e-16 | ok |
| high-latitude trials, tau2 | 0.287902 | 0.287902 | 1.1e-16 | ok |
| high-latitude trials, CI lower | -1.38875 | -1.38875 | 8.9e-16 | ok |
| high-latitude trials, CI upper | -0.478299 | -0.478299 | 1.1e-16 | ok |

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| difference (low minus high) | 0.559244 | 0.559244 | 3.3e-16 | ok |
| standard error of the difference | 0.297895 | 0.297895 | 5.6e-17 | ok |
| z value | 1.87732 | 1.87732 | 8.9e-16 | ok |
| p value | 0.0604743 | 0.0604743 | 1.9e-16 | ok |

### Approach 2: one model with the group as a moderator

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| intercept (high-latitude mean) | -0.938027 | -0.938027 | 7.8e-16 | ok |
| coefficient latlow (low minus high) | 0.521501 | 0.521501 | 6.7e-16 | ok |
| SE of latlow | 0.321531 | 0.321531 | 5.6e-16 | ok |
| residual tau2 (shared) | 0.23279 | 0.23279 | 2.8e-16 | ok |
| QM (1 df) | 2.63065 | 2.63065 | 3.6e-15 | ok |
| QM p value | 0.104819 | 0.104819 | 4.6e-16 | ok |
| QE (11 df) | 57.3171 | 57.3171 | 4.3e-14 | ok |

### Approach 3: one model with a separate heterogeneity variance per group

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| mean, high-latitude group | -0.933527 | -0.933527 | 4.1e-13 | ok |
| SE of the mean, high-latitude group | 0.232263 | 0.232263 | 1.6e-12 | ok |
| tau2, high-latitude group | 0.287902 | 0.287902 | 5.4e-12 | ok |
| mean, low-latitude group | -0.374278 | -0.374278 | 5.4e-12 | ok |
| SE of the mean, low-latitude group | 0.18653 | 0.18653 | 5.5e-12 | ok |
| tau2, low-latitude group | 0.12693 | 0.12693 | 9.5e-12 | ok |
| REML log-likelihood | -10.5621 | -10.5621 | 1.4e-14 | ok |
| Wald test with separate tau2: difference low minus high | 0.559249 | 0.559249 | 5.8e-12 | ok |
| Wald test with separate tau2: SE of the difference | 0.297892 | 0.297892 | 4.7e-12 | ok |
| Wald test with separate tau2: z value | 1.87736 | 1.87736 | 4.9e-11 | ok |
| Wald test with separate tau2: p value | 0.0604693 | 0.0604693 | 6.7e-12 | ok |

### Do the groups need separate variances?

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| log-likelihood, common tau2 (ML) | -11.2797 | -11.2797 | 3.4e-14 | ok |
| log-likelihood, separate tau2 (ML) | -10.9182 | -10.9182 | 3.9e-14 | ok |
| AIC, common tau2 | 28.5594 | 28.5594 | 3.6e-14 | ok |
| AIC, separate tau2 | 29.8365 | 29.8365 | 2.1e-14 | ok |
| LRT statistic (1 df) | 0.722893 | 0.722893 | 4.4e-16 | ok |
| LRT p value | 0.395196 | 0.395196 | 3.9e-16 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 38 quantities. The largest absolute difference from R in any of them is 1.6e-10 (for: Wald test with separate tau2: z value); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The pooled estimates and standard errors are closed-form given tau2, and tau2 itself comes from a numerical optimiser; the `rma.mv` quantities are therefore the ones with the larger differences.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
