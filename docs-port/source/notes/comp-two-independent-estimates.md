# Comparing estimates of independent meta-analyses

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Comparing estimates of independent meta-analyses</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:comp_two_independent_estimates).

Checked against R <code>metafor</code> 5.3-4: 38 values, largest difference 4.9e-11. [Details](../r-check/notes/comp-two-independent-estimates.md)

## Description

Two sets of studies each give a pooled effect, and the question is whether the two pooled effects differ. When the sets share no studies
the estimates are independent, so the difference of the two estimates has a variance equal to the sum of their two sampling variances.
This page shows that direct z-test and two single-model alternatives that give the same question a regression form: a moderator model, in which both groups
share one heterogeneity variance, and a model with a separate heterogeneity variance for each group.

The example uses the BCG vaccine trials (`dat.bcg`, 13 trials, from the metadat collection). The log risk ratio of tuberculosis is the effect size, and we split the trials by absolute latitude into 5 trials below 33 degrees (labelled `low`) and 8 trials at or above 33 degrees (labelled `high`). The cut-off of 33 degrees is our own choice for illustration, not a published threshold.

## Code

1. Compute log risk ratios and sampling variances with `escalc`, then add the latitude group.
2. Fit a random-effects model (REML) to each group alone, and z-test the difference of the two pooled estimates.
3. Fit one model with the group as moderator, so that the groups share the heterogeneity variance.
4. Fit one `rma.mv` model with a separate heterogeneity variance per group (`struct = "DIAG"`) and test the difference with a linear contrast.
5. Compare the common-variance and separate-variance models with a likelihood ratio test (ML fits).

```python
# Comparing the pooled effects of two independent groups of studies (BCG vaccine trials, split by latitude)
import numpy as np
import pandas as pd
import metafor as mf
from scipy.stats import norm

bcg = pd.DataFrame(mf.load_dataset("dat.bcg"))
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

The snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
lat
high    8
low     5
Name: count, dtype: int64
0.5592441886813644 0.29789502428591597 1.8773196699808208 0.06047429388608671
[-0.93802671  0.52150083] 2.6306512584854636 0.10481871123011646
[-0.93352671 -0.37427761] [0.28790249 0.12693035]
3.5244654612588993 0.06046932101077147
0.7228933442744534 0.3951964766743854
```

## Results

The estimated heterogeneity variance tau2 is 0.1269 for the low group and 0.2879 for the high group.

### Approach 1: separate fits and a z-test

| Quantity | Python |
|---|---|
| low-latitude trials, pooled estimate | -0.374283 |
| low-latitude trials, standard error | 0.186535 |
| low-latitude trials, tau2 | 0.126939 |
| low-latitude trials, CI lower | -0.739884 |
| low-latitude trials, CI upper | -0.00868139 |
| high-latitude trials, pooled estimate | -0.933527 |
| high-latitude trials, standard error | 0.232263 |
| high-latitude trials, tau2 | 0.287902 |
| high-latitude trials, CI lower | -1.38875 |
| high-latitude trials, CI upper | -0.478299 |

The difference of the two pooled estimates (low minus high) is 0.5592 with standard error 0.2979, giving z = 1.877 and p = 0.0605.
By this test the groups are not significantly different at the 5 percent level, although the high-latitude trials show the stronger protective effect.

### Approach 2: one model with the group as a moderator

The moderator model returns the same direction of difference (0.5215, SE 0.3215) but with a single shared tau2 of 0.2328, so the standard error and p value (0.1048) differ from approach 1.

| Quantity | Python |
|---|---|
| intercept (high-latitude mean) | -0.938027 |
| coefficient latlow (low minus high) | 0.521501 |
| SE of latlow | 0.321531 |
| residual tau2 (shared) | 0.23279 |
| QM (1 df) | 2.63065 |
| QM p value | 0.104819 |
| QE (11 df) | 57.3171 |

### Approach 3: one model with a separate heterogeneity variance per group

`rma.mv` with `random = ~ lat | trial` and `struct = "DIAG"` estimates one tau2 for each latitude group, and the coefficients are the two group means. The group means and tau2 values equal
those of the separate fits (approach 1) up to optimiser accuracy, as expected because the trials in the two groups share nothing. The Wald test of the contrast gives z = 1.877, p = 0.0605; it agrees with the z-test of approach 1 to about 1e-5 but is not identical; the small gap comes from the two fits finding the tau2 values by separate
numerical optimisations (we did not investigate it further). The two coefficients here are sample means for the groups (not an intercept and a difference).

### Do the groups need separate variances?

The likelihood ratio test compares the model with one shared tau2 against the model with one tau2 per group (ML fits, so the fixed effects are the same). The statistic is 0.723 on 1 degree of freedom
(p = 0.3952), so the data give no evidence that the heterogeneity differs between the groups. With only 5 and 8 trials this test has little power; the absence of a significant difference is not proof that the variances are equal.

| Quantity | Python |
|---|---|
| log-likelihood, common tau2 (ML) | -11.2797 |
| log-likelihood, separate tau2 (ML) | -10.9182 |
| AIC, common tau2 | 28.5594 |
| AIC, separate tau2 | 29.8365 |
| LRT statistic (1 df) | 0.722893 |
| LRT p value | 0.395196 |

## How to read this

With two independent subsets, approach 1 is the most transparent. It needs only the two estimates and their standard errors, so it also works for results taken from published papers. The moderator model (approach 2) is the usual meta-regression choice and is preferable when the groups are believed to have the same heterogeneity. Approach 2 pools information about tau2 across groups, so it can give a smaller standard error than approach 1 when the true variances are alike, and a misleading one when they are not. Approach 3 allows the groups to differ and reproduces approach 1 in a single model, which is convenient when further moderators are added. Here the shared-variance test gives p = 0.1048 while the separate-variance tests give p = 0.0605 and 0.0605.


## Credit

Inspired by the <code>metafor</code> project page "Comparing Estimates of Independent Meta-Analyses" (https://www.metafor-project.org/doku.php/tips:comp_two_independent_estimates); see the original for the R version.
The text, code, data split and results on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
