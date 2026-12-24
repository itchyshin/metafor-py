# Numbers checked against R: Testing factors and linear combinations of coefficients

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Testing factors and linear combinations of coefficients</p>
```

This page is for readers who want to see how closely the numbers of [Testing factors and linear combinations of coefficients](../../notes/testing-factors-lincoms.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Testing factors and linear combinations of coefficients](../../notes/testing-factors-lincoms.md)

```{raw} html
<p class="count-line" data-n="71" data-big="6.8e-05" data-bad="4"><strong>Values listed on this page: 71</strong> (Python beside R, in the tables below). Largest difference 6.8e-05; 4 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### The factor as a whole

| Model with an intercept (reference level alternate) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate (intercept): estimate | -0.517956 | -0.517956 | 1.1e-16 | ok |
| alternate (intercept): standard error | 0.441194 | 0.441194 | 3.9e-16 | ok |
| alternate (intercept): p value | 0.2404 | 0.2404 | 7.8e-16 | ok |
| random minus alternate: estimate | -0.447818 | -0.447818 | 5.6e-16 | ok |
| random minus alternate: standard error | 0.515821 | 0.515821 | 1.1e-16 | ok |
| random minus alternate: p value | 0.385304 | 0.385304 | 6.7e-16 | ok |
| systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 6.0e-16 | ok |
| systematic minus alternate: standard error | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic minus alternate: p value | 0.873679 | 0.873679 | 7.8e-16 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 4.0e-13 | ok |

| Omnibus test and one linear combination | Python | R | Python minus R | Check |
|---|---|---|---|---|
| anova(btt = 2:3): QM | 1.76751 | 1.76751 | 2.9e-15 | ok |
| anova(btt = 2:3): p value | 0.413228 | 0.413228 | 2.8e-16 | ok |
| Mean of the random level (intercept + first difference): estimate | -0.965774 | -0.965774 | 4.4e-16 | ok |
| Mean of the random level: standard error | 0.267244 | 0.267244 | 1.7e-16 | ok |
| Mean of the random level: p value | 0.000301706 | 0.000301706 | 5.4e-19 | ok |

### All pairwise differences

| All pairwise differences with pairmat() | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the elements of pairmat() | 0 | 0 | 0 | ok |
| Rows of pairmat() | 3 | 3 | 0 | ok |
| Columns of pairmat() | 3 | 3 | 0 | ok |
| random minus alternate: estimate | -0.447818 | -0.447818 | 1.7e-16 | ok |
| random minus alternate: standard error | 0.515821 | 0.515821 | 1.1e-16 | ok |
| random minus alternate: p value | 0.385304 | 0.385304 | 1.1e-16 | ok |
| systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| systematic minus alternate: standard error | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic minus alternate: p value | 0.873679 | 0.873679 | 4.4e-16 | ok |
| systematic minus random: estimate | 0.536856 | 0.536856 | 3.3e-16 | ok |
| systematic minus random: standard error | 0.436356 | 0.436356 | 1.7e-16 | ok |
| systematic minus random: p value | 0.218578 | 0.218578 | 1.9e-16 | ok |

### Predicted level means

| Predicted mean for each allocation method | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate: predicted mean | -0.517956 | -0.517956 | 1.1e-16 | ok |
| alternate: standard error | 0.441194 | 0.441194 | 3.9e-16 | ok |
| alternate: confidence interval, lower | -1.38268 | -1.38268 | 2.2e-16 | ok |
| alternate: confidence interval, upper | 0.346769 | 0.346769 | 3.9e-16 | ok |
| alternate: prediction interval, lower | -1.97961 | -1.97961 | 3.6e-15 | ok |
| alternate: prediction interval, upper | 0.943703 | 0.943703 | 6.7e-16 | ok |
| random: predicted mean | -0.965774 | -0.965774 | 4.4e-16 | ok |
| random: standard error | 0.267244 | 0.267244 | 1.7e-16 | ok |
| random: confidence interval, lower | -1.48956 | -1.48956 | 4.4e-15 | ok |
| random: confidence interval, upper | -0.441986 | -0.441986 | 5.0e-16 | ok |
| random: prediction interval, lower | -2.25537 | -2.25537 | 0 | ok |
| random: prediction interval, upper | 0.32382 | 0.32382 | 1.0e-15 | ok |
| systematic: predicted mean | -0.428918 | -0.428918 | 3.3e-16 | ok |
| systematic: standard error | 0.344945 | 0.344945 | 2.2e-16 | ok |
| systematic: confidence interval, lower | -1.105 | -1.105 | 4.7e-15 | ok |
| systematic: confidence interval, upper | 0.247162 | 0.247162 | 2.8e-17 | ok |
| systematic: prediction interval, lower | -1.78751 | -1.78751 | 1.1e-15 | ok |
| systematic: prediction interval, upper | 0.929678 | 0.929678 | 4.4e-16 | ok |

### Knapp and Hartung adjustment

| Knapp and Hartung adjustment (no-intercept model) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate: mean | -0.517956 | -0.517956 | 0 | ok |
| alternate: standard error | 0.421947 | 0.421947 | 4.4e-16 | ok |
| random: mean | -0.965774 | -0.965774 | 1.1e-16 | ok |
| random: standard error | 0.255585 | 0.255585 | 1.1e-16 | ok |
| systematic: mean | -0.428918 | -0.428918 | 2.2e-16 | ok |
| systematic: standard error | 0.329897 | 0.329897 | 3.9e-16 | ok |
| Omnibus test of all three means: F value | 5.82521 | 5.82521 | 0 | ok |
| Omnibus test: p value | 0.014421 | 0.014421 | 1.4e-17 | ok |
| Omnibus test: numerator df | 3 | 3 | 0 | ok |
| Omnibus test: denominator df | 10 | 10 | 0 | ok |
| random minus alternate: difference | -0.447818 | -0.447818 | 1.7e-16 | ok |
| random minus alternate: standard error | 0.493319 | 0.493319 | 1.7e-16 | ok |
| random minus alternate: p value | 0.385355 | 0.385355 | 1.7e-16 | ok |
| systematic minus alternate: difference | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| systematic minus alternate: standard error | 0.535604 | 0.535604 | 1.1e-16 | ok |
| systematic minus alternate: p value | 0.871282 | 0.871282 | 6.7e-16 | ok |
| systematic minus random: difference | 0.536856 | 0.536856 | 3.3e-16 | ok |
| systematic minus random: standard error | 0.41732 | 0.41732 | 5.0e-16 | ok |
| systematic minus random: p value | 0.227274 | 0.227274 | 8.6e-16 | ok |
| Degrees of freedom of each contrast test | 10 | 10 | 0 | ok |

### Permutation test

| Exact permutation test of the omnibus test (25740 rearrangements) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| QM | 1.76751 | 1.76751 | 2.9e-15 | ok |
| Permutation p value of the omnibus test | 0.46115 | 0.461186 | 3.6e-05 | DIFFERENCE over 1e-6 |
| Intercept: permutation p value | 0.658741 | 0.658792 | 5.1e-05 | DIFFERENCE over 1e-6 |
| random minus alternate: permutation p value | 0.422533 | 0.422566 | 3.3e-05 | DIFFERENCE over 1e-6 |
| systematic minus alternate: permutation p value | 0.869542 | 0.869609 | 6.8e-05 | DIFFERENCE over 1e-6 |

## Summary of the check

*About the counts.* The tables on this page list 71 values. The text below may count saved quantities that are not all listed in a table (it names 4, 71), so its numbers can differ from the 71 listed here.

The tables above set the R 5.3-4 value beside the Python value for 71 quantities. The largest absolute difference from R in any of them is 6.8e-05; 4 quantities differ by more than 1e-6, all in the exact permutation test: the Python value of the omnibus p value differs from R by 3.6e-05. The gap is 0.92 of one rearrangement out of 25740, so one rearrangement is counted differently in Python (probably a tie at the observed statistic decided differently by floating-point rounding; this reading is an inference, not verified). Everything above the permutation section agrees to machine precision.
The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder. The random permutation p values differ between R and Python by 0.021 at most, as expected for different random streams (not part of the table).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
