# Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts

## Description

Konstantopoulos (2011, Research Synthesis Methods) describes a multilevel model for meta-analyses in which several effect sizes come from the same
higher-level unit, such as a paper, a lab or, here, a school district. True effects from the same district tend to be more alike than true effects from
different districts, so the model has two random effects: one for districts (variance between districts) and one for effect sizes within a district
(variance within districts). In metafor this is `rma.mv` with `random = ~ 1 | district/school`.

This page uses `dat.konstantopoulos2011` from the metadat companion packages: 56 standardised mean differences comparing student achievement under a modified school
calendar with a conventional one, from 11 districts. It fits the usual two-level model for contrast, the three-level model, profile-likelihood confidence intervals and
likelihood-ratio tests for the two variance components, and profile plots, and shows what goes wrong when the nesting is specified incorrectly. Everything is run in R metafor 5.3-4,
metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data (columns `district`, `school`, `study`, `year`, `yi`, `vi`).
2. Fit the two-level model with `rma`, ignoring districts.
3. Fit the three-level model with `rma.mv` and read the estimate and the two variance components.
4. Compute profile-likelihood confidence intervals for each variance component with `confint`.
5. Test each variance component against zero: fix it at 0 with the `sigma2` argument and compare with `anova` (likelihood-ratio test).
6. Check that giving each effect size its unique id (`study`) gives the same model as the nested shorthand, and see what a crossed specification does.
7. Draw the profile likelihood of each variance component.

### R

```r
# Three-level meta-analysis: effect sizes (schools) nested in districts (modified school calendars, 56 effect sizes in 11 districts)
library(metafor)

dat <- dat.konstantopoulos2011   # columns: district, school, study, year, yi, vi

# Two-level model that ignores the districts
res2 <- rma(yi, vi, data = dat, method = "REML")
res2

# Three-level model: a random effect for districts and one for effect sizes within districts
res3 <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat)
res3
logLik(res3)

# Confidence intervals for the two variance components (profile likelihood)
ci1 <- confint(res3, sigma2 = 1)
ci2 <- confint(res3, sigma2 = 2)
ci1
ci2

# Likelihood-ratio tests: set one variance component to zero and compare
res3_no_district <- rma.mv(yi, vi, random = ~ 1 | district/school, sigma2 = c(0, NA), data = dat)
res3_no_school   <- rma.mv(yi, vi, random = ~ 1 | district/school, sigma2 = c(NA, 0), data = dat)
lrt_district <- anova(res3, res3_no_district)
lrt_school   <- anova(res3, res3_no_school)
lrt_district
lrt_school

# The same model written with the unique effect size id instead of the nested shorthand
res3b <- rma.mv(yi, vi, random = list(~ 1 | district, ~ 1 | study), data = dat)

# A common mistake: school numbers repeat across districts, so this treats schools as crossed with districts
res_wrong <- rma.mv(yi, vi, random = list(~ 1 | district, ~ 1 | school), data = dat)

# Profile likelihood plots for the two variance components
png("profile_sigma2_1_R.png", width = 5, height = 4, units = "in", res = 200)
p1 <- profile(res3, sigma2 = 1)
dev.off()
png("profile_sigma2_2_R.png", width = 5, height = 4, units = "in", res = 200)
p2 <- profile(res3, sigma2 = 2)
dev.off()
```

### Python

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

### Julia

```julia
# Three-level meta-analysis: effect sizes (schools) nested in districts (modified school calendars, 56 effect sizes in 11 districts)
using Metafor

dat = load_dataset("dat.konstantopoulos2011")   # columns: district, school, study, year, yi, vi

# Two-level model that ignores the districts
res2 = rma(dat.yi, dat.vi; method = "REML")
res2

# Three-level model: a random effect for districts and one for effect sizes within districts
res3 = rma_mv(dat.yi, dat.vi; random = "~ 1 | district/school", data = dat)
res3
logLik(res3)

# Confidence intervals for the two variance components (profile likelihood)
ci1 = confint(res3; sigma2 = 1)
ci2 = confint(res3; sigma2 = 2)
ci1
ci2

# Likelihood-ratio tests: set one variance component to zero and compare (NaN means "estimate this one")
res3_no_district = rma_mv(dat.yi, dat.vi; random = "~ 1 | district/school", sigma2 = [0.0, NaN], data = dat)
res3_no_school   = rma_mv(dat.yi, dat.vi; random = "~ 1 | district/school", sigma2 = [NaN, 0.0], data = dat)
lrt_district = anova(res3, res3_no_district)
lrt_school   = anova(res3, res3_no_school)
lrt_district
lrt_school

# The same model written with the unique effect size id instead of the nested shorthand
res3b = rma_mv(dat.yi, dat.vi; random = ["~ 1 | district", "~ 1 | study"], data = dat)

# A common mistake: school numbers repeat across districts, so this treats schools as crossed with districts
res_wrong = rma_mv(dat.yi, dat.vi; random = ["~ 1 | district", "~ 1 | school"], data = dat)

# Profile likelihood plots for the two variance components
p1 = profile(res3; sigma2 = 1, plot = false)
p2 = profile(res3; sigma2 = 2, plot = false)
plot_profile(p1; fit = res3, draw = true, file = "profile_sigma2_1_Julia.png")
plot_profile(p2; fit = res3, draw = true, file = "profile_sigma2_2_Julia.png")
```

The scripts that produced the saved results (`konstantopoulos2011.R`, `konstantopoulos2011.py`, `konstantopoulos2011.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
In `sigma2 = c(0, NA)` (R), `[0, None]` (Python) and `[0.0, NaN]` (Julia), 0 fixes that component and a missing value means "estimate it".

## Results

Ignoring the districts, the average effect is 0.1279 (standard error 0.0439, interval 0.0419 to 0.2139) with tau^2 = 0.0884.
The three-level model gives an average of 0.1847 (standard error 0.0846, interval 0.0190 to 0.3504), with variance 0.0651 between districts and 0.0327 within districts.
The standard error is about 1.9 times larger once districts are modelled, because effect sizes from one district carry overlapping information.

### Two-level model that ignores districts (REML)

| Two-level model that ignores districts (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (average standardised mean difference) | 0.127932 | 0.127932 | 0.127932 | 3.3e-16 | ok |
| Standard error | 0.0438703 | 0.0438703 | 0.0438703 | 3.5e-17 | ok |
| CI lower | 0.0419479 | 0.0419479 | 0.0419479 | 2.8e-16 | ok |
| CI upper | 0.213916 | 0.213916 | 0.213916 | 3.9e-16 | ok |
| tau^2 | 0.0884385 | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| I^2 (percent) | 94.7049 | 94.7049 | 94.7049 | 5.7e-14 | ok |
| Q statistic (55 df) | 578.864 | 578.864 | 578.864 | 4.5e-13 | ok |
| REML log-likelihood | -16.8455 | -16.8455 | -16.8455 | 2.8e-14 | ok |

### Three-level model, districts and effect sizes within districts (REML)

| Three-level model, districts and effect sizes within districts (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.184713 | 0.184713 | 0.184713 | 4.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 0.0845559 | 3.2e-11 | ok |
| z value | 2.18451 | 2.18451 | 2.18451 | 7.9e-10 | ok |
| p value | 0.0289249 | 0.0289249 | 0.0289249 | 5.8e-11 | ok |
| CI lower | 0.0189866 | 0.0189866 | 0.0189866 | 5.9e-11 | ok |
| CI upper | 0.35044 | 0.35044 | 0.35044 | 6.7e-11 | ok |
| Variance between districts (sigma^2.1) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| Variance within districts (sigma^2.2) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Q statistic (55 df) | 578.864 | 578.864 | 578.864 | 3.4e-13 | ok |
| REML log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |
| Deviance | 15.9174 | 15.9174 | 15.9174 | 3.0e-14 | ok |
| AIC | 21.9174 | 21.9174 | 21.9174 | 2.8e-14 | ok |
| BIC | 27.9394 | 27.9394 | 27.9394 | 4.3e-14 | ok |

### Profile-likelihood confidence intervals for the variance components

| Profile-likelihood confidence intervals for the variance components | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma^2.1: estimate | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| sigma^2.1: lower limit | 0.0222328 | 0.0222328 | 0.0222328 | 2.4e-13 | ok |
| sigma^2.1: upper limit | 0.207242 | 0.207242 | 0.207242 | 4.6e-15 | ok |
| sigma.1 (square root): lower limit | 0.149107 | 0.149107 | 0.149107 | 8.1e-13 | ok |
| sigma.1 (square root): upper limit | 0.455238 | 0.455238 | 0.455238 | 4.2e-15 | ok |
| sigma^2.2: estimate | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| sigma^2.2: lower limit | 0.0162735 | 0.0162735 | 0.0162735 | 9.1e-14 | ok |
| sigma^2.2: upper limit | 0.0628255 | 0.0628255 | 0.0628255 | 1.5e-14 | ok |
| sigma.2 (square root): lower limit | 0.127568 | 0.127568 | 0.127568 | 3.6e-13 | ok |
| sigma.2 (square root): upper limit | 0.25065 | 0.25065 | 0.25065 | 3.0e-14 | ok |

### Likelihood-ratio tests of the variance components

| Likelihood-ratio tests of the variance components | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Between districts = 0: LRT statistic | 17.7736 | 17.7736 | 17.7736 | 1.1e-13 | ok |
| Between districts = 0: p value | 2.48818e-05 | 2.48818e-05 | 2.48818e-05 | 1.3e-18 | ok |
| Between districts = 0: log-likelihood of the reduced model | -16.8455 | -16.8455 | -16.8455 | 4.6e-14 | ok |
| Within districts = 0: LRT statistic | 48.5155 | 48.5155 | 48.5155 | 2.5e-13 | ok |
| Within districts = 0: p value | 3.27688e-12 | 3.27688e-12 | 3.27688e-12 | 4.2e-25 | ok |
| Within districts = 0: log-likelihood of the reduced model | -32.2165 | -32.2165 | -32.2165 | 1.1e-13 | ok |

The tests compare the full model with a model where one component is fixed at zero; the p value uses a chi-square distribution with 1 degree of freedom, which is conservative for a variance on the boundary of zero.

### Profile likelihood of the two variance components (20 grid points each)

| Profile likelihood of the two variance components (20 grid points each) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma^2.1: first grid value | 0.0162655 | 0.0162655 | 0.0162655 | 1.5e-11 | ok |
| sigma^2.1: last grid value | 0.260248 | 0.260248 | 0.260248 | 2.5e-10 | ok |
| sigma^2.1: log-likelihood at grid point 1 | -10.9799 | -10.9799 | -10.9799 | 3.5e-09 | ok |
| sigma^2.1: log-likelihood at grid point 10 | -8.72572 | -8.72572 | -8.72572 | 2.0e-09 | ok |
| sigma^2.1: log-likelihood at grid point 20 | -10.6046 | -10.6046 | -10.6046 | 3.2e-09 | ok |
| sigma^2.1: maximum log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |
| sigma^2.2: first grid value | 0.00818413 | 0.00818413 | 0.00818413 | 2.7e-12 | ok |
| sigma^2.2: last grid value | 0.130946 | 0.130946 | 0.130946 | 4.3e-11 | ok |
| sigma^2.2: log-likelihood at grid point 1 | -14.3356 | -14.3356 | -14.3356 | 2.4e-09 | ok |
| sigma^2.2: log-likelihood at grid point 10 | -10.2146 | -10.2146 | -10.2146 | 2.1e-09 | ok |
| sigma^2.2: log-likelihood at grid point 20 | -16.5278 | -16.5278 | -16.5278 | 3.9e-09 | ok |
| sigma^2.2: maximum log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |

![Profile likelihood of the between-district variance, R](profile_sigma2_1_R.png)

![Profile likelihood of the between-district variance, Python](profile_sigma2_1_Python.png)

![Profile likelihood of the between-district variance, Julia](profile_sigma2_1_Julia.png)

![Profile likelihood of the within-district variance, R](profile_sigma2_2_R.png)

![Profile likelihood of the within-district variance, Python](profile_sigma2_2_Python.png)

![Profile likelihood of the within-district variance, Julia](profile_sigma2_2_Julia.png)

Each plot is drawn by the plot function of that package. The dotted lines mark the estimate and its maximum log-likelihood. The Julia axis labels show R plotmath text in plain form.

### Two specifications of the same model, and the common mistake

| Two specifications of the same model, and the common mistake | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Nested shorthand: sigma^2 (districts) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| Nested shorthand: sigma^2 (effect sizes) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Unique id (study) instead: sigma^2 (districts) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| Unique id (study) instead: sigma^2 (effect sizes) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Unique id (study) instead: log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |
| Crossed by mistake: sigma^2 (districts) | 0.0813913 | 0.0813913 | 0.0813913 | 6.7e-11 | ok |
| Crossed by mistake: sigma^2 (school numbers) | 0.000951015 | 0.000951015 | 0.000951015 | 1.9e-12 | ok |
| Crossed by mistake: estimate | 0.19132 | 0.19132 | 0.19132 | 3.9e-12 | ok |
| Crossed by mistake: log-likelihood | -30.5102 | -30.5102 | -30.5102 | 8.5e-14 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 58 quantities. The largest absolute difference from R in any of them is 3.9e-09;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The variance components come from a numerical optimiser and the
profile intervals from repeated optimisation, so they agree less tightly than closed-form quantities.

## How to read it

- **Share of the variance.** The proportion of the total variance between true effects that sits between districts is 0.0651 / (0.0651 + 0.0327) = 0.665. This is the correlation expected between two true effects from the same district.
- **Both components are needed.** Fixing the between-district variance at zero lowers the log-likelihood from -7.959 to -16.845 (LRT 17.77), and fixing the within-district variance at zero lowers it to -32.216 (LRT 48.52). The profile intervals agree: neither one includes zero.
- **Profile intervals are asymmetric.** The between-district variance has 0.0651 as its estimate and a 95% interval from 0.0222 to 0.2072; with 11 districts it is estimated imprecisely, and the interval reaches far above the estimate.
- **Nesting must be explicit.** School numbers repeat from one district to the next, so `list(~ 1 | district, ~ 1 | school)` treats schools as crossed with districts. The variance components then change completely (0.0814 and 0.0010) and the log-likelihood falls to -30.510. Either use `~ 1 | district/school` or give every effect size a unique id, as `study` does here.
- **The model is no substitute for judgement about dependence.** The sampling errors of effect sizes from one district may also be correlated; this model assumes they are independent (a `V` matrix, for example from `vcalc`, or cluster-robust methods address that).

## Not yet available

Nothing needed for this page is missing in either package. Profile plot axis labels in the Julia figures are shown as plain text instead of R's typeset mathematics.

## Credit

Inspired by the Konstantopoulos (2011) analysis page of the metafor project (https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011); see the original for the R version. Reference: Konstantopoulos, S. (2011). Fixed effects and variance components estimation in three-level meta-analysis. Research Synthesis Methods, 2, 61-76.
