# Reading meta-regression coefficients when the outcome is a log risk ratio

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Reading meta-regression coefficients when the outcome is a log risk ratio</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:meta_regression_with_log_rr).

Checked against R <code>metafor</code> 5.3-4: 95 values, largest difference 4.0e-13. [Details](../r-check/notes/meta-regression-with-log-rr.md)

## Description

Risk ratios are analysed on the log scale, so every coefficient of a meta-regression model for risk ratios is a log risk ratio or a
difference between log risk ratios. Two rules turn them back into numbers that can be read directly:

- the exponential of a predicted value (intercept plus moderator terms) is a **risk ratio**;
- the exponential of a coefficient on its own, or of any difference between two predicted values, is a **ratio of two risk ratios**.

## Code

1. Compute the log risk ratio and its sampling variance from the 2 x 2 counts with `escalc`.
2. Fit the model with the allocation method. Use `predict` with `transf = exp` to get the risk ratio of each group.
3. Use `predict` with `intercept = FALSE` to get ratios of risk ratios between groups.
4. Fit the model with latitude. Predict the risk ratio at several latitudes, and the ratio of risk ratios for a 10 and a 20 degree difference.
5. Refit with latitude centred at 35 degrees and read the intercept as the risk ratio at 35 degrees.
6. Draw the fitted line on the risk ratio scale.

```python
# Reading meta-regression coefficients when the outcome is a log risk ratio (13 BCG vaccine trials)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.bcg")   # counts tpos, tneg, cpos, cneg, plus ablat (latitude) and alloc
es = mf.escalc("RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"])
dat["yi"] = np.asarray(es["yi"]); dat["vi"] = np.asarray(es["vi"])
# yi is the log risk ratio, vaccinated against unvaccinated: below 0 means fewer cases among the vaccinated

# Model 1: a categorical moderator (how the trial allocated people); the reference level is "alternate"
fit_alloc = mf.rma("yi", "vi", mods="~ alloc", data=dat)
print(fit_alloc)

# Risk ratio in each allocation group: intercept plus the dummy codes, then exp()
rr_groups = mf.predict(fit_alloc, newmods=[[0, 0], [1, 0], [0, 1]], transf=np.exp)
print(rr_groups)

# Ratio of two risk ratios: leave the intercept out and exponentiate a contrast of the coefficients
ratio_random_alt = mf.predict(fit_alloc, newmods=[1, 0], intercept=False, transf=np.exp)    # random against alternate
ratio_syst_random = mf.predict(fit_alloc, newmods=[-1, 1], intercept=False, transf=np.exp)  # systematic against random

# Model 2: a continuous moderator (absolute latitude of the trial site, in degrees)
fit_lat = mf.rma("yi", "vi", mods="~ ablat", data=dat)
print(fit_lat)

# Risk ratio at chosen latitudes (0 is the equator, far outside the observed range of 13 to 55 degrees)
rr_lat = mf.predict(fit_lat, newmods=[0, 20, 40, 55], transf=np.exp)
print(rr_lat)

# Ratio of risk ratios for a difference in latitude: only the difference matters
ratio_10 = mf.predict(fit_lat, newmods=10, intercept=False, transf=np.exp)   # 10 degrees further from the equator
ratio_20 = mf.predict(fit_lat, newmods=20, intercept=False, transf=np.exp)   # 20 degrees, for example 40 against 20

# Model 3: the same model with latitude centred at 35 degrees, so that the intercept is inside the data
dat["ablat35"] = dat["ablat"] - 35
fit_c35 = mf.rma("yi", "vi", mods="~ ablat35", data=dat)
rr_at_35 = mf.predict(fit_c35, newmods=0, transf=np.exp)

# Figure: the fitted line on the risk ratio scale
r = mf.regplot(fit_lat, mod="ablat", transf=np.exp, refline=1, xlab="Absolute latitude (degrees)", ylab="Risk ratio", draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("regplot_Python.png", dpi=150); plt.close(fig)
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


    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 0.5957 0.2509 1.4145 0.1381 2.5695 
2 0.3807 0.2255 0.6428 0.1048 1.3824 
3 0.6512 0.3312 1.2804 0.1674 2.5337 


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


    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 1.2859 0.7892 2.0953 0.6202 2.6661 
2 0.7185 0.5526 0.9343 0.3936 1.3117 
3 0.4015 0.3151 0.5115 0.2218 0.7266 
4 0.2595 0.1749 0.3848 0.1328 0.5070 
```

## Results

### Figure: fitted line on the risk ratio scale

![Python regression plot](meta-regression-with-log-rr_files/regplot_Python.png)

Each point is a trial, drawn larger when the trial has more weight. The line is the predicted risk ratio and the band its 95% confidence
interval. A straight line on the log scale becomes a curve after `exp`.

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:meta_regression_with_log_rr).

### Model 3: latitude centred at 35 degrees

| Model 3: latitude centred at 35 degrees | Python |
|---|---|
| Intercept (35 degrees): estimate | -0.767094 |
| Intercept (35 degrees): standard error | 0.109808 |
| Intercept (35 degrees): p value | 2.83242e-12 |
| Intercept (35 degrees): CI lower | -0.982313 |
| Intercept (35 degrees): CI upper | -0.551875 |
| Latitude (per degree): estimate | -0.0291017 |
| Latitude (per degree): standard error | 0.00719555 |
| Latitude (per degree): p value | 5.24586e-05 |
| Latitude (per degree): CI lower | -0.0432047 |
| Latitude (per degree): CI upper | -0.0149986 |
| tau^2 (residual) | 0.0763547 |
| QM (test of moderators) | 16.3571 |
| p value of QM | 5.24586e-05 |
| QE (residual heterogeneity) | 30.7331 |
| R^2 (percent) | 75.6245 |
| Risk ratio at 35 degrees | 0.464361 |
| Risk ratio at 35 degrees: CI lower | 0.374444 |
| Risk ratio at 35 degrees: CI upper | 0.575869 |

## How to read this

The intercept (-0.5180) is the mean log risk ratio for alternate allocation, and its exponential is 0.60 (95% CI 0.25 to 1.41). The coefficient for random allocation (-0.4478) is a difference on the log scale, so its exponential, 0.64, is a ratio of two risk ratios. To get the risk ratio under random allocation, add the coefficient to the intercept and then exponentiate: 0.38 (95% CI 0.23 to 0.64). The figure draws the fitted risk ratio as a curve with its confidence band.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
