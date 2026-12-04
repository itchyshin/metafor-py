# Testing factors and linear combinations of coefficients

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Testing factors and linear combinations of coefficients</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:testing_factors_lincoms).

Checked against R <code>metafor</code> 5.3-4: 71 values, 4 of them above the tolerance of the check (largest difference 6.8e-05). The recorded reason is on the [details page](../r-check/notes/testing-factors-lincoms.md).

## Description

When a meta-regression contains a categorical moderator, the individual coefficient tests answer narrow questions (each level against the reference level). Most analyses need broader ones: does the factor as a whole matter, what is the mean of one level, how do two non-reference levels differ, and which pairs of levels differ at all? In <code>metafor</code> all of these are linear hypotheses about the coefficient vector, and `anova()` tests any of them through its `btt` (a set of coefficients tested jointly) and `X` (a matrix of linear combinations) arguments. This page shows the pattern on the BCG vaccine trials with allocation method (alternate, random, systematic) as the factor, and also shows how to predict the mean of each level, how to build all pairwise comparisons with `pairmat()`, how the Knapp and Hartung adjustment changes the tests, and how a permutation test of the omnibus hypothesis compares.

The data come from `dat.bcg` (Python: `load_dataset("dat.bcg")`); 13 trials, with the counts used by `escalc` to form log risk ratios and the allocation method as a three-level factor. The rows are not shown here.

## Code

1. Fit the model with the factor, `~ alloc` (REML); the first level, alternate, is the reference. Fit the same model without an intercept, `~ alloc - 1`, so that each coefficient is a level mean.
2. Test the factor as a whole: `anova(res, btt = 2:3)` tests both differences from the reference at once.
3. Test one linear combination: the mean of the random level is the intercept plus the first difference, a contrast with weights (1, 1, 0).
4. Build all pairwise differences from the no-intercept fit with `pairmat()` and test them with `anova(res0, X = ...)`.
5. Predict the mean of each level with `predict(newmods = ...)`.
6. Repeat with the Knapp and Hartung adjustment (`test = "knha"`).
7. Run a permutation test of the omnibus hypothesis.

```python
# Testing a factor and linear combinations of its coefficients: the BCG vaccine trials
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.bcg")
dat = mf.escalc(measure="RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)

# Allocation method (three levels) as a factor; the first level (alternate) is the reference
res  = mf.rma(dat["yi"], dat["vi"], mods="~ alloc", data=dat, method="REML")
res0 = mf.rma(dat["yi"], dat["vi"], mods="~ alloc - 1", data=dat, method="REML")   # same model, one mean per level
print(res)

# 1. Omnibus test of the factor: are the two differences from the reference both zero?
a_omni = mf.anova(res, btt=[2, 3])

# 2. One linear combination: the mean of the "random" level is intercept + first difference
a_lin = mf.anova(res, X=np.array([1.0, 1, 0]))

# 3. All pairwise differences between the levels, built with pairmat() from the no-intercept fit
PM = mf.pairmat(res0, btt=[1, 2, 3])
print(PM)
a_pair = mf.anova(res0, X=np.asarray(PM, float))

# 4. Predicted mean for each level straight from the model with an intercept
pred = mf.predict(res, newmods=np.array([[0.0, 0], [1, 0], [0, 1]]))

# 5. The same omnibus test and contrasts with the Knapp and Hartung adjustment (t and F tests)
resk = mf.rma(dat["yi"], dat["vi"], mods="~ alloc - 1", data=dat, method="REML", test="knha")
k_omni = mf.anova(resk, btt=[1, 2, 3])
k_pair = mf.anova(resk, X=np.asarray(PM, float))

# 6. Permutation test of the omnibus test: exact version (all 25740 distinct rearrangements of the allocation labels)
perm = mf.permutest(res, exact=True)
print(perm)

# The random version (1000 draws) is a Monte Carlo approximation of the exact test
permr = mf.permutest(res, iter=1000, seed=1234)
```

## Output

What the code above prints:

```text
Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val < .0001

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.7675, p-val = 0.4132

Model Results:

                 estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt           -0.5180  0.4412  -1.1740  0.2404  -1.3827  0.3468    
allocrandom       -0.4478  0.5158  -0.8682  0.3853  -1.4588  0.5632    
allocsystematic    0.0890  0.5600   0.1590  0.8737  -1.0086  1.1867    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

[[-1.  1.  0.]
 [-1.  0.  1.]
 [ 0. -1.  1.]]
<permutest.rma.uni exact_iter=25740 pval=[0.658792 0.422566 0.869609] QMp=0.461186>
```

## Results

### The factor as a whole

The intercept (-0.5180) is the estimated mean log risk ratio for alternate allocation; the other two coefficients are differences from it (-0.4478 for random, 0.0890 for systematic allocation, neither significant on its own).
The omnibus test of the two differences gives QM = 1.7675 on 2 degrees of freedom (p = 0.4132), so there is no evidence that the allocation method matters. The residual tau^2 is 0.3615.

| Omnibus test and one linear combination | Python |
|---|---|
| anova(btt = 2:3): QM | 1.76751 |
| anova(btt = 2:3): p value | 0.413228 |
| Mean of the random level (intercept + first difference): estimate | -0.965774 |
| Mean of the random level: standard error | 0.267244 |
| Mean of the random level: p value | 0.000301706 |

### All pairwise differences

`pairmat(res0, btt = 1:3)` returns a matrix with one row per pair of coefficients: a -1 and a +1 in the columns of the two levels being compared (three rows for three levels). Passing it to `anova(res0, X = ...)` tests every
pairwise difference in one call. The three differences are -0.4478, 0.0890 and 0.5369; none is significant, and the last one (systematic minus random) is a comparison that the model with an intercept does not report directly. The
estimates for the first two are the same as the coefficients of the model with an intercept, as they must be. These p values are not adjusted for the fact that three comparisons were made.

### Predicted level means

The prediction for each level is a linear combination of the coefficients, so `predict()` with a `newmods` matrix of dummy codes reproduces the three level means. The 95 percent confidence interval is for the mean; the prediction interval adds tau^2 and describes
where a new trial's true effect would fall.

| Predicted mean for each allocation method | Python |
|---|---|
| alternate: predicted mean | -0.517956 |
| alternate: standard error | 0.441194 |
| alternate: confidence interval, lower | -1.38268 |
| alternate: confidence interval, upper | 0.346769 |
| alternate: prediction interval, lower | -1.97961 |
| alternate: prediction interval, upper | 0.943703 |
| random: predicted mean | -0.965774 |
| random: standard error | 0.267244 |
| random: confidence interval, lower | -1.48956 |
| random: confidence interval, upper | -0.441986 |
| random: prediction interval, lower | -2.25537 |
| random: prediction interval, upper | 0.32382 |
| systematic: predicted mean | -0.428918 |
| systematic: standard error | 0.344945 |
| systematic: confidence interval, lower | -1.105 |
| systematic: confidence interval, upper | 0.247162 |
| systematic: prediction interval, lower | -1.78751 |
| systematic: prediction interval, upper | 0.929678 |

### Knapp and Hartung adjustment

With `test = "knha"` the tests use t and F distributions with 10 degrees of freedom (k - p) and a rescaled variance of the estimates, so standard errors and p values change but the point estimates do not. The omnibus test of the three means being equal to zero (in the no-intercept model, `btt = 1:3`) becomes an F test.

| Knapp and Hartung adjustment (no-intercept model) | Python |
|---|---|
| alternate: mean | -0.517956 |
| alternate: standard error | 0.421947 |
| random: mean | -0.965774 |
| random: standard error | 0.255585 |
| systematic: mean | -0.428918 |
| systematic: standard error | 0.329897 |
| Omnibus test of all three means: F value | 5.82521 |
| Omnibus test: p value | 0.014421 |
| Omnibus test: numerator df | 3 |
| Omnibus test: denominator df | 10 |
| random minus alternate: difference | -0.447818 |
| random minus alternate: standard error | 0.493319 |
| random minus alternate: p value | 0.385355 |
| systematic minus alternate: difference | 0.0890381 |
| systematic minus alternate: standard error | 0.535604 |
| systematic minus alternate: p value | 0.871282 |
| systematic minus random: difference | 0.536856 |
| systematic minus random: standard error | 0.41732 |
| systematic minus random: p value | 0.227274 |
| Degrees of freedom of each contrast test | 10 |

### Permutation test

With 13 trials and the allocation counts, there are 25740 distinct rearrangements of the labels, so the permutation test can be enumerated exactly (`exact = TRUE`) rather than approximated by random draws.

## How to read this

`btt` picks coefficients to be tested jointly (a chi-square test with as many degrees of freedom as coefficients); `X` takes a matrix whose rows are linear combinations tested one by one (each with its own z or t test) and, when the rows are independent, also jointly. With three rows that are linearly dependent (the pairwise differences of three levels have rank 2), the joint test is not defined and is reported as missing. Do not refit to get another comparison. The same fitted object answers the omnibus question, any contrast between levels, and the level means; only the contrast matrix changes. Pairwise tests from `pairmat()` are unadjusted. If all pairs are of interest, adjust the p values (for example with a Holm or Bonferroni correction applied to the vector of p values), or report the omnibus test first and the pairs as follow-up.


## Not yet available

Use the exact version where it is feasible.

## Credit

Inspired by the "Testing Factors and Linear Combinations of Coefficients" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:testing_factors_lincoms](https://www.metafor-project.org/doku.php/tips:testing_factors_lincoms); see the original for the R version. The text, code and examples on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
