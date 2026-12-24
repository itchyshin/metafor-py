# Comparing estimates of independent meta-analyses

## Description

Two sets of studies each give a pooled effect, and the question is whether the two pooled effects differ. When the sets share no studies
the estimates are independent, so the difference of the two estimates has a variance equal to the sum of their two sampling variances.
This page shows that direct z-test and two single-model alternatives that give the same question a regression form: a moderator model, in which both groups
share one heterogeneity variance, and a model with a separate heterogeneity variance for each group.

The example uses the BCG vaccine trials (`dat.bcg`, 13 trials, from the metadat companion packages). The log risk ratio of tuberculosis is the effect size, and we split the
trials by absolute latitude into 5 trials below 33 degrees (labelled `low`) and 8 trials at or above 33 degrees (labelled `high`). The
cut-off of 33 degrees is our own choice for illustration, not a published threshold.
Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute log risk ratios and sampling variances with `escalc`, then add the latitude group.
2. Fit a random-effects model (REML) to each group alone, and z-test the difference of the two pooled estimates.
3. Fit one model with the group as moderator, so that the groups share the heterogeneity variance.
4. Fit one `rma.mv` model with a separate heterogeneity variance per group (`struct = "DIAG"`) and test the difference with a linear contrast.
5. Compare the common-variance and separate-variance models with a likelihood ratio test (ML fits).
6. Compare R, Python and Julia.

### R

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

### Python

```python
# Comparing the pooled effects of two independent groups of studies (BCG vaccine trials, split by latitude)
import numpy as np
import pandas as pd
import metafor as mf
import metadat
from scipy.stats import norm

bcg = pd.DataFrame(metadat.load("dat.bcg"))
dat = pd.DataFrame(mf.escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg))
dat["yi"] = dat["yi"].astype(float); dat["vi"] = dat["vi"].astype(float)
dat["lat"] = np.where(dat["ablat"].astype(float) < 33, "low", "high")   # our own split: below / above 33 degrees latitude
print(dat["lat"].value_counts())

# Approach 1: fit the two groups separately, then z-test the difference of the two estimates
lo, hi = dat[dat["lat"] == "low"], dat[dat["lat"] == "high"]
fit_lo = mf.rma(lo["yi"], lo["vi"], method="REML")
fit_hi = mf.rma(hi["yi"], hi["vi"], method="REML")
b_diff = fit_lo.beta[0] - fit_hi.beta[0]
se_diff = np.sqrt(fit_lo.se[0] ** 2 + fit_hi.se[0] ** 2)
z_diff = b_diff / se_diff
p_diff = 2 * norm.sf(abs(z_diff))
print(b_diff, se_diff, z_diff, p_diff)

# Approach 2: one model with the group as moderator (the heterogeneity variance is shared by the groups)
fit_mod = mf.rma(dat["yi"], dat["vi"], mods="~ lat", data=dat, method="REML")
print(fit_mod.beta, fit_mod.QM, fit_mod.QMp)

# Approach 3: one model with a separate heterogeneity variance per group (struct = "DIAG"), group means as coefficients
fit_diag = mf.rma_mv(dat["yi"], dat["vi"], mods="~ 0 + lat", random="~ lat | trial", struct="DIAG", data=dat, method="REML")
print(fit_diag.beta, fit_diag.tau2)
an_diff = mf.anova(fit_diag, X=[-1, 1])   # test of (low - high) with the group-specific variances
print(an_diff.QM, an_diff.QMp)

# Is a separate variance per group needed? Compare ML fits with common and with separate variances
fit_common = mf.rma_mv(dat["yi"], dat["vi"], mods="~ 0 + lat", random="~ 1 | trial", data=dat, method="ML")
fit_sep = mf.rma_mv(dat["yi"], dat["vi"], mods="~ 0 + lat", random="~ lat | trial", struct="DIAG", data=dat, method="ML")
an_lrt = mf.anova(fit_common, fit_sep)
print(an_lrt.LRT, an_lrt.pval)
```

### Julia

```julia
# Comparing the pooled effects of two independent groups of studies (BCG vaccine trials, split by latitude)
using Metafor, Metadat, Distributions, DataFrames

dat = DataFrame(Metadat.dat_bcg())
es = escalc("RR"; ai = dat.tpos, bi = dat.tneg, ci = dat.cpos, di = dat.cneg)
dat.yi = es.yi; dat.vi = es.vi
dat.lat = [a < 33 ? "low" : "high" for a in dat.ablat]   # our own split: below / above 33 degrees latitude
lat = dat.lat
println(count(==("low"), lat), " low, ", count(==("high"), lat), " high")

# Approach 1: fit the two groups separately, then z-test the difference of the two estimates
lo = lat .== "low"
fit_lo = rma_uni(dat.yi[lo], dat.vi[lo]; method = "REML")
fit_hi = rma_uni(dat.yi[.!lo], dat.vi[.!lo]; method = "REML")
b_diff = fit_lo.beta[1] - fit_hi.beta[1]
se_diff = sqrt(fit_lo.se[1]^2 + fit_hi.se[1]^2)
z_diff = b_diff / se_diff
p_diff = 2 * ccdf(Normal(), abs(z_diff))
println((b_diff, se_diff, z_diff, p_diff))

# Approach 2: one model with the group as moderator (the heterogeneity variance is shared by the groups)
fit_mod = rma_uni(dat.yi, dat.vi; mods = "~ lat", data = dat, method = "REML")
println(fit_mod.beta, " ", fit_mod.QM, " ", fit_mod.QMp)

# Approach 3: one model with a separate heterogeneity variance per group (struct = "DIAG"), group means as coefficients
fit_diag = rma_mv(dat.yi, dat.vi; mods = "~ 0 + lat", random = "~ lat | trial", struct_ = "DIAG", data = dat, method = "REML")
println(fit_diag.beta, " ", fit_diag.tau2)
an_diff = anova(fit_diag; X = [-1.0 1.0])   # test of (low - high) with the group-specific variances
println(an_diff.QM, " ", an_diff.QMp)

# Is a separate variance per group needed? Compare ML fits with common and with separate variances
fit_common = rma_mv(dat.yi, dat.vi; mods = "~ 0 + lat", random = "~ 1 | trial", data = dat, method = "ML")
fit_sep = rma_mv(dat.yi, dat.vi; mods = "~ 0 + lat", random = "~ lat | trial", struct_ = "DIAG", data = dat, method = "ML")
an_lrt = anova(fit_common, fit_sep)
println(an_lrt.LRT, " ", an_lrt.pval)
```

The snippets run on their own once the packages are installed. The scripts that produced the saved results (`comp-two-independent-estimates.R`, `comp-two-independent-estimates.py`, `comp-two-independent-estimates.jl`) run these snippets and write the numbers to
a results file; `build_page.py` turns the three results files into this page.

## Results

In R metafor 5.3-4 the pooled log risk ratio is -0.3743 (SE 0.1865) in the low-latitude trials and -0.9335 (SE 0.2323) in the high-latitude trials.
The estimated heterogeneity variance tau2 is 0.1269 for the low group and 0.2879 for the high group.

### Approach 1: separate fits and a z-test

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| low-latitude trials, pooled estimate | -0.374283 | -0.374283 | -0.374283 | 3.3e-16 | ok |
| low-latitude trials, standard error | 0.186535 | 0.186535 | 0.186535 | 1.7e-16 | ok |
| low-latitude trials, tau2 | 0.126939 | 0.126939 | 0.126939 | 8.3e-17 | ok |
| low-latitude trials, CI lower | -0.739884 | -0.739884 | -0.739884 | 1.4e-15 | ok |
| low-latitude trials, CI upper | -0.00868139 | -0.00868139 | -0.00868139 | 9.4e-16 | ok |
| high-latitude trials, pooled estimate | -0.933527 | -0.933527 | -0.933527 | 3.3e-16 | ok |
| high-latitude trials, standard error | 0.232263 | 0.232263 | 0.232263 | 3.1e-16 | ok |
| high-latitude trials, tau2 | 0.287902 | 0.287902 | 0.287902 | 1.1e-16 | ok |
| high-latitude trials, CI lower | -1.38875 | -1.38875 | -1.38875 | 1.6e-15 | ok |
| high-latitude trials, CI upper | -0.478299 | -0.478299 | -0.478299 | 1.2e-15 | ok |

The difference of the two pooled estimates (low minus high) is 0.5592 with standard error 0.2979, giving z = 1.877 and p = 0.0605.
By this test the groups are not significantly different at the 5 percent level, although the high-latitude trials show the stronger protective effect.

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| difference (low minus high) | 0.559244 | 0.559244 | 0.559244 | 3.3e-16 | ok |
| standard error of the difference | 0.297895 | 0.297895 | 0.297895 | 1.1e-16 | ok |
| z value | 1.87732 | 1.87732 | 1.87732 | 8.9e-16 | ok |
| p value | 0.0604743 | 0.0604743 | 0.0604743 | 1.9e-16 | ok |

### Approach 2: one model with the group as a moderator

The moderator model returns the same direction of difference (0.5215, SE 0.3215) but with a single shared tau2 of 0.2328, so the standard error and p value (0.1048) differ from approach 1.

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| intercept (high-latitude mean) | -0.938027 | -0.938027 | -0.938027 | 7.8e-16 | ok |
| coefficient latlow (low minus high) | 0.521501 | 0.521501 | 0.521501 | 6.7e-16 | ok |
| SE of latlow | 0.321531 | 0.321531 | 0.321531 | 5.6e-16 | ok |
| residual tau2 (shared) | 0.23279 | 0.23279 | 0.23279 | 2.8e-16 | ok |
| QM (1 df) | 2.63065 | 2.63065 | 2.63065 | 4.9e-15 | ok |
| QM p value | 0.104819 | 0.104819 | 0.104819 | 4.6e-16 | ok |
| QE (11 df) | 57.3171 | 57.3171 | 57.3171 | 7.1e-14 | ok |

### Approach 3: one model with a separate heterogeneity variance per group

`rma.mv` with `random = ~ lat | trial` and `struct = "DIAG"` estimates one tau2 for each latitude group, and the coefficients are the two group means. The group means and tau2 values equal
those of the separate fits (approach 1) up to optimiser accuracy, as expected because the trials in the two groups share nothing. The Wald test of the contrast gives z = 1.877, p = 0.0605; it agrees with the z-test of approach 1 to about 1e-5 but is not identical; the small gap comes from the two fits finding the tau2 values by separate
numerical optimisations (we did not investigate it further). The two coefficients here are sample means for the groups (not an intercept and a difference).

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| mean, high-latitude group | -0.933527 | -0.933527 | -0.933527 | 1.1e-12 | ok |
| SE of the mean, high-latitude group | 0.232263 | 0.232263 | 0.232263 | 4.3e-12 | ok |
| tau2, high-latitude group | 0.287902 | 0.287902 | 0.287902 | 1.4e-11 | ok |
| mean, low-latitude group | -0.374278 | -0.374278 | -0.374278 | 1.8e-11 | ok |
| SE of the mean, low-latitude group | 0.18653 | 0.18653 | 0.18653 | 1.9e-11 | ok |
| tau2, low-latitude group | 0.12693 | 0.12693 | 0.12693 | 3.3e-11 | ok |
| REML log-likelihood | -10.5621 | -10.5621 | -10.5621 | 1.4e-14 | ok |
| Wald test with separate tau2: difference low minus high | 0.559249 | 0.559249 | 0.559249 | 1.9e-11 | ok |
| Wald test with separate tau2: SE of the difference | 0.297892 | 0.297892 | 0.297892 | 1.5e-11 | ok |
| Wald test with separate tau2: z value | 1.87736 | 1.87736 | 1.87736 | 1.6e-10 | ok |
| Wald test with separate tau2: p value | 0.0604693 | 0.0604693 | 0.0604693 | 2.2e-11 | ok |

### Do the groups need separate variances?

The likelihood ratio test compares the model with one shared tau2 against the model with one tau2 per group (ML fits, so the fixed effects are the same). The statistic is 0.723 on 1 degree of freedom
(p = 0.3952), so the data give no evidence that the heterogeneity differs between the groups. With only 5 and 8 trials this test has little power; the absence of a significant difference is not proof that the variances are equal.

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| log-likelihood, common tau2 (ML) | -11.2797 | -11.2797 | -11.2797 | 3.6e-14 | ok |
| log-likelihood, separate tau2 (ML) | -10.9182 | -10.9182 | -10.9182 | 4.4e-14 | ok |
| AIC, common tau2 | 28.5594 | 28.5594 | 28.5594 | 3.6e-14 | ok |
| AIC, separate tau2 | 29.8365 | 29.8365 | 29.8365 | 2.1e-14 | ok |
| LRT statistic (1 df) | 0.722893 | 0.722893 | 0.722893 | 1.4e-14 | ok |
| LRT p value | 0.395196 | 0.395196 | 0.395196 | 5.1e-15 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 38 quantities. The largest absolute difference from R in any of them is 1.6e-10 (for: Wald test with separate tau2: z value); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The pooled estimates and standard errors are closed-form given tau2, and tau2 itself comes from a numerical optimiser; the `rma.mv` quantities are therefore the ones with the larger differences.

## How to read it

- **Which test to quote.** With two independent subsets, approach 1 is the most transparent. It needs only the two estimates and their standard errors, so it also works for results taken from published
  papers. The moderator model (approach 2) is the usual meta-regression choice and is preferable when the groups are believed to have the same heterogeneity.
- **Shared or separate heterogeneity.** Approach 2 pools information about tau2 across groups, so it can give a smaller standard error than approach 1 when the true variances are alike, and a misleading one when they are not.
  Approach 3 allows the groups to differ and reproduces approach 1 in a single model, which is convenient when further moderators are added. Here the shared-variance test gives p = 0.1048 while the separate-variance tests give p = 0.0605 and 0.0605.
- **Independence.** All three approaches assume that no trial contributes to both groups and that the groups are not sampled in a way that links them. Dependent estimates (the same study in both sets) need a model that accounts for the covariance.
- **Small sets.** With 5 and 8 trials the z-test relies on large-sample normality of each pooled estimate. The Knapp-Hartung adjustment (`test = "knha"`) is a common alternative when there are few studies.
- **Splitting a continuous variable.** Dichotomising latitude at 33 degrees throws away information; a meta-regression on latitude itself uses all of it. The split is used here only to produce two independent groups.

### Not yet available

Nothing needed for this page is missing in Python or Julia. The R helper `dfround` (rounding data frame columns) is not used; the tables here show six significant digits.

## Credit

Inspired by the metafor project page "Comparing Estimates of Independent Meta-Analyses" (https://www.metafor-project.org/doku.php/tips:comp_two_independent_estimates); see the original for the R version.
The text, code, data split and results on this page were written for this project.
