# Numbers checked against R: Meta-regression models with or without an intercept

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Meta-regression models with or without an intercept</p>
```

This page is for readers who want to see how closely the numbers of [Meta-regression models with or without an intercept](../../notes/models-with-or-without-intercept.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Meta-regression models with or without an intercept](../../notes/models-with-or-without-intercept.md)

```{raw} html
<p class="count-line" data-n="59" data-big="4.0e-13" data-bad="0"><strong>Values listed on this page: 59</strong> (Python beside R, in the tables below). Largest difference 4.0e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Meta-regression with and without an intercept: the BCG vaccine trials
library(metafor)
dat <- dat.bcg
dat$ablatc <- dat$ablat - mean(dat$ablat)   # centred latitude (used in part 2)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)

# Part 1: a three-level factor (allocation method), with and without an intercept
res_int   <- rma(yi, vi, mods = ~ alloc, data = dat, method = "REML")       # intercept = reference level
res_noint <- rma(yi, vi, mods = ~ alloc - 1, data = dat, method = "REML")   # one coefficient per level
res_int
res_noint

# Omnibus tests: the two models ask different questions
anova(res_int, btt = 2:3)     # do the levels differ from each other?
anova(res_noint, btt = 1:3)   # are all three level means zero?

# Pairwise differences between levels from the no-intercept model
anova(res_noint, X = rbind(c(-1, 1, 0), c(-1, 0, 1), c(0, -1, 1)))

# Part 2: a continuous moderator (absolute latitude), with and without an intercept
res_lat   <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
res_lat0  <- rma(yi, vi, mods = ~ ablat - 1, data = dat, method = "REML")   # line forced through the origin
res_latc  <- rma(yi, vi, mods = ~ ablatc, data = dat, method = "REML")      # centred moderator
res_lat; res_lat0
coef(res_latc)
predict(res_lat, newmods = c(10, 30, 50))

# Figure: the fitted line for the model with an intercept
regplot(res_lat, mod = "ablat", xlab = "Absolute latitude", ylab = "Log risk ratio", refline = 0)
```

## Python beside R

### Allocation method as a factor

| Factor with an intercept (reference level = alternate) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (mean of the reference level): estimate | -0.517956 | -0.517956 | 1.1e-16 | ok |
| Intercept (mean of the reference level): standard error | 0.441194 | 0.441194 | 3.9e-16 | ok |
| Intercept (mean of the reference level): p value | 0.2404 | 0.2404 | 7.8e-16 | ok |
| Difference, random minus alternate: estimate | -0.447818 | -0.447818 | 5.6e-16 | ok |
| Difference, random minus alternate: standard error | 0.515821 | 0.515821 | 1.1e-16 | ok |
| Difference, random minus alternate: p value | 0.385304 | 0.385304 | 6.7e-16 | ok |
| Difference, systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 6.0e-16 | ok |
| Difference, systematic minus alternate: standard error | 0.560035 | 0.560035 | 3.3e-16 | ok |
| Difference, systematic minus alternate: p value | 0.873679 | 0.873679 | 7.8e-16 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 4.0e-13 | ok |
| QM, test of the two differences | 1.76751 | 1.76751 | 2.9e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 2.8e-16 | ok |
| R^2 | 0 | 0 | 0 | ok |

| Factor without an intercept (one mean per level) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean, alternate: estimate | -0.517956 | -0.517956 | 0 | ok |
| Mean, alternate: standard error | 0.441194 | 0.441194 | 3.9e-16 | ok |
| Mean, alternate: p value | 0.2404 | 0.2404 | 4.4e-16 | ok |
| Mean, random: estimate | -0.965774 | -0.965774 | 1.1e-16 | ok |
| Mean, random: standard error | 0.267244 | 0.267244 | 1.1e-16 | ok |
| Mean, random: p value | 0.000301706 | 0.000301706 | 1.8e-18 | ok |
| Mean, systematic: estimate | -0.428918 | -0.428918 | 2.2e-16 | ok |
| Mean, systematic: standard error | 0.344945 | 0.344945 | 3.3e-16 | ok |
| Mean, systematic: p value | 0.213707 | 0.213707 | 1.1e-16 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 1.7e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 4.0e-13 | ok |
| QM, test that all three means are zero | 15.9842 | 15.9842 | 2.7e-14 | ok |
| p value of QM | 0.0011425 | 0.0011425 | 3.7e-18 | ok |

### The omnibus test is not the same test

| Omnibus tests and pairwise differences | Python | R | Python minus R | Check |
|---|---|---|---|---|
| anova(btt = 2:3) on the intercept model: QM | 1.76751 | 1.76751 | 2.9e-15 | ok |
| anova(btt = 2:3) on the intercept model: p value | 0.413228 | 0.413228 | 2.8e-16 | ok |
| anova(btt = 1:3) on the no-intercept model: QM | 15.9842 | 15.9842 | 2.7e-14 | ok |
| anova(btt = 1:3) on the no-intercept model: p value | 0.0011425 | 0.0011425 | 3.7e-18 | ok |
| Contrast random minus alternate: estimate | -0.447818 | -0.447818 | 1.7e-16 | ok |
| Contrast random minus alternate: standard error | 0.515821 | 0.515821 | 1.1e-16 | ok |
| Contrast random minus alternate: p value | 0.385304 | 0.385304 | 1.1e-16 | ok |
| Contrast systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| Contrast systematic minus alternate: standard error | 0.560035 | 0.560035 | 3.3e-16 | ok |
| Contrast systematic minus alternate: p value | 0.873679 | 0.873679 | 4.4e-16 | ok |
| Contrast systematic minus random: estimate | 0.536856 | 0.536856 | 3.3e-16 | ok |
| Contrast systematic minus random: standard error | 0.436356 | 0.436356 | 1.7e-16 | ok |
| Contrast systematic minus random: p value | 0.218578 | 0.218578 | 1.9e-16 | ok |

### Absolute latitude with and without an intercept

| Continuous moderator (absolute latitude) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| With intercept: intercept | 0.251464 | 0.251464 | 1.2e-15 | ok |
| With intercept: slope | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| With intercept: slope standard error | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| With intercept: residual tau^2 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| With intercept: QM | 16.3571 | 16.3571 | 3.2e-14 | ok |
| With intercept: R^2 | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Without intercept: slope | -0.0229953 | -0.0229953 | 1.0e-17 | ok |
| Without intercept: slope standard error | 0.00497794 | 0.00497794 | 1.7e-18 | ok |
| Without intercept: residual tau^2 | 0.298635 | 0.298635 | 1.1e-16 | ok |
| Without intercept: QE (12 df) | 209.686 | 209.686 | 8.5e-14 | ok |
| Without intercept: QM | 21.3392 | 21.3392 | 3.2e-14 | ok |
| Centred moderator: intercept | -0.722322 | -0.722322 | 3.3e-16 | ok |
| Centred moderator: slope | -0.0291017 | -0.0291017 | 4.2e-17 | ok |
| Centred moderator: intercept standard error | 0.107656 | 0.107656 | 2.6e-16 | ok |
| Predicted log risk ratio at 10 degrees | -0.0395523 | -0.0395523 | 9.2e-16 | ok |
| Predicted log risk ratio at 30 degrees | -0.621586 | -0.621586 | 1.2e-15 | ok |
| Predicted log risk ratio at 50 degrees | -1.20362 | -1.20362 | 3.8e-15 | ok |
| 95% interval lower bound at 50 degrees | -1.54004 | -1.54004 | 5.6e-15 | ok |
| 95% prediction interval upper bound at 50 degrees | -0.566049 | -0.566049 | 6.7e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Meta-regression on latitude, R](../../notes/models-with-or-without-intercept_files/fig-regplot-R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 59 quantities. The largest absolute difference from R in any of them is 4.0e-13; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
