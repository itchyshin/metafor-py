# Testing factors and linear combinations of coefficients

## Description

When a meta-regression contains a categorical moderator, the individual coefficient tests answer narrow questions (each level against the reference level). Most analyses need broader ones: does the factor as a whole matter, what is the
mean of one level, how do two non-reference levels differ, and which pairs of levels differ at all? In metafor all of these are linear hypotheses about the coefficient vector, and `anova()` tests any of them through its
`btt` (a set of coefficients tested jointly) and `X` (a matrix of linear combinations) arguments. This page shows the pattern on the BCG vaccine trials with allocation method (alternate, random, systematic) as the factor, and also shows how to
predict the mean of each level, how to build all pairwise comparisons with `pairmat()`, how the Knapp and Hartung adjustment changes the tests, and how a permutation test of the omnibus hypothesis compares.
The R 5.3-4, Python and Julia versions are run side by side.

The data come from `dat.bcg` (Python: `metadat.load("dat.bcg")`; Julia: `Metadat.dat_bcg()`); 13 trials, with the counts used by `escalc` to form log risk ratios and the allocation method as a three-level factor. The rows are not shown here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the model with the factor, `~ alloc` (REML); the first level, alternate, is the reference. Fit the same model without an intercept, `~ alloc - 1`, so that each coefficient is a level mean.
2. Test the factor as a whole: `anova(res, btt = 2:3)` tests both differences from the reference at once.
3. Test one linear combination: the mean of the random level is the intercept plus the first difference, a contrast with weights (1, 1, 0).
4. Build all pairwise differences from the no-intercept fit with `pairmat()` and test them with `anova(res0, X = ...)`.
5. Predict the mean of each level with `predict(newmods = ...)`.
6. Repeat with the Knapp and Hartung adjustment (`test = "knha"`).
7. Run a permutation test of the omnibus hypothesis.

### R

```r
# Testing a factor and linear combinations of its coefficients: the BCG vaccine trials
library(metafor)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Allocation method (three levels) as a factor; the first level (alternate) is the reference
res  <- rma(yi, vi, mods = ~ alloc, data = dat, method = "REML")
res0 <- rma(yi, vi, mods = ~ alloc - 1, data = dat, method = "REML")   # same model, one mean per level
res

# 1. Omnibus test of the factor: are the two differences from the reference both zero?
a_omni <- anova(res, btt = 2:3)

# 2. One linear combination: the mean of the "random" level is intercept + first difference
a_lin <- anova(res, X = c(1, 1, 0))

# 3. All pairwise differences between the levels, built with pairmat() from the no-intercept fit
PM <- pairmat(res0, btt = 1:3)
PM
a_pair <- anova(res0, X = PM)

# 4. Predicted mean for each level straight from the model with an intercept
pred <- predict(res, newmods = rbind(c(0, 0), c(1, 0), c(0, 1)))

# 5. The same omnibus test and contrasts with the Knapp and Hartung adjustment (t and F tests)
resk <- rma(yi, vi, mods = ~ alloc - 1, data = dat, method = "REML", test = "knha")
k_omni <- anova(resk, btt = 1:3)
k_pair <- anova(resk, X = PM)

# 6. Permutation test of the omnibus test: exact version (all 25740 distinct rearrangements of the allocation labels)
perm <- permutest(res, exact = TRUE, progbar = FALSE)
perm

# The random version (1000 draws) is a Monte Carlo approximation of the exact test
set.seed(1234)
permr <- permutest(res, iter = 1000, progbar = FALSE)
```

### Python

```python
# Testing a factor and linear combinations of its coefficients: the BCG vaccine trials
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.bcg", as_frame=True)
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

### Julia

```julia
# Testing a factor and linear combinations of its coefficients: the BCG vaccine trials
using Metafor, Metadat

bcg = Metadat.dat_bcg()
dat = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, data = bcg)

# Allocation method (three levels) as a factor; the first level (alternate) is the reference
res  = rma(dat.yi, dat.vi; mods = "~ alloc", data = dat, method = "REML")
res0 = rma(dat.yi, dat.vi; mods = "~ alloc - 1", data = dat, method = "REML")   # same model, one mean per level
println(res)

# 1. Omnibus test of the factor: are the two differences from the reference both zero?
a_omni = anova(res; btt = [2, 3])

# 2. One linear combination: the mean of the "random" level is intercept + first difference
a_lin = anova(res; X = [1.0 1 0])

# 3. All pairwise differences between the levels, built with pairmat() from the no-intercept fit
PM = pairmat(res0; btt = [1, 2, 3])
println(PM)
a_pair = anova(res0; X = Matrix{Float64}(PM))

# 4. Predicted mean for each level straight from the model with an intercept
pred = predict(res; newmods = [0.0 0; 1 0; 0 1])

# 5. The same omnibus test and contrasts with the Knapp and Hartung adjustment (t and F tests)
resk = rma(dat.yi, dat.vi; mods = "~ alloc - 1", data = dat, method = "REML", test = "knha")
k_omni = anova(resk; btt = [1, 2, 3])
k_pair = anova(resk; X = Matrix{Float64}(PM))

# 6. Permutation test of the omnibus test: exact version (all 25740 distinct rearrangements of the allocation labels)
perm = permutest(res; exact = true)
println(perm)

# The random version (1000 draws) is a Monte Carlo approximation of the exact test
permr = permutest(res; iter = 1000, seed = 1234)
```

The scripts that produced the saved results (`lincoms.R`, `lincoms.py`, `lincoms.jl`) run these snippets and write the numbers to the results files.

## Results

### The factor as a whole

The intercept (-0.5180) is the estimated mean log risk ratio for alternate allocation; the other two coefficients are differences from it (-0.4478 for random, 0.0890 for systematic allocation, neither significant on its own).
The omnibus test of the two differences gives QM = 1.7675 on 2 degrees of freedom (p = 0.4132), so there is no evidence that the allocation method matters. The residual tau^2 is 0.3615.

| Model with an intercept (reference level alternate) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| alternate (intercept): estimate | -0.517956 | -0.517956 | -0.517956 | 2.7e-15 | ok |
| alternate (intercept): standard error | 0.441194 | 0.441194 | 0.441194 | 3.9e-16 | ok |
| alternate (intercept): p value | 0.2404 | 0.2404 | 0.2404 | 2.9e-15 | ok |
| random minus alternate: estimate | -0.447818 | -0.447818 | -0.447818 | 2.5e-15 | ok |
| random minus alternate: standard error | 0.515821 | 0.515821 | 0.515821 | 2.2e-16 | ok |
| random minus alternate: p value | 0.385304 | 0.385304 | 0.385304 | 2.6e-15 | ok |
| systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 0.0890381 | 2.9e-15 | ok |
| systematic minus alternate: standard error | 0.560035 | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic minus alternate: p value | 0.873679 | 0.873679 | 0.873679 | 4.0e-15 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 132.368 | 4.0e-13 | ok |

| Omnibus test and one linear combination | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| anova(btt = 2:3): QM | 1.76751 | 1.76751 | 1.76751 | 4.7e-15 | ok |
| anova(btt = 2:3): p value | 0.413228 | 0.413228 | 0.413228 | 2.8e-16 | ok |
| Mean of the random level (intercept + first difference): estimate | -0.965774 | -0.965774 | -0.965774 | 1.1e-15 | ok |
| Mean of the random level: standard error | 0.267244 | 0.267244 | 0.267244 | 1.7e-16 | ok |
| Mean of the random level: p value | 0.000301706 | 0.000301706 | 0.000301706 | 2.6e-18 | ok |

### All pairwise differences

`pairmat(res0, btt = 1:3)` returns a matrix with one row per pair of coefficients: a -1 and a +1 in the columns of the two levels being compared (three rows for three levels). Passing it to `anova(res0, X = ...)` tests every
pairwise difference in one call. The three differences are -0.4478, 0.0890 and 0.5369; none is significant, and the last one (systematic minus random) is a comparison that the model with an intercept does not report directly. The
estimates for the first two are the same as the coefficients of the model with an intercept, as they must be. These p values are not adjusted for the fact that three comparisons were made.

| All pairwise differences with pairmat() | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the elements of pairmat() | 0 | 0 | 0 | 0 | ok |
| Rows of pairmat() | 3 | 3 | 3 | 0 | ok |
| Columns of pairmat() | 3 | 3 | 3 | 0 | ok |
| random minus alternate: estimate | -0.447818 | -0.447818 | -0.447818 | 2.8e-16 | ok |
| random minus alternate: standard error | 0.515821 | 0.515821 | 0.515821 | 1.1e-16 | ok |
| random minus alternate: p value | 0.385304 | 0.385304 | 0.385304 | 2.8e-16 | ok |
| systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| systematic minus alternate: standard error | 0.560035 | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic minus alternate: p value | 0.873679 | 0.873679 | 0.873679 | 4.4e-16 | ok |
| systematic minus random: estimate | 0.536856 | 0.536856 | 0.536856 | 3.3e-16 | ok |
| systematic minus random: standard error | 0.436356 | 0.436356 | 0.436356 | 1.7e-16 | ok |
| systematic minus random: p value | 0.218578 | 0.218578 | 0.218578 | 2.5e-16 | ok |

### Predicted level means

The prediction for each level is a linear combination of the coefficients, so `predict()` with a `newmods` matrix of dummy codes reproduces the three level means. The 95 percent confidence interval is for the mean; the prediction interval adds tau^2 and describes
where a new trial's true effect would fall.

| Predicted mean for each allocation method | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| alternate: predicted mean | -0.517956 | -0.517956 | -0.517956 | 2.7e-15 | ok |
| alternate: standard error | 0.441194 | 0.441194 | 0.441194 | 3.9e-16 | ok |
| alternate: confidence interval, lower | -1.38268 | -1.38268 | -1.38268 | 6.7e-16 | ok |
| alternate: confidence interval, upper | 0.346769 | 0.346769 | 0.346769 | 4.7e-15 | ok |
| alternate: prediction interval, lower | -1.97961 | -1.97961 | -1.97961 | 3.6e-15 | ok |
| alternate: prediction interval, upper | 0.943703 | 0.943703 | 0.943703 | 6.8e-15 | ok |
| random: predicted mean | -0.965774 | -0.965774 | -0.965774 | 1.1e-15 | ok |
| random: standard error | 0.267244 | 0.267244 | 0.267244 | 1.7e-16 | ok |
| random: confidence interval, lower | -1.48956 | -1.48956 | -1.48956 | 4.4e-15 | ok |
| random: confidence interval, upper | -0.441986 | -0.441986 | -0.441986 | 2.3e-15 | ok |
| random: prediction interval, lower | -2.25537 | -2.25537 | -2.25537 | 2.7e-15 | ok |
| random: prediction interval, upper | 0.32382 | 0.32382 | 0.32382 | 4.8e-15 | ok |
| systematic: predicted mean | -0.428918 | -0.428918 | -0.428918 | 3.3e-16 | ok |
| systematic: standard error | 0.344945 | 0.344945 | 0.344945 | 3.3e-16 | ok |
| systematic: confidence interval, lower | -1.105 | -1.105 | -1.105 | 6.2e-15 | ok |
| systematic: confidence interval, upper | 0.247162 | 0.247162 | 0.247162 | 2.1e-15 | ok |
| systematic: prediction interval, lower | -1.78751 | -1.78751 | -1.78751 | 4.2e-15 | ok |
| systematic: prediction interval, upper | 0.929678 | 0.929678 | 0.929678 | 4.3e-15 | ok |

### Knapp and Hartung adjustment

With `test = "knha"` the tests use t and F distributions with 10 degrees of freedom (k - p) and a rescaled variance of the estimates, so standard errors and p values change but the point estimates do not. The omnibus test of the three means being equal to zero (in the no-intercept model, `btt = 1:3`) becomes an F test.

| Knapp and Hartung adjustment (no-intercept model) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| alternate: mean | -0.517956 | -0.517956 | -0.517956 | 1.1e-16 | ok |
| alternate: standard error | 0.421947 | 0.421947 | 0.421947 | 4.4e-16 | ok |
| random: mean | -0.965774 | -0.965774 | -0.965774 | 1.1e-16 | ok |
| random: standard error | 0.255585 | 0.255585 | 0.255585 | 1.1e-16 | ok |
| systematic: mean | -0.428918 | -0.428918 | -0.428918 | 2.2e-16 | ok |
| systematic: standard error | 0.329897 | 0.329897 | 0.329897 | 3.9e-16 | ok |
| Omnibus test of all three means: F value | 5.82521 | 5.82521 | 5.82521 | 0 | ok |
| Omnibus test: p value | 0.014421 | 0.014421 | 0.014421 | 1.4e-17 | ok |
| Omnibus test: numerator df | 3 | 3 | 3 | 0 | ok |
| Omnibus test: denominator df | 10 | 10 | 10 | 0 | ok |
| random minus alternate: difference | -0.447818 | -0.447818 | -0.447818 | 2.8e-16 | ok |
| random minus alternate: standard error | 0.493319 | 0.493319 | 0.493319 | 2.2e-16 | ok |
| random minus alternate: p value | 0.385355 | 0.385355 | 0.385355 | 2.8e-16 | ok |
| systematic minus alternate: difference | 0.0890381 | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| systematic minus alternate: standard error | 0.535604 | 0.535604 | 0.535604 | 1.1e-16 | ok |
| systematic minus alternate: p value | 0.871282 | 0.871282 | 0.871282 | 6.7e-16 | ok |
| systematic minus random: difference | 0.536856 | 0.536856 | 0.536856 | 3.3e-16 | ok |
| systematic minus random: standard error | 0.41732 | 0.41732 | 0.41732 | 5.6e-16 | ok |
| systematic minus random: p value | 0.227274 | 0.227274 | 0.227274 | 8.6e-16 | ok |
| Degrees of freedom of each contrast test | 10 | 10 | 10 | 0 | ok |

### Permutation test

With 13 trials and the allocation counts, there are 25740 distinct rearrangements of the labels, so the permutation test can be enumerated exactly (`exact = TRUE`) rather than approximated by random draws. The exact p value of the omnibus test is
0.461186 in R, 0.461150 in Python and 0.461186 in Julia, compared with the model-based p value of 0.4132.

| Exact permutation test of the omnibus test (25740 rearrangements) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| QM | 1.76751 | 1.76751 | 1.76751 | 4.7e-15 | ok |
| Permutation p value of the omnibus test | 0.461186 | 0.46115 | 0.461186 | 3.6e-05 | DIFFERENCE over 1e-6 |
| Intercept: permutation p value | 0.658792 | 0.658741 | 0.658792 | 5.1e-05 | DIFFERENCE over 1e-6 |
| random minus alternate: permutation p value | 0.422566 | 0.422533 | 0.422566 | 3.3e-05 | DIFFERENCE over 1e-6 |
| systematic minus alternate: permutation p value | 0.869609 | 0.869542 | 0.869609 | 6.8e-05 | DIFFERENCE over 1e-6 |

A random version of the test (1000 draws) gives p values of 0.467 in R, 0.488 in Python and 0.488 in Julia for the omnibus test. These are Monte Carlo estimates of the exact value above and are not expected to coincide across languages:
the Python and Julia copies use their own random number generators and do not reproduce the stream of R's `set.seed()`. For a comparison across languages use `exact = TRUE`.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 71 quantities. The largest absolute difference from R in any of them is 6.8e-05; 4 quantities differ by more than 1e-6, all in the exact permutation test: the Python value of the omnibus p value differs from R by 3.6e-05 and the Julia value by 1.1e-16. The gap is 0.92 of one rearrangement out of 25740, so one rearrangement is counted differently in Python (probably a tie at the observed statistic decided differently by floating-point rounding; this reading is an inference, not verified). Everything above the permutation section agrees to machine precision.
The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder. The random permutation p values differ between languages by 0.021 at most, as expected for different random streams (not part of the table).

## How to read it

- **btt and X.** `btt` picks coefficients to be tested jointly (a chi-square test with as many degrees of freedom as coefficients); `X` takes a matrix whose rows are linear combinations tested one by one (each with its own z or t test) and, when the rows are independent, also jointly.
  With three rows that are linearly dependent (the pairwise differences of three levels have rank 2), the joint test is not defined and is reported as missing.
- **One model, many questions.** Do not refit to get another comparison. The same fitted object answers the omnibus question, any contrast between levels, and the level means; only the contrast matrix changes.
- **Multiplicity.** Pairwise tests from `pairmat()` are unadjusted. If all pairs are of interest, adjust the p values (for example with a Holm or Bonferroni correction applied to the vector of p values), or report the omnibus test first and the pairs as follow-up.
- **Choice of reference level.** The intercept form tests differences against the first level; changing the reference changes the coefficients but not the omnibus test or the fitted level means.
- **Knapp and Hartung and permutation.** With 13 trials and one factor, the model-based z tests rely on large-sample theory; the adjusted and permutation tests are more conservative or exact alternatives and lead to the same conclusion here.

## Not yet available

Nothing needed for this page is missing from the Python or Julia copies, with one qualification: the random-draw version of `permutest()` cannot reproduce R's random number stream, so its p values agree with R only up to Monte Carlo error. Use the exact version where it is feasible.

## Credit

Inspired by the "Testing Factors and Linear Combinations of Coefficients" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:testing_factors_lincoms; see the original for the R version. The text, code and examples on this page were written for this project.
