# Pooling proportions with the Freeman-Tukey double arcsine transformation

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Pooling proportions with the Freeman-Tukey double arcsine transformation</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:miller1978).

Checked against R <code>metafor</code> 5.3-4: 16 values, largest difference 4.3e-14. [Details](../r-check/analyses/miller1978.md)

## Description

A single-group study reports a count: how many of n units showed some outcome. The proportion x/n is awkward to pool, because its
sampling variance depends on the proportion itself, and samples with zero or all events have a degenerate variance. A classic remedy is the
Freeman-Tukey double arcsine transformation, which makes the sampling variance depend almost only on the sample size. The
pooled estimate then lives on the transformed scale and has to be turned back into a proportion. The back-transformation needs a sample size,
and Miller (1978) showed that the harmonic mean of the sample sizes is a sensible single choice for a pooled value.

The eight samples are made up for this page (they are not from any study); sample 3 has no events and sample 7 has a single event, so the transformation does what it is meant to do at the edges.

## Code

1. Enter the counts `xi` and sample sizes `ni`.
2. Compute the transformed proportions and their sampling variances with `escalc` and the measure `PFT`.
3. Fit a random-effects model by REML to the transformed values.
4. Back-transform the pooled value with `transf.ipft.hm` and the harmonic mean of the sample sizes, through `predict`.
5. Back-transform each sample separately with `transf.ipft`.
6. Draw a forest plot on the proportion scale.

```python
# Pooling proportions on the Freeman-Tukey double arcsine scale (our own small example: 8 samples)
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

sample = [f"Sample {i}" for i in range(1, 9)]
xi = np.array([2, 14, 0, 15, 5, 22, 1, 19])        # number with the outcome
ni = np.array([20, 45, 12, 60, 30, 120, 9, 40])   # sample size

# Freeman-Tukey double arcsine transformed proportions and their sampling variances
dat = mf.escalc("PFT", xi=xi, ni=ni)
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# Random-effects model on the transformed scale
res = mf.rma(yi, vi, method="REML", slab=sample)
print(res)

# Back-transform the pooled estimate to a proportion using the harmonic mean of the sample sizes
pred = mf.predict(res, transf=mf.transf_ipft_hm, targs={"ni": ni})
print(pred)

# Back-transform each sample on its own, using its own sample size (a different, per-sample back-transformation)
print(mf.transf_ipft(yi, ni))

# Forest plot on the proportion scale; the harmonic mean of the sample sizes is used for every back-transformation
fp = mf.forest(res, transf=mf.transf_ipft_hm, targs={"ni": ni}, refline=None, xlab="Proportion", header=True, draw=False)
fig, ax = render(fp["trace"], figsize=(6.7, 4.7)); fig.set_size_inches(6.7, 4.7)
fig.savefig("forest-py.png", dpi=150); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
Random-Effects Model (k = 8; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0195 (SE = 0.0149)
tau (square root of estimated tau^2 value):      0.1395
I^2 (total heterogeneity / total variability):   75.09%
H^2 (total variability / sampling variability):  4.01

Test for Heterogeneity:
Q(df = 7) = 23.5731, p-val = 0.0014

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.4794  0.0595  8.0601  <.0001  0.3628  0.5960  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.2006 0.1104 0.3072 0.0157 0.4909 

[0.1        0.31111111 0.         0.25       0.16666667 0.18333333
 0.11111111 0.475     ]
```

## Results

On the transformed scale the pooled value is 0.4794. Back-transformed with the harmonic mean sample size, the pooled proportion is 0.2006 with a 95% confidence interval of 0.1104 to 0.3072 and a 95% prediction interval of 0.0157 to 0.4909.

### Forest plot

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:miller1978). The plot is on the proportion scale.

![Forest plot of eight proportions, Python](miller1978_files/forest-py.png)

## How to read this

On the raw scale a count of zero gives a variance of exactly zero, which breaks inverse-variance weighting; on the double arcsine scale the variance is roughly 1 / (n + 0.5), so every sample, including those with zero events, gets a usable weight. A pooled estimate is not tied to any one sample, so its back-transformation needs a single n, and the harmonic mean of the eight sample sizes is the compromise built into `transf.ipft.hm`. Each sample can be back-transformed with its own n, but there is no such choice for the pooled value, which is why the two functions exist. The interval limits are transformed with the same function, so they are exact on the transformed scale and asymmetric on the proportion scale.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:miller1978).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
