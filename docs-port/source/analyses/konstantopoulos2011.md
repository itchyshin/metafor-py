# Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011).

Checked against R <code>metafor</code> 5.3-4: 58 values, largest difference 3.6e-09. [Details](../r-check/analyses/konstantopoulos2011.md)

## Description

Konstantopoulos (2011, Research Synthesis Methods) describes a multilevel model for meta-analyses in which several effect sizes come from the same
higher-level unit, such as a paper, a lab or, here, a school district. True effects from the same district tend to be more alike than true effects from
different districts, so the model has two random effects: one for districts (variance between districts) and one for effect sizes within a district
(variance within districts). In <code>metafor</code> this is `rma.mv` with `random = ~ 1 | district/school`.

This page uses `dat.konstantopoulos2011` from the metadat collection: 56 standardised mean differences comparing student achievement under a modified school calendar with a conventional one, from 11 districts. It fits the usual two-level model for contrast, the three-level model, profile-likelihood confidence intervals and likelihood-ratio tests for the two variance components, and profile plots, and shows what goes wrong when the nesting is specified incorrectly.

## Code

1. Load the data (columns `district`, `school`, `study`, `year`, `yi`, `vi`).
2. Fit the two-level model with `rma`, ignoring districts.
3. Fit the three-level model with `rma.mv` and read the estimate and the two variance components.
4. Compute profile-likelihood confidence intervals for each variance component with `confint`.
5. Test each variance component against zero: fix it at 0 with the `sigma2` argument and compare with `anova` (likelihood-ratio test).
6. Check that giving each effect size its unique id (`study`) gives the same model as the nested shorthand, and see what a crossed specification does.
7. Draw the profile likelihood of each variance component.

```python
# Three-level meta-analysis: effect sizes (schools) nested in districts (modified school calendars, 56 effect sizes in 11 districts)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

dat = mf.load_dataset("dat.konstantopoulos2011")   # columns: district, school, study, year, yi, vi

# Two-level model that ignores the districts
res2 = mf.rma(dat["yi"], dat["vi"], method="REML")
print(res2)

# Three-level model: a random effect for districts and one for effect sizes within districts
res3 = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | district/school", data=dat)
print(res3)
print(mf.logLik(res3))

# Confidence intervals for the two variance components (profile likelihood)
ci1 = mf.confint(res3, sigma2=1)
ci2 = mf.confint(res3, sigma2=2)
print(ci1)
print(ci2)

# Likelihood-ratio tests: set one variance component to zero and compare
res3_no_district = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | district/school", sigma2=[0, None], data=dat)
res3_no_school = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | district/school", sigma2=[None, 0], data=dat)
lrt_district = mf.anova(res3, res3_no_district)
lrt_school = mf.anova(res3, res3_no_school)
print(lrt_district)
print(lrt_school)

# The same model written with the unique effect size id instead of the nested shorthand
res3b = mf.rma_mv(dat["yi"], dat["vi"], random=["~ 1 | district", "~ 1 | study"], data=dat)

# A common mistake: school numbers repeat across districts, so this treats schools as crossed with districts
res_wrong = mf.rma_mv(dat["yi"], dat["vi"], random=["~ 1 | district", "~ 1 | school"], data=dat)

# Profile likelihood plots for the two variance components
for i in (1, 2):
    p = mf.profile(res3, sigma2=i, plot=False)
    fig, ax = plt.subplots(figsize=(5, 4))
    mf.plot_profile(p, xlim=(min(p["sigma2"]), max(p["sigma2"])), ax=ax)
    fig.savefig(f"profile_sigma2_{i}_Python.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    if i == 1:
        p1 = p
    else:
        p2 = p
```

In `sigma2 = c(0, NA)` (R), `[0, None]` (Python), 0 fixes that component and a missing value means "estimate it".

## Results

Ignoring the districts, the average effect is 0.1279 (standard error 0.0439, interval 0.0419 to 0.2139) with tau^2 = 0.0884.
The three-level model gives an average of 0.1847 (standard error 0.0846, interval 0.0190 to 0.3504), with variance 0.0651 between districts and 0.0327 within districts.
The standard error is about 1.9 times larger once districts are modelled, because effect sizes from one district carry overlapping information.

### Two-level model that ignores districts (REML)

| Two-level model that ignores districts (REML) | Python |
|---|---|
| Estimate (average standardised mean difference) | 0.127932 |
| Standard error | 0.0438703 |
| CI lower | 0.0419479 |
| CI upper | 0.213916 |
| tau^2 | 0.0884385 |
| I^2 (percent) | 94.7049 |
| Q statistic (55 df) | 578.864 |
| REML log-likelihood | -16.8455 |

### Three-level model, districts and effect sizes within districts (REML)

| Three-level model, districts and effect sizes within districts (REML) | Python |
|---|---|
| Estimate | 0.184713 |
| Standard error | 0.0845559 |
| z value | 2.18451 |
| p value | 0.0289249 |
| CI lower | 0.0189866 |
| CI upper | 0.35044 |
| Variance between districts (sigma^2.1) | 0.0650619 |
| Variance within districts (sigma^2.2) | 0.0327365 |
| Q statistic (55 df) | 578.864 |
| REML log-likelihood | -7.95872 |
| Deviance | 15.9174 |
| AIC | 21.9174 |
| BIC | 27.9394 |

### Profile-likelihood confidence intervals for the variance components

| Profile-likelihood confidence intervals for the variance components | Python |
|---|---|
| sigma^2.1: estimate | 0.0650619 |
| sigma^2.1: lower limit | 0.0222328 |
| sigma^2.1: upper limit | 0.207242 |
| sigma.1 (square root): lower limit | 0.149107 |
| sigma.1 (square root): upper limit | 0.455238 |
| sigma^2.2: estimate | 0.0327365 |
| sigma^2.2: lower limit | 0.0162735 |
| sigma^2.2: upper limit | 0.0628255 |
| sigma.2 (square root): lower limit | 0.127568 |
| sigma.2 (square root): upper limit | 0.25065 |

### Likelihood-ratio tests of the variance components

| Likelihood-ratio tests of the variance components | Python |
|---|---|
| Between districts = 0: LRT statistic | 17.7736 |
| Between districts = 0: p value | 2.48818e-05 |
| Between districts = 0: log-likelihood of the reduced model | -16.8455 |
| Within districts = 0: LRT statistic | 48.5155 |
| Within districts = 0: p value | 3.27688e-12 |
| Within districts = 0: log-likelihood of the reduced model | -32.2165 |

The tests compare the full model with a model where one component is fixed at zero; the p value uses a chi-square distribution with 1 degree of freedom, which is conservative for a variance on the boundary of zero.

### Profile likelihood of the two variance components (20 grid points each)

| Profile likelihood of the two variance components (20 grid points each) | Python |
|---|---|
| sigma^2.1: first grid value | 0.0162655 |
| sigma^2.1: last grid value | 0.260248 |
| sigma^2.1: log-likelihood at grid point 1 | -10.9799 |
| sigma^2.1: log-likelihood at grid point 10 | -8.72572 |
| sigma^2.1: log-likelihood at grid point 20 | -10.6046 |
| sigma^2.1: maximum log-likelihood | -7.95872 |
| sigma^2.2: first grid value | 0.00818413 |
| sigma^2.2: last grid value | 0.130946 |
| sigma^2.2: log-likelihood at grid point 1 | -14.3356 |
| sigma^2.2: log-likelihood at grid point 10 | -10.2146 |
| sigma^2.2: log-likelihood at grid point 20 | -16.5278 |
| sigma^2.2: maximum log-likelihood | -7.95872 |

### Figure: Profile likelihood of the between-district variance

![Profile likelihood of the between-district variance, Python](konstantopoulos2011_files/profile_sigma2_1_Python.png)

![Profile likelihood of the within-district variance, Python](konstantopoulos2011_files/profile_sigma2_2_Python.png)

Each plot is drawn by the plot function. The dotted lines mark the estimate and its maximum log-likelihood.

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011).

### Two specifications of the same model, and the common mistake

| Two specifications of the same model, and the common mistake | Python |
|---|---|
| Nested shorthand: sigma^2 (districts) | 0.0650619 |
| Nested shorthand: sigma^2 (effect sizes) | 0.0327365 |
| Unique id (study) instead: sigma^2 (districts) | 0.0650619 |
| Unique id (study) instead: sigma^2 (effect sizes) | 0.0327365 |
| Unique id (study) instead: log-likelihood | -7.95872 |
| Crossed by mistake: sigma^2 (districts) | 0.0813913 |
| Crossed by mistake: sigma^2 (school numbers) | 0.000951015 |
| Crossed by mistake: estimate | 0.19132 |
| Crossed by mistake: log-likelihood | -30.5102 |

## How to read this

The proportion of the total variance between true effects that sits between districts is 0.0651 / (0.0651 + 0.0327) = 0.665. This is the correlation expected between two true effects from the same district. Fixing the between-district variance at zero lowers the log-likelihood from -7.959 to -16.845 (LRT 17.77), and fixing the within-district variance at zero lowers it to -32.216 (LRT 48.52). The between-district variance has 0.0651 as its estimate and a 95% interval from 0.0222 to 0.2072; with 11 districts it is estimated imprecisely, and the interval reaches far above the estimate. School numbers repeat from one district to the next, so `list(~ 1 | district, ~ 1 | school)` treats schools as crossed with districts. The variance components then change completely (0.0814 and 0.0010) and the log-likelihood falls to -30.510.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011).

## Not yet available

Nothing needed for this page is missing in either package.

## Credit

Inspired by the Konstantopoulos (2011) analysis page of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011); see the original for the R version. Reference: Konstantopoulos, S. (2011). Fixed effects and variance components estimation in three-level meta-analysis. Research Synthesis Methods, 2, 61-76.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
