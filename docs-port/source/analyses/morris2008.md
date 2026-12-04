# Standardized mean change in pre-post studies

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Standardized mean change in pre-post studies</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:morris2008).

Checked against R <code>metafor</code> 5.3-4: 20 values, largest difference 3.3e-13. [Details](../r-check/analyses/morris2008.md)

## Description

In a pre-post design the same participants are measured before and after an intervention, and the effect size of interest is the change in the mean divided by a
standard deviation. Morris (2008) compared several ways to do that division and recommended standardizing by the pre-test SD, which gives the effect size
`SMCR` in <code>metafor</code>. Its sampling variance needs the correlation between the before and after scores, and its small-sample bias is removed by multiplying
by a correction factor that depends on the degrees of freedom. The factor is available by itself as `cmicalc`.

This page works through that on seven made-up pre-post studies (they are not from any real study): `escalc` with `measure = "SMCR"`, the correction factor from `cmicalc` checked by hand, a random-effects model, and a sensitivity analysis in which the reported correlations are replaced by one assumed value.

## Code

1. Enter, for each study, the number of participants, the means before and after, the SD before and the correlation between before and after scores.
2. Compute the standardized mean change with `escalc` and the measure `SMCR` (change divided by the pre-test SD, bias-corrected).
3. Compute the correction factor with `cmicalc`, in its exact and approximate forms, and confirm that the uncorrected change times the exact factor equals the `escalc` result.
4. Fit a random-effects model by REML.
5. Refit with every correlation set to 0.5, to see how much the unknown-correlation assumption matters.
6. Draw a forest plot.

```python
# Standardized mean change for pre-post designs (SMCR), with our own small example: 7 studies
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

study = np.arange(1, 8)
n      = np.array([20, 35, 48, 15, 62, 28, 40])                      # participants measured before and after
m_pre  = np.array([24.5, 31.2, 18.7, 42.0, 27.3, 35.8, 22.1])        # mean before
m_post = np.array([27.9, 33.0, 22.5, 47.8, 29.1, 42.0, 24.0])        # mean after
sd_pre = np.array([6.1, 7.4, 5.2, 9.8, 6.6, 8.1, 5.9])               # SD before (the standardizer)
ri     = np.array([0.62, 0.48, 0.71, 0.55, 0.66, 0.40, 0.58])        # correlation between before and after scores

# Standardized mean change using the pre-test SD, with the small-sample bias correction built in
dat = mf.escalc("SMCR", m1i=m_post, m2i=m_pre, sd1i=sd_pre, ni=n, ri=ri)
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# The correction factor itself: exact and approximate versions, for n - 1 degrees of freedom
J_exact = mf.cmicalc(n - 1)
J_approx = mf.cmicalc(n - 1, method="approx")

# Uncorrected standardized mean change, and the correction applied by hand
d_raw = (m_post - m_pre) / sd_pre
print(np.column_stack([d_raw, J_exact, J_exact * d_raw, yi]))

# Random-effects model
res = mf.rma(yi, vi, method="REML", slab=[f"Study {i}" for i in study])
print(res)

# Sensitivity: replace the study-specific correlations by a single assumed value of 0.5
dat5 = mf.escalc("SMCR", m1i=m_post, m2i=m_pre, sd1i=sd_pre, ni=n, ri=np.full(7, 0.5))
res5 = mf.rma(np.asarray(dat5["yi"], float), np.asarray(dat5["vi"], float), method="REML")
print(res5)

# Forest plot
fp = mf.forest(res, xlab="Standardized mean change", header=True, draw=False)
fig, ax = render(fp["trace"], figsize=(6.7, 4.4)); fig.set_size_inches(6.7, 4.4)
fig.savefig("forest-py.png", dpi=150); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[[0.55737705 0.95991035 0.535032   0.535032  ]
 [0.24324324 0.97775018 0.23783112 0.23783112]
 [0.73076923 0.98394286 0.71903516 0.71903516]
 [0.59183673 0.94528773 0.559456   0.559456  ]
 [0.27272727 0.98764582 0.26935795 0.26935795]
 [0.7654321  0.97191864 0.74393772 0.74393772]
 [0.3220339  0.98062424 0.31579425 0.31579425]]

Random-Effects Model (k = 7; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0239 (SE = 0.0302)
tau (square root of estimated tau^2 value):      0.1547
I^2 (total heterogeneity / total variability):   47.07%
H^2 (total variability / sampling variability):  1.89

Test for Heterogeneity:
Q(df = 6) = 11.1568, p-val = 0.0836

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.4564  0.0875  5.2127  <.0001  0.2848  0.6279  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 7; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0195 (SE = 0.0303)
tau (square root of estimated tau^2 value):      0.1397
I^2 (total heterogeneity / total variability):   37.41%
H^2 (total variability / sampling variability):  1.60

Test for Heterogeneity:
Q(df = 6) = 9.0522, p-val = 0.1707

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.4529  0.0875  5.1750  <.0001  0.2814  0.6244  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

The pooled standardized mean change is 0.4564 (standard error 0.0875, 95% interval 0.2848 to 0.6279), so on average participants moved by about half a pre-test SD. With every correlation set to 0.5 the pooled value is 0.4529 (standard error 0.0875).

### Effect sizes and correction factors

| Effect sizes and correction factors | Python |
|---|---|
| Standardized mean change yi (corrected) | 0.535032, 0.237831, 0.719035, ... (7 values) |
| Sampling variances vi | 0.0451565, 0.0305223, 0.0174689, ... (7 values) |
| Uncorrected change (post - pre) / SD pre | 0.557377, 0.243243, 0.730769, ... (7 values) |
| Correction factor, exact | 0.95991, 0.97775, 0.983943, ... (7 values) |
| Correction factor, approximate | 0.96, 0.977778, 0.983957, ... (7 values) |
| Uncorrected change times exact factor (by hand) | 0.535032, 0.237831, 0.719035, ... (7 values) |

### Forest plot

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:morris2008).

![Forest plot of standardized mean changes, Python](morris2008_files/forest-py.png)

## How to read this

The change in means is divided by the SD before the intervention, a quantity the intervention has not touched; dividing by the SD of the change scores instead gives a different effect size (SMCC) whose size depends on the before-after correlation, which is the main reason to prefer SMCR when a pre-test SD is reported. The raw ratio overstates the true effect slightly in small samples, so it is multiplied by a correction factor below one that approaches one as the sample grows: here it runs from 0.945 (n = 15) to 0.988 (n = 62). The approximate form 1 - 3 / (4 df - 1) differs from the exact gamma-function form by at most 1.7e-04 in these data.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:morris2008).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
