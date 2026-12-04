# The random-effects Mantel-Haenszel method

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / The random-effects Mantel-Haenszel method</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:random_effects_mh_method).

Checked against R <code>metafor</code> 5.3-4: 27 values, largest difference 5.7e-14. [Details](../r-check/notes/random-effects-mh-method.md)

## Description

Review software that follows the Cochrane conventions offers, for binary outcomes, an analysis labelled as a random-effects
Mantel-Haenszel method. The name suggests a random-effects version of the Mantel-Haenszel estimator. It is something simpler:
an ordinary inverse-variance random-effects model in which the heterogeneity variance tau2 comes from the DerSimonian-Laird
formula, with one change. The Q statistic that enters the formula measures the spread of the study estimates around the
Mantel-Haenszel pooled estimate, not around the inverse-variance pooled estimate. Everything after that step (the weights,
the pooled estimate, its standard error and interval) is the standard random-effects calculation.

This page rebuilds that calculation step by step with `escalc`, `rma`, `rma.mh` and `predict`, so that the result of such
software can be reproduced and understood. The data are five invented two-arm trials with a binary outcome (events and
group sizes typed into the scripts); they do not come from any published review. The effect size is the log risk ratio.

## Code

1. Compute the log risk ratio and its sampling variance for each trial with `escalc`.
2. Fit the usual random-effects model with the DerSimonian-Laird estimator, as the reference point.
3. Fit the Mantel-Haenszel model with `rma.mh` and take its Q statistic; recompute it by hand to see what it is.
4. Insert that Q into the DerSimonian-Laird formula, tau2 = max(0, (Q - (k - 1)) / C), where C = sum(w) - sum(w^2) / sum(w) and w = 1 / v.
5. Refit the random-effects model with tau2 fixed at this value and back-transform the result to a risk ratio with `predict`.

```python
# The "random-effects Mantel-Haenszel" calculation, step by step (five invented trials)
import numpy as np
import metafor as mf

# Invented counts: events and group sizes in the treated and the control arm
trial = [f"Trial {i}" for i in range(1, 6)]
ai = np.array([12, 30, 8, 45, 5.0]);   n1i = np.array([120, 250, 95, 400, 60.0])
ci = np.array([22, 34, 21, 52, 14.0]); n2i = np.array([118, 245, 98, 410, 62.0])

# Log risk ratios and their sampling variances
dat = mf.escalc("RR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, slab=trial)
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# 1. Usual random-effects model with the DerSimonian-Laird estimate of tau^2
res_dl  = mf.rma(yi, vi, method="DL", slab=trial)
pred_dl = mf.predict(res_dl, transf=np.exp)

# 2. Mantel-Haenszel pooled risk ratio (a common-effect method) and its heterogeneity statistic
res_mh = mf.rma_mh(ai=ai, n1i=n1i, ci=ci, n2i=n2i, measure="RR")
Q_mh   = float(res_mh.QE)

# The same statistic by hand: inverse-variance weighted squared distances from the MH estimate
wi = 1 / vi
k  = len(yi)
Q_hand = np.sum(wi * (yi - res_mh.beta[0]) ** 2)

# 3. Put that Q into the DerSimonian-Laird formula
C       = np.sum(wi) - np.sum(wi ** 2) / np.sum(wi)
tau2_mh = max(0.0, (Q_mh - (k - 1)) / C)

# 4. Random-effects model with tau^2 fixed at that value
res_remh  = mf.rma(yi, vi, tau2=tau2_mh, slab=trial)
pred_remh = mf.predict(res_remh, transf=np.exp)

# Forest plot of the final model
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.forest(res_remh, atransf=np.exp, at=np.log([0.1, 0.25, 0.5, 1, 2]), xlab="Risk ratio (log scale)",
              header=["Trial", "Risk ratio [95% CI]"], mlab="Random effects, tau^2 from the MH-based Q", draw=False)
fig, ax = render(r["trace"], figsize=(8, 4.5)); fig.set_size_inches(8, 4.5)
fig.savefig("forest_Python.png", dpi=150); plt.close(fig)
```

The snippets run on their own from a clone of the repository (see Getting started) .

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res_dl)
print(pred_dl)
print(res_mh)
print("Q from rma_mh and by hand:", Q_mh, Q_hand)
print("tau2 from the MH-based Q:", tau2_mh)
print(res_remh)
print(pred_remh)
```

What the code prints with those lines added:

```text
Random-Effects Model (k = 5; tau^2 estimator: DL)

tau^2 (estimated amount of total heterogeneity): 0.0614 (SE = 0.1071)
tau (square root of estimated tau^2 value):      0.2478
I^2 (total heterogeneity / total variability):   41.72%
H^2 (total variability / sampling variability):  1.72

Test for Heterogeneity:
Q(df = 4) = 6.8632, p-val = 0.1433

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub    
 -0.4222  0.1751  -2.4113  0.0159  -0.7653  -0.0790  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.6556 0.4652 0.9240 0.3618 1.1882 


Equal-Effects Model (k = 5)

I^2 (total heterogeneity / total variability):  41.85%
H^2 (total variability / sampling variability): 1.72

Test for Heterogeneity: 
Q(df = 4) = 6.8789, p-val = 0.1424

Model Results (log scale):

estimate      se     zval    pval    ci.lb    ci.ub 
 -0.3494  0.1221  -2.8616  0.0042  -0.5887  -0.1101 

Model Results (RR scale):

estimate   ci.lb   ci.ub 
  0.7051  0.5550  0.8957 

Q from rma_mh and by hand: 6.878903659765754 6.878903659765754
tau2 from the MH-based Q: 0.06172017463738948

Random-Effects Model (k = 5; user-specified tau^2 value)

tau^2 (specified amount of total heterogeneity): 0.0617 (SE = 0.1067)
tau (square root of specified tau^2 value):      0.2484
I^2 (total heterogeneity / total variability):   41.85%
H^2 (total variability / sampling variability):  1.72

Test for Heterogeneity:
Q(df = 4) = 6.8632, p-val = 0.1433

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub    
 -0.4225  0.1753  -2.4099  0.0160  -0.7661  -0.0789  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.6554 0.4648 0.9242 0.3612 1.1894 
```

## Results

The Mantel-Haenszel pooled risk ratio itself, a common-effect estimate, is 0.7051 (0.5550 to 0.8957).

### Effect sizes

| Effect sizes | Python |
|---|---|
| log risk ratios (5 trials) | -0.622943, -0.145366, -0.93399, ... (5 values) |
| sampling variances | 0.11198, 0.0546635, 0.151889, ... (5 values) |

### Forest plot

The forest plot shows the five trials and the summary of the final model, drawn by the `forest` function.

![Forest plot drawn in Python](random-effects-mh-method_files/forest_Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:random_effects_mh_method).

## How to read this

Only the Q statistic. Around the inverse-variance estimate it is 6.8632; around the Mantel-Haenszel estimate it is 6.8789. The inverse-variance estimate is the value that makes this weighted sum of squares as small as possible, so the Q around any other value, the Mantel-Haenszel estimate included, can only be equal or larger. The tau2 from the MH-based Q is therefore never smaller than the usual DerSimonian-Laird value. tau2 moves from 0.0614 to 0.0617, and the pooled risk ratio from 0.6556 to 0.6554. The intervals differ in the third or fourth decimal. With trials of this size the two analyses tell the same story; the gap grows when the Mantel-Haenszel and inverse-variance estimates are far apart, which happens with sparse data.


## Not yet available

Nothing needed for this page is missing in Python.

## Credit

Inspired by the "random-effects Mantel-Haenszel method" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:random_effects_mh_method](https://www.metafor-project.org/doku.php/tips:random_effects_mh_method); see the original for the R version. The text, code, data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
