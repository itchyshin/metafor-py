# Hunter and Schmidt estimator for correlations

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Hunter and Schmidt estimator for correlations</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:hunter_schmidt_method).

Checked against R <code>metafor</code> 5.3-4: 35 values, largest difference 1.8e-12. [Details](../r-check/notes/hunter-schmidt-method.md)

## Description

Hunter and Schmidt proposed a way to meta-analyse correlations that predates most of the random-effects machinery used today. It has three ingredients:
the raw correlation is the effect size (no Fisher transformation), studies are weighted by their sample size, and the between-study variance is
what is left of the observed variance of the correlations after the variance expected from sampling error alone is taken away. <code>metafor</code> contains a
moment estimator of tau^2 named `HS` (a Hunter-Schmidt type estimator) and an option to supply your own weights, so the pieces can be assembled in `rma()`.

This page uses the validity data of a meta-analysis of employment interviews, 160 correlations between interview scores and job performance, with the sample size of each correlation.

## Code

1. Compute raw correlations and their sampling variances with `escalc` (measure `COR`).
2. Fit the random-effects model with three estimators of tau^2 (REML, DL, HS) and look at how much they differ.
3. Refit the HS model with sample-size weights through the `weights` argument and see which numbers change.
4. Recompute the sampling variances from the average correlation (`vtype = "AV"`), the version that matches the Hunter-Schmidt tradition.
5. Look at the weights with `weights()` and repeat the two key calculations by hand.
6. Draw a funnel plot of the correlations.

```python
# Hunter-Schmidt estimator for correlations: McDaniel (1994) validity data, 160 correlations
import numpy as np
import metafor as mf

d = mf.load_dataset("dat.mcdaniel1994")
ri, ni = d["ri"].to_numpy(float), d["ni"].to_numpy(float)

# Raw correlations as the effect size; the default sampling variance uses each study's own r
dat = mf.escalc("COR", ri=ri, ni=ni)

# Three estimators of tau^2, same inverse-variance weights in the mean
res_reml = mf.rma(dat["yi"], dat["vi"], method="REML")
res_dl   = mf.rma(dat["yi"], dat["vi"], method="DL")
res_hs   = mf.rma(dat["yi"], dat["vi"], method="HS")

# Hunter-Schmidt tradition: weight the studies by sample size
res_hsn = mf.rma(dat["yi"], dat["vi"], method="HS", weights=ni)

# Sampling variances from the average correlation (vtype = "AV"), also with sample-size weights
dat_av   = mf.escalc("COR", ri=ri, ni=ni, vtype="AV")
res_hsav = mf.rma(dat_av["yi"], dat_av["vi"], method="HS", weights=ni)

# What the weights are: the model-implied weights as percentages, first three studies
w_iv = mf.weights(res_hs)[:3]
w_n  = mf.weights(res_hsn)[:3]

# Hunter-Schmidt "bare-bones" calculation by hand
rbar = np.sum(ni * ri) / np.sum(ni)                 # sample-size weighted mean correlation
s2r  = np.sum(ni * (ri - rbar) ** 2) / np.sum(ni)   # observed variance of the correlations
s2e  = (1 - rbar ** 2) ** 2 / (ni.mean() - 1)       # expected sampling-error variance
tau2_bare = s2r - s2e

# metafor's HS estimator by hand: (weighted RSS - k) / sum of weights
wi = 1 / np.asarray(dat["vi"], float)
mu = np.sum(wi * np.asarray(dat["yi"], float)) / np.sum(wi)
tau2_hand = (np.sum(wi * (np.asarray(dat["yi"], float) - mu) ** 2) - len(ri)) / np.sum(wi)

# Funnel plot of the correlations
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.funnel(res_hs, xlab="Correlation", level=[90, 95, 99], shade=["white", "gray85", "gray70"], refline=float(res_hs.beta[0]), draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("funnel_Python.png", dpi=150); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
for name, r in [("REML", res_reml), ("DL", res_dl), ("HS", res_hs), ("HS, weights = n", res_hsn), ("HS, vtype AV, weights = n", res_hsav)]:
    print(name, "tau2 =", r.tau2, "estimate =", float(r.beta[0]), "se =", float(r.se[0]))
print("weights (percent), first three studies:", w_iv, w_n)
print("bare-bones tau2:", tau2_bare, " HS by hand:", tau2_hand)
```

What the code prints with those lines added:

```text
REML tau2 = 0.033102700395285914 estimate = 0.2443764994585965 se = 0.01698409906411539
DL tau2 = 0.15461048749397788 estimate = 0.241388574320116 se = 0.032551689523297275
HS tau2 = 0.13830331845920912 estimate = 0.24150072829250585 se = 0.03093717273772437
HS, weights = n tau2 = 0.13830331845920912 estimate = 0.20048605609253678 se = 0.08046505401543673
HS, vtype AV, weights = n tau2 = 0.017910299288937913 estimate = 0.20048605609253678 se = 0.029506426724564418
weights (percent), first three studies: [0.65331631 0.64293665 0.64044448] [0.48724449 0.37632705 0.27333228]
bare-bones tau2: 0.01803946888161153  HS by hand: 0.13830331845920904
```

## Results

### Three estimators of tau^2 (inverse-variance weights)

| Three estimators of tau^2 (inverse-variance weights) | Python |
|---|---|
| tau^2, REML | 0.0331027 |
| tau^2, DL | 0.15461 |
| tau^2, HS | 0.138303 |
| Mean correlation, REML | 0.244376 |
| Mean correlation, DL | 0.241389 |
| Mean correlation, HS | 0.241501 |
| Standard error of the mean, HS | 0.0309372 |
| z value, HS | 7.80617 |
| CI lower, HS | 0.180865 |
| CI upper, HS | 0.302136 |
| Q statistic (159 df) | 6136.92 |
| I^2 (percent), HS | 97.1125 |
| H^2, HS | 34.6315 |

### HS with sample-size weights (weights = ni)

| HS with sample-size weights (weights = ni) | Python |
|---|---|
| tau^2 | 0.138303 |
| Mean correlation | 0.200486 |
| Standard error | 0.0804651 |
| z value | 2.49159 |
| p value | 0.0127172 |
| CI lower | 0.0427774 |
| CI upper | 0.358195 |

### Funnel plot

The funnel plot, with the HS mean as reference line and shaded 90, 95 and 99 percent regions.

![Funnel plot drawn in Python](hunter-schmidt-method_files/funnel_Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:hunter_schmidt_method).

## How to read this

It is a moment estimator: tau^2 = (weighted sum of squares around the weighted mean minus k) divided by the sum of the weights. The row "HS tau^2 computed by hand" reproduces <code>metafor</code>'s value (0.1383) from that formula. With `weights = ni` the tau^2 stays at 0.1383, because the estimator always uses inverse-variance weights. Only the mean (0.2415 to 0.2005) and its standard error (0.0309 to 0.0805) change. The sample-size weighted mean is the same number as the sample-size weighted average of the raw correlations, 0.2005 in the by-hand block. With `vtype = "AV"` all studies use the average correlation inside the variance formula, so the sampling variances no longer depend on each study's own correlation. tau^2 then drops from 0.1383 to 0.0179, close to the bare-bones value 0.0180 computed from observed minus expected variance.


## Not yet available

Nothing that this page needs is missing from the Python copy. The corrections for measurement error and range restriction that Hunter and Schmidt also describe are not part of `escalc` in either R or Python and are not shown.

## Credit

Inspired by the "Hunter and Schmidt Method" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:hunter_schmidt_method](https://www.metafor-project.org/doku.php/tips:hunter_schmidt_method); see the original for the R version. The text, code and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
