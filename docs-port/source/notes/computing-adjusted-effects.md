# Computing adjusted effects from a meta-regression

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Computing adjusted effects from a meta-regression</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:computing_adjusted_effects).

Checked against R <code>metafor</code> 5.3-4: 46 values, largest difference 1.4e-13. [Details](../r-check/notes/computing-adjusted-effects.md)

## Description

A meta-regression gives coefficients, but what readers often want are effects: the expected effect for a type of study, with the other moderators held at a stated value. Such an adjusted effect is a linear combination of the coefficients, so it comes with a standard error and a confidence interval. This page computes adjusted effects in two ways. First, directly with `predict`, by building the rows of the design matrix for the cases of interest.

The example uses the BCG vaccine trials (`dat.bcg`, from the metadat collection). The effect size is the log risk ratio, and the model has the allocation method (alternate, random, systematic) and the absolute latitude as moderators. The adjusted effect of each allocation method is the model prediction at the mean latitude of the 13 trials (33.46 degrees).

## Code

1. Compute the log risk ratios with `escalc`.
2. Fit the meta-regression `~ alloc + ablat` by REML.
3. Build one row of moderator values per allocation method, with latitude set to its mean, and call `predict(res, newmods = ...)`.
5. Average the three adjusted effects with equal weights.
6. Show the observed trial effects with the adjusted effects added as polygons.

```python
# Adjusted effects from a meta-regression: BCG vaccine trials, allocation method adjusted for absolute latitude
import numpy as np
import pandas as pd
import metafor as mf

bcg = pd.DataFrame(mf.load_dataset("dat.bcg"))
dat = pd.DataFrame(mf.escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg))
for c in ("yi", "vi", "ablat"):
    dat[c] = dat[c].astype(float)

# Meta-regression with allocation method (3 levels) and absolute latitude
res = mf.rma(dat["yi"], dat["vi"], mods="~ alloc + ablat", data=dat, method="REML")
print(res)

# Adjusted effect for each allocation method: the model prediction at the mean latitude of the trials
mlat = dat["ablat"].mean()
newmods = np.array([[0, 0, mlat],     # alternate
                    [1, 0, mlat],     # random
                    [0, 1, mlat]])    # systematic
pred = mf.predict(res, newmods=newmods)
print(pred)

# The same quantities from emmprep() and its emmeans method (reference grid at the mean latitude)
sav = mf.emmprep(res)
emm = sav.emmeans("alloc")
print(emm)

# Average adjusted effect over the three allocation methods (equal weights): predict at the average of the three design rows
avg = mf.predict(res, newmods=newmods.mean(axis=0))
print(avg)

# Forest plot of the trials with the three adjusted effects added as polygons
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
mf.forest(np.asarray(dat["yi"]), vi=np.asarray(dat["vi"]), slab=list(dat["author"]), ylim=(-2.5, 17), rows=list(range(14, 1, -1)),
          xlab="Log risk ratio")
mf.addpoly(pred, rows=[1, 0, -1], mlab=["alternate", "random", "systematic"])
plt.savefig("fig-adjusted-Python.png", dpi=150)
```

The snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1446 (SE = 0.1124)
tau (square root of estimated tau^2 value):             0.3803
I^2 (residual heterogeneity / unaccounted variability): 70.11%
H^2 (unaccounted variability / sampling variability):   3.35
R^2 (amount of heterogeneity accounted for):            53.84%

Test for Residual Heterogeneity:
QE(df = 9) = 26.2034, p-val = 0.0019

Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.0605, p-val = 0.0114

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt            0.2932  0.4050   0.7239  0.4691  -0.5006   1.0870     
allocrandom       -0.2675  0.3504  -0.7633  0.4453  -0.9543   0.4193     
allocsystematic    0.0585  0.3795   0.1540  0.8776  -0.6854   0.8023     
ablat             -0.0273  0.0092  -2.9650  0.0030  -0.0453  -0.0092  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


     pred     se   ci.lb   ci.ub   pi.lb   pi.ub 
1 -0.6195 0.2935 -1.1948 -0.0442 -1.5610  0.3220 
2 -0.8870 0.1912 -1.2617 -0.5123 -1.7212 -0.0528 
3 -0.5610 0.2443 -1.0399 -0.0822 -1.4469  0.3248 

{'alloc': ['alternate', 'random', 'systematic'], 'emmean': array([-0.6194945 , -0.88698617, -0.56103253]), 'SE': array([0.29354305, 0.1911784 , 0.24433199]), 'df': array([nan, nan, nan]), 'asymp.LCL': array([-1.19482831, -1.26168894, -1.03991442]), 'asymp.UCL': array([-0.04416069, -0.51228339, -0.08215063])}

    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.6892 0.1430 -0.9695 -0.4089 -1.4854 0.1071 
```

## Results

The residual heterogeneity variance is 0.1446.

### Adjusted effects with `predict`

At the mean latitude the adjusted log risk ratio is -0.6195 for alternate, -0.8870 for random and -0.5610 for systematic allocation. The confidence intervals describe the uncertainty about each adjusted mean effect; the prediction intervals
(PI) describe where the true effect of a new trial would lie, so they are wider.

### The same quantities from `emmprep` and emmeans

The marginal means from the reference grid agree with the `predict` results, as they must: both are the linear combination of the coefficients at the same covariate values. emmeans reports the interval as
`asymp.LCL` and `asymp.UCL` because no degrees of freedom are used (a z-based test, as in the model).

### Average adjusted effect

Averaging the three design rows (equal weight for each allocation method) and predicting at that average row gives the equal-weight average of the three adjusted effects: -0.6892 with standard error 0.1430.
It is not the average over the trials as they happen to be distributed across the allocation methods; for that, use weights equal to the observed shares of the three methods in the data.

### Figure

The forest plot shows the 13 observed log risk ratios and, below them, the three adjusted effects as polygons (95 percent confidence intervals). The plot is drawn with the `forest` and `addpoly` functions.

![Forest plot with adjusted effects, Python](computing-adjusted-effects_files/fig-adjusted-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:computing_adjusted_effects).

## How to read this

An adjusted effect is a prediction with the other moderators set to a chosen value. Here latitude is set to its mean; a different choice (say 20 or 45 degrees) gives different adjusted effects, because each coefficient is estimated from a model without interactions that holds the allocation differences constant across latitudes. The coefficient of `random` (-0.2675) is the difference between random and alternate allocation at any fixed latitude; it has a large standard error (0.3504), so the three adjusted effects overlap a lot even though the latitude slope is clearly negative. Adjusted effects with wide, overlapping intervals do not show a difference between methods. Use the confidence interval for the mean effect of a type of study and the prediction interval for a new study. With 13 trials and 4 coefficients the model is estimated from 9 residual degrees of freedom.


## Credit

Inspired by the <code>metafor</code> project page "Computing Adjusted Effects Based on Meta-Regression Models" (https://www.metafor-project.org/doku.php/tips:computing_adjusted_effects); see the original for the R version.
The text, code and results on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
