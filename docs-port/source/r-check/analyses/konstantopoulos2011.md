# Numbers checked against R: Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts</p>
```

This page is for readers who want to see how closely the numbers of [Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts](../../analyses/konstantopoulos2011.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts](../../analyses/konstantopoulos2011.md)

```{raw} html
<p class="count-line" data-n="58" data-big="3.6e-09" data-bad="0"><strong>Values listed on this page: 58</strong> (Python beside R, in the tables below). Largest difference 3.6e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Two-level model that ignores districts (REML)

| Two-level model that ignores districts (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (average standardised mean difference) | 0.127932 | 0.127932 | 2.8e-16 | ok |
| Standard error | 0.0438703 | 0.0438703 | 6.9e-18 | ok |
| CI lower | 0.0419479 | 0.0419479 | 6.9e-17 | ok |
| CI upper | 0.213916 | 0.213916 | 3.1e-16 | ok |
| tau^2 | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| I^2 (percent) | 94.7049 | 94.7049 | 4.3e-14 | ok |
| Q statistic (55 df) | 578.864 | 578.864 | 4.5e-13 | ok |
| REML log-likelihood | -16.8455 | -16.8455 | 2.1e-14 | ok |

### Three-level model, districts and effect sizes within districts (REML)

| Three-level model, districts and effect sizes within districts (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 1.6e-11 | ok |
| z value | 2.18451 | 2.18451 | 3.7e-10 | ok |
| p value | 0.0289249 | 0.0289249 | 2.7e-11 | ok |
| CI lower | 0.0189866 | 0.0189866 | 2.8e-11 | ok |
| CI upper | 0.35044 | 0.35044 | 3.4e-11 | ok |
| Variance between districts (sigma^2.1) | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| Variance within districts (sigma^2.2) | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Q statistic (55 df) | 578.864 | 578.864 | 3.4e-13 | ok |
| REML log-likelihood | -7.95872 | -7.95872 | 5.3e-15 | ok |
| Deviance | 15.9174 | 15.9174 | 3.0e-14 | ok |
| AIC | 21.9174 | 21.9174 | 2.8e-14 | ok |
| BIC | 27.9394 | 27.9394 | 4.3e-14 | ok |

### Profile-likelihood confidence intervals for the variance components

| Profile-likelihood confidence intervals for the variance components | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma^2.1: estimate | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| sigma^2.1: lower limit | 0.0222328 | 0.0222328 | 1.2e-13 | ok |
| sigma^2.1: upper limit | 0.207242 | 0.207242 | 3.0e-15 | ok |
| sigma.1 (square root): lower limit | 0.149107 | 0.149107 | 4.1e-13 | ok |
| sigma.1 (square root): upper limit | 0.455238 | 0.455238 | 2.4e-15 | ok |
| sigma^2.2: estimate | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| sigma^2.2: lower limit | 0.0162735 | 0.0162735 | 8.4e-14 | ok |
| sigma^2.2: upper limit | 0.0628255 | 0.0628255 | 1.3e-14 | ok |
| sigma.2 (square root): lower limit | 0.127568 | 0.127568 | 3.3e-13 | ok |
| sigma.2 (square root): upper limit | 0.25065 | 0.25065 | 2.7e-14 | ok |

### Likelihood-ratio tests of the variance components

| Likelihood-ratio tests of the variance components | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Between districts = 0: LRT statistic | 17.7736 | 17.7736 | 3.6e-14 | ok |
| Between districts = 0: p value | 2.48818e-05 | 2.48818e-05 | 4.2e-19 | ok |
| Between districts = 0: log-likelihood of the reduced model | -16.8455 | -16.8455 | 3.2e-14 | ok |
| Within districts = 0: LRT statistic | 48.5155 | 48.5155 | 1.8e-13 | ok |
| Within districts = 0: p value | 3.27688e-12 | 3.27688e-12 | 3.1e-25 | ok |
| Within districts = 0: log-likelihood of the reduced model | -32.2165 | -32.2165 | 9.9e-14 | ok |

### Profile likelihood of the two variance components (20 grid points each)

| Profile likelihood of the two variance components (20 grid points each) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma^2.1: first grid value | 0.0162655 | 0.0162655 | 7.8e-12 | ok |
| sigma^2.1: last grid value | 0.260248 | 0.260248 | 1.2e-10 | ok |
| sigma^2.1: log-likelihood at grid point 1 | -10.9799 | -10.9799 | 1.7e-09 | ok |
| sigma^2.1: log-likelihood at grid point 10 | -8.72572 | -8.72572 | 9.9e-10 | ok |
| sigma^2.1: log-likelihood at grid point 20 | -10.6046 | -10.6046 | 1.6e-09 | ok |
| sigma^2.1: maximum log-likelihood | -7.95872 | -7.95872 | 5.3e-15 | ok |
| sigma^2.2: first grid value | 0.00818413 | 0.00818413 | 2.5e-12 | ok |
| sigma^2.2: last grid value | 0.130946 | 0.130946 | 3.9e-11 | ok |
| sigma^2.2: log-likelihood at grid point 1 | -14.3356 | -14.3356 | 2.2e-09 | ok |
| sigma^2.2: log-likelihood at grid point 10 | -10.2146 | -10.2146 | 1.9e-09 | ok |
| sigma^2.2: log-likelihood at grid point 20 | -16.5278 | -16.5278 | 3.6e-09 | ok |
| sigma^2.2: maximum log-likelihood | -7.95872 | -7.95872 | 5.3e-15 | ok |

### Two specifications of the same model, and the common mistake

| Two specifications of the same model, and the common mistake | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Nested shorthand: sigma^2 (districts) | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| Nested shorthand: sigma^2 (effect sizes) | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Unique id (study) instead: sigma^2 (districts) | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| Unique id (study) instead: sigma^2 (effect sizes) | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Unique id (study) instead: log-likelihood | -7.95872 | -7.95872 | 5.3e-15 | ok |
| Crossed by mistake: sigma^2 (districts) | 0.0813913 | 0.0813913 | 6.0e-12 | ok |
| Crossed by mistake: sigma^2 (school numbers) | 0.000951015 | 0.000951015 | 1.9e-12 | ok |
| Crossed by mistake: estimate | 0.19132 | 0.19132 | 3.9e-12 | ok |
| Crossed by mistake: log-likelihood | -30.5102 | -30.5102 | 8.5e-14 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Profile likelihood of the between-district variance, R](../../analyses/konstantopoulos2011_files/profile_sigma2_1_R.png)

![Profile likelihood of the within-district variance, R](../../analyses/konstantopoulos2011_files/profile_sigma2_2_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 58 quantities. The largest absolute difference from R in any of them is 3.9e-09;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The variance components come from a numerical optimiser and the
profile intervals from repeated optimisation, so they agree less tightly than closed-form quantities.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
