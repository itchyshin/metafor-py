# Why the omnibus test and the tests of single coefficients can disagree

## Description

In a meta-regression with several coefficients, two kinds of tests are reported. The omnibus test asks whether all the moderator
coefficients are zero at once (a Wald-type chi-square test with as many degrees of freedom as coefficients). The individual tests ask the
same about one coefficient at a time. The two can disagree: an omnibus test that is not significant next to one significant coefficient, or an
omnibus test that is significant with no significant coefficient. Neither is a software fault. This page shows one example of each, using the
metadat data sets `dat.bangertdrowns2004` (writing-to-learn interventions, effect size is a standardised mean gain) and `dat.bcg` (BCG
vaccine trials, log risk ratio), and uses `anova()` for the joint and contrast tests and `vif()` to look at overlap between predictors. The same
steps are run in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit a meta-regression with grade (four levels) as a factor; compare the omnibus test of the three grade coefficients with each coefficient test and with one contrast.
2. Fit a meta-regression of the BCG trials on year, absolute latitude and allocation method; compare the omnibus test with the coefficient tests, and test groups of coefficients with `anova(btt = ...)`.
3. Check the overlap between predictors with `vif()` and the correlation of year and latitude, and refit latitude alone.
4. Compare the numbers across languages.

### R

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

### Python

```python
# Omnibus test versus tests of individual coefficients in meta-regression (dat.bangertdrowns2004 and dat.bcg)
import numpy as np
import metadat
import metafor as mf

## Example 1: school grade as a categorical moderator (4 levels, so 3 coefficients next to the intercept)
bd = metadat.load("dat.bangertdrowns2004")
fit1 = mf.rma("yi", "vi", mods="~ factor(grade)", data=bd, method="REML")
print(fit1.beta, fit1.pval, fit1.QM, fit1.QMp)
an1 = mf.anova(fit1, btt=[2, 3, 4])             # omnibus test of the three grade coefficients
an1c = mf.anova(fit1, X=[[0, -1, 1, 0]])        # one contrast: grade 3 versus grade 2

## Example 2: three moderators for the BCG trials (log risk ratios)
bcg = metadat.load("dat.bcg")
dat = mf.escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
dat = dict(yi=np.asarray(dat["yi"]), vi=np.asarray(dat["vi"]), year=bcg["year"], ablat=bcg["ablat"], alloc=bcg["alloc"])
fit2 = mf.rma("yi", "vi", mods="~ year + ablat + alloc", data=dat, method="REML")
print(fit2.beta, fit2.pval, fit2.QM, fit2.QMp)
an2 = mf.anova(fit2, btt=[2, 3, 4, 5])          # omnibus test of all moderators
an2_yl = mf.anova(fit2, btt=[2, 3])             # year and latitude together
an2_al = mf.anova(fit2, btt=[4, 5])             # allocation method together

# Is the omnibus result explained by overlap between predictors?
v = mf.vif(fit2)                                # variance inflation factor of each coefficient
v_al = mf.vif(fit2, btt=[4, 5])                 # generalised VIF for the allocation block
r_ya = np.corrcoef(dat["year"], dat["ablat"])[0, 1]
fit_lat = mf.rma("yi", "vi", mods="~ ablat", data=dat, method="REML")   # latitude on its own
```

### Julia

```julia
# Omnibus test versus tests of individual coefficients in meta-regression (dat.bangertdrowns2004 and dat.bcg)
using Metafor, Metadat, Statistics

## Example 1: school grade as a categorical moderator (4 levels, so 3 coefficients next to the intercept)
bd = dat_bangertdrowns2004()
fit1 = rma(bd.yi, bd.vi; mods = "~ factor(grade)", data = bd, method = "REML")
println(fit1.beta, " ", fit1.pval, " ", fit1.QM, " ", fit1.QMp)
an1 = anova(fit1; btt = [2, 3, 4])              # omnibus test of the three grade coefficients
an1c = anova(fit1; X = [0 -1 1 0])              # one contrast: grade 3 versus grade 2

## Example 2: three moderators for the BCG trials (log risk ratios)
bcg = dat_bcg()
es = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, data = bcg)
dat = (yi = es.yi, vi = es.vi, year = bcg.year, ablat = bcg.ablat, alloc = bcg.alloc)
fit2 = rma(dat.yi, dat.vi; mods = "~ year + ablat + alloc", data = dat, method = "REML")
println(fit2.beta, " ", fit2.pval, " ", fit2.QM, " ", fit2.QMp)
an2 = anova(fit2; btt = [2, 3, 4, 5])           # omnibus test of all moderators
an2_yl = anova(fit2; btt = [2, 3])              # year and latitude together
an2_al = anova(fit2; btt = [4, 5])              # allocation method together

# Is the omnibus result explained by overlap between predictors?
v = vif(fit2)                                   # variance inflation factor of each coefficient
v_al = vif(fit2; btt = [4, 5])                  # generalised VIF for the allocation block
r_ya = cor(dat.year, dat.ablat)
fit_lat = rma(dat.yi, dat.vi; mods = "~ ablat", data = dat, method = "REML")   # latitude on its own
```

The data come from the metadat packages (`dat.bangertdrowns2004` and `dat.bcg`); no rows are shown here. These snippets run on their own once the package and the data package
are installed. The scripts that produced the saved results (`tips-diff-omnibus-vs-individual-tests.R`, `tips-diff-omnibus-vs-individual-tests.py`, `tips-diff-omnibus-vs-individual-tests.jl`) run these snippets and additionally write the numbers to a results file;
`fig_tips-diff-omnibus-vs-individual-tests.R`, `.py` and `.jl` draw the figure.

## Results

### Example 1: omnibus test not significant, one coefficient significant

With grade as a factor the omnibus test of the three grade coefficients gives QM(3) = 5.975, p = 0.1128, so there is no clear evidence that the grade levels
differ. Yet the coefficient of grade 2 against grade 1 has p = 0.0288, and the contrast between grade 3 and grade 2 has p = 0.0253. (R metafor 5.3-4 values.)

| Example 1: grade as a factor (Bangert-Drowns data, 48 studies) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate, Intercept (grade 1) | 0.263905 | 0.263905 | 0.263905 | 7.2e-16 | ok |
| Estimate, grade 2 versus grade 1 | -0.372693 | -0.372693 | -0.372693 | 5.6e-16 | ok |
| Estimate, grade 3 versus grade 1 | 0.0248467 | 0.0248467 | 0.0248467 | 6.1e-16 | ok |
| Estimate, grade 4 versus grade 1 | -0.0155272 | -0.0155272 | -0.0155272 | 5.5e-16 | ok |
| p value, Intercept (grade 1) | 0.00328956 | 0.00328956 | 0.00328956 | 2.7e-17 | ok |
| p value, grade 2 versus grade 1 | 0.0288419 | 0.0288419 | 0.0288419 | 1.5e-16 | ok |
| p value, grade 3 versus grade 1 | 0.855487 | 0.855487 | 0.855487 | 3.2e-15 | ok |
| p value, grade 4 versus grade 1 | 0.893526 | 0.893526 | 0.893526 | 3.7e-15 | ok |
| Omnibus QM (3 df) | 5.97478 | 5.97478 | 5.97478 | 1.4e-14 | ok |
| Omnibus p value | 0.112844 | 0.112844 | 0.112844 | 6.9e-16 | ok |
| tau^2 | 0.0539392 | 0.0539392 | 0.0539392 | 1.4e-17 | ok |
| QE (44 df) | 102.004 | 102.004 | 102.004 | 3.6e-13 | ok |
| Contrast grade 3 minus grade 2: estimate | 0.397539 | 0.397539 | 0.397539 | 5.6e-17 | ok |
| Contrast: standard error | 0.17767 | 0.17767 | 0.17767 | 1.4e-16 | ok |
| Contrast: z value | 2.23752 | 2.23752 | 2.23752 | 2.2e-15 | ok |
| Contrast: p value | 0.0252525 | 0.0252525 | 0.0252525 | 1.9e-16 | ok |

### Example 2: omnibus test just significant, no coefficient significant

For the 13 BCG trials the omnibus test of year, latitude and allocation method gives QM(4) = 9.525, p = 0.0492, while the p values of the four moderator coefficients are
0.700, 0.075, 0.413 and 0.982. (R metafor 5.3-4 values.)

| Example 2: three moderators (BCG data, 13 trials) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate, Intercept | -14.4984 | -14.4984 | -14.4984 | 9.8e-12 | ok |
| Estimate, year | 0.00748062 | 0.00748062 | 0.00748062 | 2.0e-15 | ok |
| Estimate, ablat (absolute latitude) | -0.0235577 | -0.0235577 | -0.0235577 | 3.8e-15 | ok |
| Estimate, alloc: random versus alternate | -0.342069 | -0.342069 | -0.342069 | 9.5e-14 | ok |
| Estimate, alloc: systematic versus alternate | 0.0100979 | 0.0100979 | 0.0100979 | 3.0e-13 | ok |
| p value, Intercept | 0.705715 | 0.705715 | 0.705715 | 4.8e-13 | ok |
| p value, year | 0.700321 | 0.700321 | 0.700321 | 2.2e-13 | ok |
| p value, ablat (absolute latitude) | 0.0748195 | 0.0748195 | 0.0748195 | 3.9e-13 | ok |
| p value, alloc: random versus alternate | 0.413161 | 0.413161 | 0.413161 | 3.8e-13 | ok |
| p value, alloc: systematic versus alternate | 0.981965 | 0.981965 | 0.981965 | 5.1e-13 | ok |
| Omnibus QM (4 df) | 9.5254 | 9.5254 | 9.5254 | 1.8e-11 | ok |
| Omnibus p value | 0.049228 | 0.049228 | 0.049228 | 3.7e-13 | ok |
| Year and latitude together: QM (2 df) | 7.33331 | 7.33331 | 7.33331 | 1.7e-11 | ok |
| Year and latitude together: p value | 0.0255618 | 0.0255618 | 0.0255618 | 2.2e-13 | ok |
| Allocation method together: QM (2 df) | 1.36628 | 1.36628 | 1.36628 | 5.1e-13 | ok |
| Allocation method together: p value | 0.505028 | 0.505028 | 0.505028 | 1.3e-13 | ok |
| tau^2 | 0.179594 | 0.179594 | 0.179594 | 5.2e-13 | ok |

### Overlap between the predictors

| Overlap between the predictors (BCG data) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| VIF, year | 1.91482 | 1.91482 | 1.91482 | 1.1e-13 | ok |
| VIF, ablat | 1.76973 | 1.76973 | 1.76973 | 2.8e-13 | ok |
| VIF, alloc random | 2.08577 | 2.08577 | 2.08577 | 1.2e-14 | ok |
| VIF, alloc systematic | 2.01932 | 2.01932 | 2.01932 | 2.9e-13 | ok |
| Generalised VIF, the two allocation coefficients | 1.23392 | 1.23392 | 1.23392 | 2.3e-13 | ok |
| Correlation of year and latitude | -0.663057 | -0.663057 | -0.663057 | 4.4e-16 | ok |
| Latitude alone: slope | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| Latitude alone: p value of the slope | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.7e-18 | ok |

The correlation between year and latitude is -0.66, and the variance inflation factors of year and latitude are about 1.9 and 1.8. Latitude on its own has a slope with p = 0.00005.
The figure shows that single-predictor regression; each language draws it with its own plot function.

| R | Python | Julia |
|---|---|---|
| ![Log risk ratio against latitude, R](fig-regplot-R.png) | ![Log risk ratio against latitude, Python](fig-regplot-Python.png) | ![Log risk ratio against latitude, Julia](fig-regplot-Julia.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 41 quantities. The largest absolute difference from R in any of them is 1.8e-11; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The heterogeneity estimate is found by an iterative search (REML by Fisher scoring), but the three implementations follow the same algorithm and stop at the same point; the Wald tests and VIFs are closed-form functions of the fitted model, so tight agreement is expected.

## How to read it

- **Why the omnibus test can be quiet when a coefficient is not.** The omnibus test spreads its power over all coefficients. If only one of three coefficients is away from zero, a 3-df test is less powerful against that one
  alternative than a 1-df test of that coefficient. The single test can also be a chance finding: with several coefficients, or several possible contrasts (here six pairs of grade levels), the chance that at least one is
  nominally significant is well above 5 percent. The data cannot say which explanation holds.
- **Why the omnibus test can be significant when no coefficient is.** When predictors overlap, the data cannot say which predictor carries the effect, so each coefficient has a large standard error, while the model as a whole still
  explains something. Here year and latitude are correlated (-0.66); tested together they give QM(2) = 7.33, p = 0.0256, and latitude alone is clearly significant. With only 13 trials, four moderator coefficients is a lot to estimate, so read
  the individual p values with care.
- **VIF.** A variance inflation factor is the factor by which the variance of a coefficient is inflated by overlap with the other predictors. The generalised VIF of a block of coefficients (`btt`) does the same for the group.
- **Practical advice.** Decide before looking which test answers the question (a global one or specific contrasts); do not search for the pattern that gives a small p value; and with a small number of studies, keep the model small.

## Not run on this page

- `vif(sim = TRUE)` (simulated VIFs) is not run here: it relies on random simulation, and the page compares only deterministic quantities. The models on this page are `rma.uni` fits. As a separate spot check, `vif()` with `reestimate = TRUE` on a small `rma.mv` fit of the BCG data ran without error in R, Python and Julia and gave the same two values to the printed digits; those numbers are not part of the tables above.

## Credit

Inspired by the page "Difference Between the Omnibus Test and Individual Tests" on the metafor project site; see the original for the R version:
https://www.metafor-project.org/doku.php/tips:diff_omnibus_vs_individual_tests. The code and figures on this page were written for this project.
