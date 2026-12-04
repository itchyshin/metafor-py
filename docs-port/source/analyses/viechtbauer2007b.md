# Random-effects models and moderators: St. John's wort for depression

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Random-effects models and moderators: St. John&#x27;s wort for depression</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007b).

Checked against R <code>metafor</code> 5.3-4: 64 values, largest difference 2.2e-13. [Details](../r-check/analyses/viechtbauer2007b.md)

## Description

A random-effects model for a meta-analysis estimates an average effect and the variance of the true effects around it (tau2). If the studies differ in
measurable ways, those differences can be added to the model as moderators, which turns it into a mixed-effects meta-regression: the average effect
becomes a function of the moderators, and tau2 now describes the heterogeneity that is left over. This page works through the sequence on a real data
set, `dat.linde2005` from the metadat package (<code>metafor</code> for Python ships the same data): 26 randomised trials of
extracts of St. John's wort (Hypericum perforatum) against placebo, with response to treatment as the outcome.

The effect size is the log risk ratio of response (treatment against placebo), computed with `escalc`. The page fits an equal-effects model and a random-effects model with the DerSimonian-Laird estimator, then mixed-effects models with publication year and with a binary indicator of whether the trial sample was restricted to patients with major depression, obtains predictions for new moderator values with `predict(newmods = ...)`, and draws a regression plot with `regplot`.

## Code

1. Compute log risk ratios and sampling variances with `escalc`; centre the publication year at 1990.
2. Fit the equal-effects model and the random-effects model (DL) and look at heterogeneity.
3. Fit mixed-effects models with year, with the major-depression indicator, and with both (REML).
4. Predict risk ratios for the years 1980, 1990 and 2000 with `predict` and `newmods`, back-transformed with `exp`.
5. Draw the regression plot from a grid of predictions passed to `regplot`.

```python
# Random-effects models and moderators: St. John's wort for depression (risk ratios)
import numpy as np
import pandas as pd
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Log risk ratios of response, treatment versus placebo (studies with missing counts get NA)
dat = pd.DataFrame(mf.load_dataset("dat.linde2005"))
es = mf.escalc("RR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
dat["yi"], dat["vi"] = np.asarray(es["yi"]), np.asarray(es["vi"])
dat["yearc"] = dat["year"] - 1990   # publication year centred at 1990

# Equal-effects and random-effects (DerSimonian-Laird) models
res_ee = mf.rma_uni(dat["yi"], dat["vi"], data=dat, method="EE")
res_dl = mf.rma_uni(dat["yi"], dat["vi"], data=dat, method="DL")
print(res_dl)
print(mf.predict(res_dl, transf=np.exp))

# Mixed-effects models with one moderator each, and with both (REML)
res_year = mf.rma_uni(dat["yi"], dat["vi"], mods="~ yearc", data=dat, method="DL")
res_major = mf.rma_uni(dat["yi"], dat["vi"], mods="~ major", data=dat, method="DL")
res_both = mf.rma_uni(dat["yi"], dat["vi"], mods="~ yearc + major", data=dat, method="REML")
print(res_year)

# Predicted risk ratios at chosen publication years
pred = mf.predict(res_year, newmods=[1980 - 1990, 1990 - 1990, 2000 - 1990], transf=np.exp)
print(pred)

# Regression plot: log risk ratio against publication year with confidence and prediction bands
plt.figure(figsize=(7, 5.2))
xs = np.linspace(-10, 12, 23)                             # grid of centred years
pred_grid = mf.predict(res_year, newmods=xs)               # predictions on the log scale, passed to regplot
mf.regplot(res_year, mod="yearc", pred=pred_grid, xvals=xs, pi=True,
           xlab="Year (centred at 1990)", ylab="Log risk ratio")
plt.savefig("regplot-Python.png", dpi=110)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
Random-Effects Model (k = 24; tau^2 estimator: DL)

tau^2 (estimated amount of total heterogeneity): 0.1390 (SE = 0.0688)
tau (square root of estimated tau^2 value):      0.3729
I^2 (total heterogeneity / total variability):   72.76%
H^2 (total variability / sampling variability):  3.67

Test for Heterogeneity:
Q(df = 23) = 84.4380, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.5547  0.0995  5.5759  <.0001  0.3597  0.7497  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 1.7415 1.4330 2.1164 0.8174 3.7102 


Mixed-Effects Model (k = 24; tau^2 estimator: DL)

tau^2 (estimated amount of residual heterogeneity):     0.0969 (SE = 0.0529)
tau (square root of estimated tau^2 value):             0.3112
I^2 (residual heterogeneity / unaccounted variability): 64.52%
H^2 (unaccounted variability / sampling variability):   2.82
R^2 (amount of heterogeneity accounted for):            30.33%

Test for Residual Heterogeneity:
QE(df = 22) = 62.0152, p-val < .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 12.4832, p-val = 0.0004

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.9935  0.1591   6.2430  <.0001   0.6816   1.3054  *** 
yearc     -0.0679  0.0192  -3.5332  0.0004  -0.1056  -0.0302  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    pred  ci.lb   ci.ub  pi.lb   pi.ub 
1 5.3255 2.7540 10.2982 2.1689 13.0767 
2 2.7007 1.9771  3.6893 1.3613  5.3582 
3 1.3696 1.1120  1.6870 0.7189  2.6095 
```

## Results

### Models with moderators

| Mixed-effects model with major depression sample (DL) | Python |
|---|---|
| Residual tau2 | 0.123636 |
| R2 (%) | 11.0682 |
| QM (1 df) | 5.62788 |
| p value of QM | 0.017677 |
| Intercept | 0.837455 |
| Coefficient of major | -0.46799 |
| Standard error of coefficient | 0.197271 |
| p value of coefficient | 0.017677 |

| Mixed-effects model with both moderators (REML) | Python |
|---|---|
| Residual tau2 | 0.12535 |
| R2 (%) | 34.8655 |
| QM (2 df) | 11.3277 |
| p value of QM | 0.00346918 |
| Intercept | 1.01342 |
| Slope of year | -0.0684057 |
| Coefficient of major | -0.00929432 |
| Standard error of year slope | 0.0285879 |
| Standard error of major | 0.275978 |
| Log-likelihood | -16.8082 |

### Predictions from the year model

The values are risk ratios (the exponential of the predicted log risk ratio) with 95% confidence and prediction intervals.

### Figures

Regression plot of the log risk ratio on publication year (centred at 1990) from the DL mixed-effects model, with the 95% confidence band (dashed) and the 95% prediction band (dotted);
the area of each point is proportional to the study's weight.

![Python regression plot](viechtbauer2007b_files/regplot-Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007b).

## How to read this

The random-effects model pools the 24 usable trials to a risk ratio of 1.74 (95% CI 1.43 to 2.12), so on average the extract does better than placebo. But tau2 = 0.139 and I2 = 73% say the trials differ by more than chance, and the prediction interval of 0.82 to 3.71 means a new trial could show anything from a small harm to a large benefit. Publication year explains part of that spread: the log risk ratio falls by 0.068 per year (p = 0.0004), R2 is 30%, and the residual tau2 drops from 0.139 to 0.097, although the residual Q test (QE) still points to heterogeneity that year does not explain. The predicted risk ratio goes from 5.33 in 1980 to 2.70 in 1990 and 1.37 in 2000, and the 1980 value rests on very few trials. The major-depression indicator on its own has a coefficient of -0.47 (p = 0.018, R2 = 11%), but next to year it shrinks to -0.009, so it adds little once year is in the model. These are comparisons between trials, not effects of time or of the sample type.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007b).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
