# Numbers checked against R: Why the omnibus test and the tests of single coefficients can disagree

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Why the omnibus test and the tests of single coefficients can disagree</p>
```

This page is for readers who want to see how closely the numbers of [Why the omnibus test and the tests of single coefficients can disagree](../../notes/diff-omnibus-vs-individual-tests.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Why the omnibus test and the tests of single coefficients can disagree](../../notes/diff-omnibus-vs-individual-tests.md)

```{raw} html
<p class="count-line" data-n="41" data-big="1.1e-11" data-bad="0"><strong>Values listed on this page: 41</strong> (Python beside R, in the tables below). Largest difference 1.1e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Omnibus test versus tests of individual coefficients in meta-regression (dat.bangertdrowns2004 and dat.bcg)
library(metafor)

## Example 1: school grade as a categorical moderator (4 levels, so 3 coefficients next to the intercept)
fit1 <- rma(yi, vi, mods = ~ factor(grade), data = dat.bangertdrowns2004, method = "REML")
fit1
anova(fit1, btt = 2:4)                  # omnibus test of the three grade coefficients
anova(fit1, X = c(0, -1, 1, 0))         # one contrast: grade 3 versus grade 2

## Example 2: three moderators for the BCG trials (log risk ratios)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
fit2 <- rma(yi, vi, mods = ~ year + ablat + alloc, data = dat, method = "REML")
fit2
anova(fit2, btt = 2:5)                  # omnibus test of all moderators
anova(fit2, btt = 2:3)                  # year and latitude together
anova(fit2, btt = 4:5)                  # allocation method together

# Is the omnibus result explained by overlap between predictors?
vif(fit2)                               # variance inflation factor of each coefficient
vif(fit2, btt = 4:5)                    # generalised VIF for the allocation block
cor(dat$year, dat$ablat)
fit_lat <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")   # latitude on its own
```

## Python beside R

### Example 1: omnibus test not significant, one coefficient significant

| Example 1: grade as a factor (Bangert-Drowns data, 48 studies) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate, Intercept (grade 1) | 0.263905 | 0.263905 | 7.2e-16 | ok |
| Estimate, grade 2 versus grade 1 | -0.372693 | -0.372693 | 1.7e-16 | ok |
| Estimate, grade 3 versus grade 1 | 0.0248467 | 0.0248467 | 3.0e-16 | ok |
| Estimate, grade 4 versus grade 1 | -0.0155272 | -0.0155272 | 3.6e-16 | ok |
| p value, Intercept (grade 1) | 0.00328956 | 0.00328956 | 2.7e-17 | ok |
| p value, grade 2 versus grade 1 | 0.0288419 | 0.0288419 | 1.5e-16 | ok |
| p value, grade 3 versus grade 1 | 0.855487 | 0.855487 | 1.4e-15 | ok |
| p value, grade 4 versus grade 1 | 0.893526 | 0.893526 | 2.4e-15 | ok |
| Omnibus QM (3 df) | 5.97478 | 5.97478 | 1.4e-14 | ok |
| Omnibus p value | 0.112844 | 0.112844 | 6.9e-16 | ok |
| tau^2 | 0.0539392 | 0.0539392 | 1.4e-17 | ok |
| QE (44 df) | 102.004 | 102.004 | 3.4e-13 | ok |
| Contrast grade 3 minus grade 2: estimate | 0.397539 | 0.397539 | 0 | ok |
| Contrast: standard error | 0.17767 | 0.17767 | 1.1e-16 | ok |
| Contrast: z value | 2.23752 | 2.23752 | 2.2e-15 | ok |
| Contrast: p value | 0.0252525 | 0.0252525 | 1.8e-16 | ok |

### Example 2: omnibus test just significant, no coefficient significant

| Example 2: three moderators (BCG data, 13 trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate, Intercept | -14.4984 | -14.4984 | 4.8e-12 | ok |
| Estimate, year | 0.00748062 | 0.00748062 | 1.8e-15 | ok |
| Estimate, ablat (absolute latitude) | -0.0235577 | -0.0235577 | 3.8e-15 | ok |
| Estimate, alloc: random versus alternate | -0.342069 | -0.342069 | 7.9e-14 | ok |
| Estimate, alloc: systematic versus alternate | 0.0100979 | 0.0100979 | 1.9e-13 | ok |
| p value, Intercept | 0.705715 | 0.705715 | 7.5e-14 | ok |
| p value, year | 0.700321 | 0.700321 | 1.0e-13 | ok |
| p value, ablat (absolute latitude) | 0.0748195 | 0.0748195 | 2.5e-13 | ok |
| p value, alloc: random versus alternate | 0.413161 | 0.413161 | 1.8e-13 | ok |
| p value, alloc: systematic versus alternate | 0.981965 | 0.981965 | 3.4e-13 | ok |
| Omnibus QM (4 df) | 9.5254 | 9.5254 | 1.1e-11 | ok |
| Omnibus p value | 0.049228 | 0.049228 | 2.2e-13 | ok |
| Year and latitude together: QM (2 df) | 7.33331 | 7.33331 | 1.1e-11 | ok |
| Year and latitude together: p value | 0.0255618 | 0.0255618 | 1.4e-13 | ok |
| Allocation method together: QM (2 df) | 1.36628 | 1.36628 | 6.3e-14 | ok |
| Allocation method together: p value | 0.505028 | 0.505028 | 1.6e-14 | ok |
| tau^2 | 0.179594 | 0.179594 | 2.9e-13 | ok |

### Overlap between the predictors

| Overlap between the predictors (BCG data) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| VIF, year | 1.91482 | 1.91482 | 4.0e-14 | ok |
| VIF, ablat | 1.76973 | 1.76973 | 1.8e-13 | ok |
| VIF, alloc random | 2.08577 | 2.08577 | 1.2e-14 | ok |
| VIF, alloc systematic | 2.01932 | 2.01932 | 1.6e-13 | ok |
| Generalised VIF, the two allocation coefficients | 1.23392 | 1.23392 | 1.3e-13 | ok |
| Correlation of year and latitude | -0.663057 | -0.663057 | 1.1e-16 | ok |
| Latitude alone: slope | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Latitude alone: p value of the slope | 5.24586e-05 | 5.24586e-05 | 2.6e-19 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Log risk ratio against latitude, R](../../notes/diff-omnibus-vs-individual-tests_files/fig-regplot-R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 41 quantities. The largest absolute difference from R in any of them is 1.8e-11; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The heterogeneity estimate is found by an iterative search (REML by Fisher scoring), but the two implementations follow the same algorithm and stop at the same point; the Wald tests and VIFs are closed-form functions of the fitted model, so tight agreement is expected.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
