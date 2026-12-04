# Why the omnibus test and the tests of single coefficients can disagree

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Why the omnibus test and the tests of single coefficients can disagree</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:diff_omnibus_vs_individual_tests).

Checked against R <code>metafor</code> 5.3-4: 41 values, largest difference 1.1e-11. [Details](../r-check/notes/diff-omnibus-vs-individual-tests.md)

## Description

In a meta-regression with several coefficients, two kinds of tests are reported. The omnibus test asks whether all the moderator coefficients are zero at once (a Wald-type chi-square test with as many degrees of freedom as coefficients). The individual tests ask the same about one coefficient at a time. The two can disagree: an omnibus test that is not significant next to one significant coefficient, or an omnibus test that is significant with no significant coefficient. Neither is a software fault. This page shows one example of each, using the metadat data sets `dat.bangertdrowns2004` (writing-to-learn interventions, effect size is a standardised mean gain) and `dat.bcg` (BCG vaccine trials, log risk ratio), and uses `anova()` for the joint and contrast tests and `vif()` to look at overlap between predictors.

## Code

1. Fit a meta-regression with grade (four levels) as a factor; compare the omnibus test of the three grade coefficients with each coefficient test and with one contrast.
2. Fit a meta-regression of the BCG trials on year, absolute latitude and allocation method; compare the omnibus test with the coefficient tests, and test groups of coefficients with `anova(btt = ...)`.
3. Check the overlap between predictors with `vif()` and the correlation of year and latitude, and refit latitude alone.

```python
# Omnibus test versus tests of individual coefficients in meta-regression (dat.bangertdrowns2004 and dat.bcg)
import numpy as np
import metafor as mf

## Example 1: school grade as a categorical moderator (4 levels, so 3 coefficients next to the intercept)
bd = mf.load_dataset("dat.bangertdrowns2004")
fit1 = mf.rma("yi", "vi", mods="~ factor(grade)", data=bd, method="REML")
print(fit1.beta, fit1.pval, fit1.QM, fit1.QMp)
an1 = mf.anova(fit1, btt=[2, 3, 4])             # omnibus test of the three grade coefficients
an1c = mf.anova(fit1, X=[[0, -1, 1, 0]])        # one contrast: grade 3 versus grade 2

## Example 2: three moderators for the BCG trials (log risk ratios)
bcg = mf.load_dataset("dat.bcg")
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

The data come from the metadat collection (`dat.bangertdrowns2004` and `dat.bcg`); no rows are shown here. These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[ 0.26390547 -0.37269264  0.02484665 -0.0155272 ] [0.00328956 0.02884186 0.85548659 0.89352562] 5.974777216579485 0.11284383747591531
[-1.44983569e+01  7.48061547e-03 -2.35577464e-02 -3.42068520e-01
  1.00978547e-02] [0.70571499 0.70032054 0.07481946 0.4131615  0.98196532] 9.525397178247607 0.04922799963561591
```

## Results

### Example 1: omnibus test not significant, one coefficient significant

With grade as a factor the omnibus test of the three grade coefficients gives QM(3) = 5.975, p = 0.1128, so there is no clear evidence that the grade levels differ. Yet the coefficient of grade 2 against grade 1 has p = 0.0288, and the contrast between grade 3 and grade 2 has p = 0.0253.

### Example 2: omnibus test just significant, no coefficient significant

For the 13 BCG trials the omnibus test of year, latitude and allocation method gives QM(4) = 9.525, p = 0.0492, while the p values of the four moderator coefficients are 0.700, 0.075, 0.413 and 0.982.

| Example 2: three moderators (BCG data, 13 trials) | Python |
|---|---|
| Estimate, Intercept | -14.4984 |
| Estimate, year | 0.00748062 |
| Estimate, ablat (absolute latitude) | -0.0235577 |
| Estimate, alloc: random versus alternate | -0.342069 |
| Estimate, alloc: systematic versus alternate | 0.0100979 |
| p value, Intercept | 0.705715 |
| p value, year | 0.700321 |
| p value, ablat (absolute latitude) | 0.0748195 |
| p value, alloc: random versus alternate | 0.413161 |
| p value, alloc: systematic versus alternate | 0.981965 |
| Omnibus QM (4 df) | 9.5254 |
| Omnibus p value | 0.049228 |
| Year and latitude together: QM (2 df) | 7.33331 |
| Year and latitude together: p value | 0.0255618 |
| Allocation method together: QM (2 df) | 1.36628 |
| Allocation method together: p value | 0.505028 |
| tau^2 | 0.179594 |

### Overlap between the predictors

| Overlap between the predictors (BCG data) | Python |
|---|---|
| VIF, year | 1.91482 |
| VIF, ablat | 1.76973 |
| VIF, alloc random | 2.08577 |
| VIF, alloc systematic | 2.01932 |
| Generalised VIF, the two allocation coefficients | 1.23392 |
| Correlation of year and latitude | -0.663057 |
| Latitude alone: slope | -0.0291017 |
| Latitude alone: p value of the slope | 5.24586e-05 |

The correlation between year and latitude is -0.66, and the variance inflation factors of year and latitude are about 1.9 and 1.8. Latitude on its own has a slope with p = 0.00005.
The figure shows that single-predictor regression.

![Log risk ratio against latitude, Python](diff-omnibus-vs-individual-tests_files/fig-regplot-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:diff_omnibus_vs_individual_tests).

## How to read this

The omnibus test spreads its power over all coefficients. If only one of three coefficients is away from zero, a 3-df test is less powerful against that one alternative than a 1-df test of that coefficient. The single test can also be a chance finding: with several coefficients, or several possible contrasts (here six pairs of grade levels), the chance that at least one is nominally significant is well above 5 percent. The data cannot say which explanation holds. When predictors overlap, the data cannot say which predictor carries the effect, so each coefficient has a large standard error, while the model as a whole still explains something. Here year and latitude are correlated (-0.66); tested together they give QM(2) = 7.33, p = 0.0256, and latitude alone is clearly significant.


## Not run on this page

- `vif(sim = TRUE)` (simulated VIFs) is not run here: it relies on random simulation, and the page compares only deterministic quantities. The models on this page are `rma.uni` fits.

## Credit

Inspired by the page "Difference Between the Omnibus Test and Individual Tests" on the <code>metafor</code> project site; see the original for the R version:
[https://www.metafor-project.org/doku.php/tips:diff_omnibus_vs_individual_tests](https://www.metafor-project.org/doku.php/tips:diff_omnibus_vs_individual_tests). The code and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
