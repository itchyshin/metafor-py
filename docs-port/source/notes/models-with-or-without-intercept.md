# Meta-regression models with or without an intercept

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Meta-regression models with or without an intercept</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:models_with_or_without_intercept).

Checked against R <code>metafor</code> 5.3-4: 59 values, largest difference 4.0e-13. [Details](../r-check/notes/models-with-or-without-intercept.md)

## Description

A meta-regression can be written with an intercept or without one, and the two forms answer different questions even when they describe the same fitted values. With a categorical moderator the intercept form reports one level as a reference and then differences from it; the no-intercept form reports the mean of every level directly. With a continuous moderator, dropping the intercept forces the line through the origin, which is rarely sensible. It also shows why the omnibus test of moderators changes meaning between the two forms, and how to recover pairwise differences between levels from the no-intercept form.

The data come from `dat.bcg` (Python: `load_dataset("dat.bcg")`); the page uses the columns for the two-by-two counts, the allocation method (`alloc`, three levels)
and the absolute latitude (`ablat`). Log risk ratios and their sampling variances are computed with `escalc`.

## Code

1. Compute log risk ratios with `escalc`.
2. Fit the allocation factor with an intercept (`~ alloc`) and without one (`~ alloc - 1`), both by REML.
3. Compare what each omnibus test asks, and obtain all three pairwise differences from the no-intercept fit with a contrast matrix.
4. Fit absolute latitude with an intercept, without one, and centred at its mean; predict at three latitudes.
5. Draw the fitted line for the model with an intercept.

```python
# Meta-regression with and without an intercept: the BCG vaccine trials
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.bcg")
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

These snippets run on their own from a clone of the repository (see Getting started). In the Python snippet the centred latitude is computed before `escalc` on purpose; see the note at the end of the page.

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


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val < .0001

Test of Moderators (coefficients 1:3):
QM(df = 3) = 15.9842, p-val = 0.0011

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub      
allocalternate    -0.5180  0.4412  -1.1740  0.2404  -1.3827   0.3468      
allocrandom       -0.9658  0.2672  -3.6138  0.0003  -1.4896  -0.4420  *** 
allocsystematic   -0.4289  0.3449  -1.2434  0.2137  -1.1050   0.2472      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0764 (SE = 0.0591)
tau (square root of estimated tau^2 value):             0.2763
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 16.3571, p-val < .0001

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.2515  0.2491   1.0095  0.3127  -0.2368   0.7397      
ablat     -0.0291  0.0072  -4.0444  <.0001  -0.0432  -0.0150  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.2986 (SE = 0.1594)
tau (square root of estimated tau^2 value):             0.5465
I^2 (residual heterogeneity / unaccounted variability): 92.59%
H^2 (unaccounted variability / sampling variability):   13.50

Test for Residual Heterogeneity:
QE(df = 12) = 209.6856, p-val < .0001

Model Results:

       estimate      se     zval    pval    ci.lb    ci.ub      
ablat   -0.0230  0.0050  -4.6194  <.0001  -0.0328  -0.0132  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

[-0.72232205 -0.02910166]
```

## Results

### Allocation method as a factor

The intercept is the estimated mean log risk ratio for alternate allocation (-0.5180), and the two other coefficients are differences from it (-0.4478 for random and 0.0890 for systematic allocation). Without the intercept the same three fitted values appear as three means (-0.5180, -0.9658, -0.4289). The residual tau^2 (0.3615) is identical in the two fits because the models span the same column space.

### The omnibus test is not the same test

In the intercept model the test of moderators covers only the two difference coefficients, so it asks whether the allocation methods differ: QM = 1.7675, p = 0.4132.
In the no-intercept model the test covers all three means, so it asks whether all of them are zero: QM = 15.9842, p = 0.0011. A small p value in the second form says nothing about
differences between methods. To test equality of the three means from the no-intercept fit, restrict the test to differences with a contrast matrix, as in the last rows below; the contrast rows are the three pairwise differences, and the
first two reproduce the intercept-model coefficients exactly.

### Absolute latitude with and without an intercept

With an intercept, each additional degree of latitude changes the log risk ratio by -0.0291, and the intercept (0.2515) is the fitted value at latitude zero, which is outside the range of the data.
Centring the moderator at its mean leaves the slope unchanged and turns the intercept into the fitted value at the average latitude (-0.7223), which is why it is usually the more useful form. Forcing the line through
the origin changes the slope to -0.0230 and raises the residual tau^2 from 0.0764 to 0.2986: the data do not support a log risk ratio of zero at latitude zero, and the model compensates through the slope. The `R^2` is not reported for
the model without an intercept because there is no intercept-only reference to compare it with.

### Fitted line

The figure is drawn by the regression plot function, for the model with an intercept.

![Meta-regression on latitude, Python](models-with-or-without-intercept_files/fig-regplot-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:models_with_or_without_intercept).

## How to read this

The first two fits have the same tau squared (0.3615), the same QE (132.37) and the same fitted values. Only the meaning of the coefficients changes. With an intercept, the coefficients for random and systematic allocation (-0.4478 and 0.0890) are differences from alternate allocation (-0.5180), and QM = 1.7675 (p = 0.4132) tests whether the methods differ. Without an intercept the three coefficients are the three group means, and QM = 15.9842 (p = 0.0011) only says that the means are not all zero. Use the intercept form, or a contrast matrix, to compare levels.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
