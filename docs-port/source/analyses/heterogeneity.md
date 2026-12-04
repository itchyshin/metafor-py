# Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate).

Checked against R <code>metafor</code> 5.3-4: 98 values, largest difference 3.6e-13. [Details](../r-check/analyses/heterogeneity.md)

## Description

Thirteen trials of the BCG vaccine against tuberculosis do not all find the same effect. A meta-analysis has to say how much they differ,
how sure we are about that amount, and what it means for the next trial. These are different questions and they have different statistics:

- **Q** tests whether the trials differ more than sampling error alone would produce.
- **tau^2** is the variance of the true effects among the trials, in squared units of the effect size; its square root **tau** is their standard deviation, in the units of the effect size.
- **I^2** and **H^2** compare that variation with the sampling variation of a typical trial. They have no unit and are easy to quote,
  but each one is a function of tau^2 and of the size of the trials.
- **Confidence intervals** for tau^2, tau, I^2 and H^2 show how little a set of 13 trials can say about the amount of heterogeneity.
- A **prediction interval** turns the heterogeneity into a statement about where the true effect of a new trial is likely to lie.

## Code

1. Compute the log risk ratio and its sampling variance of each trial with `escalc`.
2. Fit the equal-effects model (`method = "EE"`). Its heterogeneity statistic Q, with k - 1 = 12 degrees of freedom, is the test for heterogeneity.
3. Fit the random-effects model with REML, the default estimator of tau^2, and read tau^2, tau, I^2 and H^2. Fit three other estimators
   (DerSimonian-Laird, maximum likelihood, Paule-Mandel) to see how much the estimator matters.
4. Call `confint` for the confidence intervals. The default is the Q-profile method; `type = "PL"` gives the profile-likelihood interval.
   The interval for I^2 and H^2 comes from the interval for tau^2 by the same formulas that turn tau^2 into I^2 and H^2.
5. Compute I^2 once by hand, from tau^2 and the typical sampling variance, to see what it measures.
6. Call `predict` for the prediction interval of a new trial.
7. Add latitude as a moderator and repeat: residual heterogeneity, R^2 and prediction intervals at three latitudes.

```python
# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
import numpy as np
import metafor as mf

d = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee = mf.rma_uni(yi, vi, method="EE")
print(ee)

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res = mf.rma_uni(yi, vi, method="REML")
print(res)

# other estimators of tau^2, for comparison
dl = mf.rma_uni(yi, vi, method="DL")
ml = mf.rma_uni(yi, vi, method="ML")
pm = mf.rma_uni(yi, vi, method="PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp = mf.confint(res)
ci_pl = mf.confint(res, type="PL")
print(ci_qp)
print(ci_pl)

# I^2 by hand: tau^2 against the typical sampling variance
wi = 1 / vi
vt = (res.k - 1) * wi.sum() / (wi.sum() ** 2 - (wi ** 2).sum())
print(100 * res.tau2 / (res.tau2 + vt))

# 95% prediction interval for the true effect in a new trial
pred = mf.predict(res)
print(pred)

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg = mf.rma_uni(yi, vi, mods=np.asarray(d["ablat"], float), method="REML")
print(rg)
print(mf.confint(rg))
pred_lat = mf.predict(rg, newmods=np.array([20.0, 35.0, 50.0]).reshape(-1, 1))
print(pred_lat)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.12%
H^2 (total variability / sampling variability):  12.69

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4303  0.0405  -10.6247  <.0001  -0.5097  -0.3509  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  <.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1152  0.9647 
tau      0.5597  0.3395  0.9822 
I^2(%)  92.2214 81.3489 97.3341 
H^2     12.8558  5.3616 37.5111 

92.22138607496557

    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.7145 0.1798 -1.0669 -0.3622 -1.8667 0.4376 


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
mods      -0.0291  0.0072  -4.0444  <.0001  -0.0432  -0.0150  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.0764  0.0167  0.7849 
tau      0.2763  0.1292  0.8859 
I^2(%)  68.3931 32.1080 95.6976 
H^2      3.1639  1.4729 23.2428 


     pred     se   ci.lb   ci.ub   pi.lb   pi.ub 
1 -0.3306 0.1340 -0.5932 -0.0680 -0.9325  0.2713 
2 -0.7671 0.1098 -0.9823 -0.5519 -1.3499 -0.1843 
3 -1.2036 0.1716 -1.5400 -0.8672 -1.8412 -0.5660 
```

## Results

Effects are log risk ratios (negative means fewer cases among the vaccinated).


## How to read this

Q = 152.2 on 12 degrees of freedom, p < 0.0001, so chance alone does not explain the spread. Q is the same whichever estimator of tau^2 is used. It grows with the number of trials and with their size, so a significant Q in a large meta-analysis can describe a trivial spread, and a non-significant Q in a small one is weak evidence of homogeneity. tau = 0.56 is a standard deviation on the log risk ratio scale. Taken at face value, true risk ratios vary by a factor of about 1.8 (that is exp(tau)) for a one-standard-deviation step either side of the average. Of the four statistics, only tau is in the units of the effect size; tau^2 is in squared units, and I^2 and H^2 have no unit. I^2 = 92.2% means that true variation makes up an estimated 92% of the total, where the total is tau^2 plus the sampling variance of a typical trial; the rest is sampling error.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
