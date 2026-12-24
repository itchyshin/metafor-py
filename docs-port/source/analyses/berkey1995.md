# Random-effects meta-regression of the BCG vaccine trials

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Random-effects meta-regression of the BCG vaccine trials</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1995).

Checked against R <code>metafor</code> 5.3-4: 62 values, largest difference 2.6e-13. [Details](../r-check/analyses/berkey1995.md)

## Description

The BCG vaccine is used to prevent tuberculosis. Thirteen trials compared vaccinated and unvaccinated groups, and the log risk
ratio of tuberculosis differs a lot between them (the Q test is far beyond chance). One candidate explanation is the absolute latitude of
the trial site, which stands in for how common other mycobacteria are. This page walks through a random-effects meta-regression of the
log risk ratio on latitude, using the empirical Bayes (EB) estimator of the between-trial variance, and compares it with the same
regression under a fixed-effects assumption. Berkey, Hoaglin, Mosteller and Colditz (1995) proposed a random-effects regression model for meta-analysis and used trials of this kind as an example; this page is an independent worked example written for this project.

The data are the `dat.bcg` data set of the metadat package (13 trials; <code>metafor</code> for Python ships the same data).
The columns used are the counts of tuberculosis cases and non-cases in the vaccinated and control groups (`tpos`, `tneg`, `cpos`, `cneg`)
and the absolute latitude `ablat`. The first rows show the structure:

## Code

1. Load the data and turn each 2 x 2 table into a log risk ratio and its sampling variance with `escalc` (`measure = "RR"`).
2. Fit an intercept-only random-effects model with `method = "EB"`.
3. Add latitude as a moderator, again with EB, and fit the same regression with `method = "FE"`.
4. Test the latitude coefficient with `anova` (coefficient 2; the intercept is coefficient 1).
5. Use `predict` with `newmods` to get the risk ratio expected at latitudes 15, 35 and 55 degrees, back-transformed with `exp`.
6. Draw the regression with `regplot`.

```python
# Random-effects meta-regression of the BCG vaccine trials with the empirical Bayes estimator
import numpy as np
import pandas as pd
import metafor as mf

d = pd.DataFrame(mf.load_dataset("dat.bcg"))

# Log risk ratios for the 13 trials
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)

# Intercept-only random-effects model, empirical Bayes estimate of tau^2
res0 = mf.rma(dat["yi"], dat["vi"], method="EB")

# Add absolute latitude as a moderator (EB again), and fit the same model with fixed effects
res1 = mf.rma(dat["yi"], dat["vi"], mods=np.asarray(d["ablat"], dtype=float), method="EB")
res_fe = mf.rma(dat["yi"], dat["vi"], mods=np.asarray(d["ablat"], dtype=float), method="FE")

# Wald-type test of the moderator (coefficient 2; the intercept is coefficient 1)
an = mf.anova(res1, btt=2)

# Predicted risk ratio (back-transformed) at three latitudes
pr = mf.predict(res1, newmods=[15, 35, 55], transf=np.exp)
```

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res0)
print(res1)
print(res_fe)
print(an)
print(pr)
```

What the code prints with those lines added:

```text
Random-Effects Model (k = 13; tau^2 estimator: EB)

tau^2 (estimated amount of total heterogeneity): 0.3181 (SE = 0.1737)
tau (square root of estimated tau^2 value):      0.5640
I^2 (total heterogeneity / total variability):   92.33%
H^2 (total variability / sampling variability):  13.04

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7150  0.1809  -3.9525  <.0001  -1.0695  -0.3604  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: EB)

tau^2 (estimated amount of residual heterogeneity):     0.1421 (SE = 0.0975)
tau (square root of estimated tau^2 value):             0.3770
I^2 (residual heterogeneity / unaccounted variability): 80.11%
H^2 (unaccounted variability / sampling variability):   5.03
R^2 (amount of heterogeneity accounted for):            55.31%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 9.9178, p-val = 0.0016

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt    0.2219  0.3175   0.6990  0.4846  -0.4003   0.8442     
mods      -0.0286  0.0091  -3.1493  0.0016  -0.0463  -0.0108  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Fixed-Effects with Moderators Model (k = 13)

I^2 (residual heterogeneity / unaccounted variability): 64.21%
H^2 (unaccounted variability / sampling variability):   2.79
R^2 (amount of heterogeneity accounted for):            77.98%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 121.4999, p-val < .0001

Model Results:

         estimate      se      zval    pval    ci.lb    ci.ub      
intrcpt    0.3436  0.0810    4.2390  <.0001   0.1847   0.5024  *** 
mods      -0.0292  0.0027  -11.0227  <.0001  -0.0344  -0.0240  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Test of Moderators (coefficient 2):
QM(df = 1) = 9.9178, p-val = 0.0016


    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 0.8134 0.5474 1.2085 0.3517 1.8809 
2 0.4594 0.3521 0.5994 0.2095 1.0076 
3 0.2595 0.1594 0.4225 0.1071 0.6288 
```

## Results

### Figure

The figure is drawn by `regplot`: points scaled by their precision, the fitted line from the EB regression and its 95% confidence band.

![Regression of the log risk ratio on absolute latitude, Python](berkey1995_files/fig_berkey1995_Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1995).

## How to read this

With no moderator, the pooled risk ratio is 0.49, but I2 is 92 percent: the trials disagree far more than sampling error allows, so the pooled value alone is not a good summary. Each extra degree of latitude lowers the log risk ratio by about 0.029 (a risk ratio multiplied by 0.972), and the Wald test gives p = 0.0016. The pseudo-R2 of 55 percent is the share of the between-trial variance accounted for, with the usual caveat that it is unstable when only 13 trials are available. The residual tau2 is 0.142 and the residual Q test is still significant (p = 0.0012), so latitude is not the whole story. The fixed-effects regression gives a slope of -0.0292 with a standard error of 0.0027, a much narrower interval than the random-effects one (0.0091), because it ignores the residual variance between trials. With a significant residual Q test the random-effects standard error is the honest one.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1995).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
