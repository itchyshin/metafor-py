# Meta-regression models with or without an intercept

## Description

A meta-regression can be written with an intercept or without one, and the two forms answer different questions even when they describe the same fitted values.
With a categorical moderator the intercept form reports one level as a reference and then differences from it; the no-intercept form reports the mean of every level
directly. With a continuous moderator, dropping the intercept forces the line through the origin, which is rarely sensible. This page works through both cases on the BCG vaccine
trials (13 trials, log risk ratio of tuberculosis in the vaccinated against the unvaccinated group, from the companion data packages) in R metafor 5.3-4, metafor for Python and metafor for Julia. It also
shows why the omnibus test of moderators changes meaning between the two forms, and how to recover pairwise differences between levels from the no-intercept form.

The data come from `dat.bcg` (Python: `metadat.load("dat.bcg")`; Julia: `Metadat.dat_bcg()`); the page uses the columns for the two-by-two counts, the allocation method (`alloc`, three levels)
and the absolute latitude (`ablat`). Log risk ratios and their sampling variances are computed with `escalc`.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute log risk ratios with `escalc`.
2. Fit the allocation factor with an intercept (`~ alloc`) and without one (`~ alloc - 1`), both by REML.
3. Compare what each omnibus test asks, and obtain all three pairwise differences from the no-intercept fit with a contrast matrix.
4. Fit absolute latitude with an intercept, without one, and centred at its mean; predict at three latitudes.
5. Draw the fitted line for the model with an intercept.
6. Compare the numbers across languages.

### R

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

### Python

```python
# Meta-regression with and without an intercept: the BCG vaccine trials
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.bcg", as_frame=True)
dat["ablatc"] = dat["ablat"] - dat["ablat"].mean()   # centred latitude (used in part 2)
dat = mf.escalc(measure="RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)

# Part 1: a three-level factor (allocation method), with and without an intercept
res_int   = mf.rma(dat["yi"], dat["vi"], mods="~ alloc", data=dat, method="REML")       # intercept = reference level
res_noint = mf.rma(dat["yi"], dat["vi"], mods="~ alloc - 1", data=dat, method="REML")   # one coefficient per level
print(res_int)
print(res_noint)

# Omnibus tests: the two models ask different questions
a_int   = mf.anova(res_int, btt=[2, 3])       # do the levels differ from each other?
a_noint = mf.anova(res_noint, btt=[1, 2, 3])  # are all three level means zero?

# Pairwise differences between levels from the no-intercept model
pairs = mf.anova(res_noint, X=np.array([[-1, 1, 0], [-1, 0, 1], [0, -1, 1]]))

# Part 2: a continuous moderator (absolute latitude), with and without an intercept
res_lat  = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="REML")
res_lat0 = mf.rma(dat["yi"], dat["vi"], mods="~ ablat - 1", data=dat, method="REML")   # line forced through the origin
res_latc = mf.rma(dat["yi"], dat["vi"], mods="~ ablatc", data=dat, method="REML")      # centred moderator
print(res_lat); print(res_lat0)
print(res_latc.beta)
pred = mf.predict(res_lat, newmods=np.array([10.0, 30.0, 50.0]))

# Figure: the fitted line with the intercept
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.regplot(res_lat, mod="ablat", xlab="Absolute latitude", ylab="Log risk ratio", refline=0, draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("fig-regplot-Python.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# Meta-regression with and without an intercept: the BCG vaccine trials
using Metafor, Metadat

bcg = Metadat.dat_bcg()
bcg = merge(bcg, (ablatc = bcg.ablat .- sum(bcg.ablat) / length(bcg.ablat),))   # centred latitude (used in part 2)
dat = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, data = bcg)

# Part 1: a three-level factor (allocation method), with and without an intercept
res_int   = rma(dat.yi, dat.vi; mods = "~ alloc", data = dat, method = "REML")       # intercept = reference level
res_noint = rma(dat.yi, dat.vi; mods = "~ alloc - 1", data = dat, method = "REML")   # one coefficient per level
println(res_int)
println(res_noint)

# Omnibus tests: the two models ask different questions
a_int   = anova(res_int; btt = [2, 3])        # do the levels differ from each other?
a_noint = anova(res_noint; btt = [1, 2, 3])   # are all three level means zero?

# Pairwise differences between levels from the no-intercept model
pairs = anova(res_noint; X = [-1 1 0; -1 0 1; 0 -1 1])

# Part 2: a continuous moderator (absolute latitude), with and without an intercept
res_lat  = rma(dat.yi, dat.vi; mods = "~ ablat", data = dat, method = "REML")
res_lat0 = rma(dat.yi, dat.vi; mods = "~ ablat - 1", data = dat, method = "REML")    # line forced through the origin
res_latc = rma(dat.yi, dat.vi; mods = "~ ablatc", data = dat, method = "REML")       # centred moderator
println(res_lat); println(res_lat0)
println(res_latc.beta)
pred = predict(res_lat; newmods = [10.0, 30.0, 50.0])

# Figure: the fitted line with the intercept
using CairoMakie
using Metafor: render_trace
r = regplot(res_lat; mod = "ablat", xlab = "Absolute latitude", ylab = "Log risk ratio", refline = 0, draw = false)
render_trace(hasproperty(r, :trace) ? r.trace : r.calls; file = "fig-regplot-Julia.png", size = (700, 550))
```

These snippets run on their own once the package and the data package are installed. The scripts that produced the saved results (`intercept.R`, `intercept.py`, `intercept.jl`)
run these snippets and additionally write the numbers to a results file. In the Python snippet the centred latitude is computed before `escalc` on purpose; see the note at the end of the page.

## Results

### Allocation method as a factor

With the intercept, the reference level is `alternate` (the first level alphabetically, as in R). The intercept is the estimated mean log risk ratio for alternate allocation (-0.5180),
and the two other coefficients are differences from it (-0.4478 for random and 0.0890 for systematic allocation). Without the intercept the same three fitted values appear as
three means (-0.5180, -0.9658, -0.4289). The residual tau^2 (0.3615) is identical in the two fits because the models span the same column space.

| Factor with an intercept (reference level = alternate) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (mean of the reference level): estimate | -0.517956 | -0.517956 | -0.517956 | 2.7e-15 | ok |
| Intercept (mean of the reference level): standard error | 0.441194 | 0.441194 | 0.441194 | 3.9e-16 | ok |
| Intercept (mean of the reference level): p value | 0.2404 | 0.2404 | 0.2404 | 2.9e-15 | ok |
| Difference, random minus alternate: estimate | -0.447818 | -0.447818 | -0.447818 | 2.5e-15 | ok |
| Difference, random minus alternate: standard error | 0.515821 | 0.515821 | 0.515821 | 2.2e-16 | ok |
| Difference, random minus alternate: p value | 0.385304 | 0.385304 | 0.385304 | 2.6e-15 | ok |
| Difference, systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 0.0890381 | 2.9e-15 | ok |
| Difference, systematic minus alternate: standard error | 0.560035 | 0.560035 | 0.560035 | 3.3e-16 | ok |
| Difference, systematic minus alternate: p value | 0.873679 | 0.873679 | 0.873679 | 4.0e-15 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 132.368 | 4.0e-13 | ok |
| QM, test of the two differences | 1.76751 | 1.76751 | 1.76751 | 4.7e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 0.413228 | 2.8e-16 | ok |
| R^2 | 0 | 0 | 0 | 0 | ok |

| Factor without an intercept (one mean per level) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean, alternate: estimate | -0.517956 | -0.517956 | -0.517956 | 1.1e-16 | ok |
| Mean, alternate: standard error | 0.441194 | 0.441194 | 0.441194 | 4.4e-16 | ok |
| Mean, alternate: p value | 0.2404 | 0.2404 | 0.2404 | 4.4e-16 | ok |
| Mean, random: estimate | -0.965774 | -0.965774 | -0.965774 | 1.1e-16 | ok |
| Mean, random: standard error | 0.267244 | 0.267244 | 0.267244 | 1.1e-16 | ok |
| Mean, random: p value | 0.000301706 | 0.000301706 | 0.000301706 | 1.8e-18 | ok |
| Mean, systematic: estimate | -0.428918 | -0.428918 | -0.428918 | 2.2e-16 | ok |
| Mean, systematic: standard error | 0.344945 | 0.344945 | 0.344945 | 3.3e-16 | ok |
| Mean, systematic: p value | 0.213707 | 0.213707 | 0.213707 | 1.9e-16 | ok |
| Residual tau^2 | 0.361503 | 0.361503 | 0.361503 | 1.7e-16 | ok |
| QE (10 df) | 132.368 | 132.368 | 132.368 | 4.0e-13 | ok |
| QM, test that all three means are zero | 15.9842 | 15.9842 | 15.9842 | 2.7e-14 | ok |
| p value of QM | 0.0011425 | 0.0011425 | 0.0011425 | 4.3e-18 | ok |

### The omnibus test is not the same test

In the intercept model the test of moderators covers only the two difference coefficients, so it asks whether the allocation methods differ: QM = 1.7675, p = 0.4132.
In the no-intercept model the test covers all three means, so it asks whether all of them are zero: QM = 15.9842, p = 0.0011. A small p value in the second form says nothing about
differences between methods. To test equality of the three means from the no-intercept fit, restrict the test to differences with a contrast matrix, as in the last rows below; the contrast rows are the three pairwise differences, and the
first two reproduce the intercept-model coefficients exactly.

| Omnibus tests and pairwise differences | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| anova(btt = 2:3) on the intercept model: QM | 1.76751 | 1.76751 | 1.76751 | 4.7e-15 | ok |
| anova(btt = 2:3) on the intercept model: p value | 0.413228 | 0.413228 | 0.413228 | 2.8e-16 | ok |
| anova(btt = 1:3) on the no-intercept model: QM | 15.9842 | 15.9842 | 15.9842 | 2.7e-14 | ok |
| anova(btt = 1:3) on the no-intercept model: p value | 0.0011425 | 0.0011425 | 0.0011425 | 4.3e-18 | ok |
| Contrast random minus alternate: estimate | -0.447818 | -0.447818 | -0.447818 | 2.8e-16 | ok |
| Contrast random minus alternate: standard error | 0.515821 | 0.515821 | 0.515821 | 1.1e-16 | ok |
| Contrast random minus alternate: p value | 0.385304 | 0.385304 | 0.385304 | 2.8e-16 | ok |
| Contrast systematic minus alternate: estimate | 0.0890381 | 0.0890381 | 0.0890381 | 3.1e-16 | ok |
| Contrast systematic minus alternate: standard error | 0.560035 | 0.560035 | 0.560035 | 3.3e-16 | ok |
| Contrast systematic minus alternate: p value | 0.873679 | 0.873679 | 0.873679 | 4.4e-16 | ok |
| Contrast systematic minus random: estimate | 0.536856 | 0.536856 | 0.536856 | 3.3e-16 | ok |
| Contrast systematic minus random: standard error | 0.436356 | 0.436356 | 0.436356 | 1.7e-16 | ok |
| Contrast systematic minus random: p value | 0.218578 | 0.218578 | 0.218578 | 2.5e-16 | ok |

### Absolute latitude with and without an intercept

With an intercept, each additional degree of latitude changes the log risk ratio by -0.0291, and the intercept (0.2515) is the fitted value at latitude zero, which is outside the range of the data.
Centring the moderator at its mean leaves the slope unchanged and turns the intercept into the fitted value at the average latitude (-0.7223), which is why it is usually the more useful form. Forcing the line through
the origin changes the slope to -0.0230 and raises the residual tau^2 from 0.0764 to 0.2986: the data do not support a log risk ratio of zero at latitude zero, and the model compensates through the slope. The `R^2` is not reported for
the model without an intercept because there is no intercept-only reference to compare it with.

| Continuous moderator (absolute latitude) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| With intercept: intercept | 0.251464 | 0.251464 | 0.251464 | 3.2e-15 | ok |
| With intercept: slope | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| With intercept: slope standard error | 0.00719555 | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| With intercept: residual tau^2 | 0.0763547 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| With intercept: QM | 16.3571 | 16.3571 | 16.3571 | 5.3e-14 | ok |
| With intercept: R^2 | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Without intercept: slope | -0.0229953 | -0.0229953 | -0.0229953 | 1.0e-17 | ok |
| Without intercept: slope standard error | 0.00497794 | 0.00497794 | 0.00497794 | 1.7e-18 | ok |
| Without intercept: residual tau^2 | 0.298635 | 0.298635 | 0.298635 | 2.2e-16 | ok |
| Without intercept: QE (12 df) | 209.686 | 209.686 | 209.686 | 1.1e-13 | ok |
| Without intercept: QM | 21.3392 | 21.3392 | 21.3392 | 3.2e-14 | ok |
| Centred moderator: intercept | -0.722322 | -0.722322 | -0.722322 | 4.4e-16 | ok |
| Centred moderator: slope | -0.0291017 | -0.0291017 | -0.0291017 | 4.2e-17 | ok |
| Centred moderator: intercept standard error | 0.107656 | 0.107656 | 0.107656 | 2.6e-16 | ok |
| Predicted log risk ratio at 10 degrees | -0.0395523 | -0.0395523 | -0.0395523 | 2.1e-15 | ok |
| Predicted log risk ratio at 30 degrees | -0.621586 | -0.621586 | -0.621586 | 1.2e-15 | ok |
| Predicted log risk ratio at 50 degrees | -1.20362 | -1.20362 | -1.20362 | 3.8e-15 | ok |
| 95% interval lower bound at 50 degrees | -1.54004 | -1.54004 | -1.54004 | 5.6e-15 | ok |
| 95% prediction interval upper bound at 50 degrees | -0.566049 | -0.566049 | -0.566049 | 6.7e-16 | ok |

### Fitted line

Each figure is drawn by the regression plot function of its own language, for the model with an intercept.

| R | Python | Julia |
|---|---|---|
| ![Meta-regression on latitude, R](fig-regplot-R.png) | ![Meta-regression on latitude, Python](fig-regplot-Python.png) | ![Meta-regression on latitude, Julia](fig-regplot-Julia.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 59 quantities. The largest absolute difference from R in any of them is 4.0e-13; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Same fit, different questions.** For a factor the two forms give identical fitted values, residual tau^2 and QE. Only the parametrisation changes, and so do the individual tests and the omnibus test of moderators.
- **Read the omnibus test for what it covers.** With an intercept, QM tests the non-intercept coefficients. Without one, it tests every coefficient against zero. Use the intercept form (or a contrast matrix) to test differences between levels.
- **Pairwise differences.** `anova(fit, X = ...)` takes one row per contrast. The helper `pairmat` builds such a matrix for a set of coefficients; the page on models with several factors uses it.
- **Continuous moderators.** Keep the intercept unless there is a strong substantive reason for a zero at zero. Centre the moderator to give the intercept a useful meaning.
- **Small sample.** There are only 13 trials, and two alternate-allocation trials fix the reference level, so the standard errors of the differences are wide. The example illustrates the mechanics, not a finding about allocation.
- **A note on the Python data frame.** After `escalc`, assigning a derived column into the returned object stored whole-number values for a new column in the version tested here, so the centred latitude was computed on the plain data frame before `escalc`. Adding the column before `escalc` works in all three languages.

Inspired by the page "Meta-Regression Models With or Without an Intercept" on the metafor project website (https://www.metafor-project.org/doku.php/tips:models_with_or_without_intercept); see the original for the R version. The text, code and figures here were written for this project.
