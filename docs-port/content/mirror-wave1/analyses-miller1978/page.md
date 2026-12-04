# Pooling proportions with the Freeman-Tukey double arcsine transformation

## Description

A single-group study reports a count: how many of n units showed some outcome. The proportion x/n is awkward to pool, because its
sampling variance depends on the proportion itself, and samples with zero or all events have a degenerate variance. A classic remedy is the
Freeman-Tukey double arcsine transformation, which makes the sampling variance depend almost only on the sample size. The
pooled estimate then lives on the transformed scale and has to be turned back into a proportion. The back-transformation needs a sample size,
and Miller (1978) showed that the harmonic mean of the sample sizes is a sensible single choice for a pooled value.

This page shows the whole sequence in R metafor 5.3-4, metafor for Python and metafor for Julia: `escalc` with `measure = "PFT"`, a random-effects model, the
back-transformation of the pooled value with `transf.ipft.hm`, the back-transformation of single samples with `transf.ipft`, and a forest plot
on the proportion scale. The eight samples are made up for this page (they are not from any study); sample 3 has no events and sample 7 has a single event, so the
transformation does what it is meant to do at the edges. Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Enter the counts `xi` and sample sizes `ni`.
2. Compute the transformed proportions and their sampling variances with `escalc` and the measure `PFT`.
3. Fit a random-effects model by REML to the transformed values.
4. Back-transform the pooled value with `transf.ipft.hm` and the harmonic mean of the sample sizes, through `predict`.
5. Back-transform each sample separately with `transf.ipft`.
6. Draw a forest plot on the proportion scale.
7. Compare the numbers across languages.

### R

```r
# Pooling proportions on the Freeman-Tukey double arcsine scale (our own small example: 8 samples)
library(metafor)

dat <- data.frame(sample = paste("Sample", 1:8),
                  xi = c(2, 14, 0, 15, 5, 22, 1, 19),      # number with the outcome
                  ni = c(20, 45, 12, 60, 30, 120, 9, 40)) # sample size

# Freeman-Tukey double arcsine transformed proportions and their sampling variances
dat <- escalc(measure = "PFT", xi = xi, ni = ni, data = dat)

# Random-effects model on the transformed scale
res <- rma(yi, vi, data = dat, method = "REML")
res

# Back-transform the pooled estimate to a proportion using the harmonic mean of the sample sizes
pred <- predict(res, transf = transf.ipft.hm, targs = list(ni = dat$ni))
pred

# Back-transform each sample on its own, using its own sample size
transf.ipft(dat$yi, dat$ni)

# Forest plot on the proportion scale; the harmonic mean of the sample sizes is used for every back-transformation
png("forest-r.png", width = 1000, height = 700, res = 150)
forest(res, slab = dat$sample, transf = transf.ipft.hm, targs = list(ni = dat$ni),
       refline = NA, xlab = "Proportion", header = TRUE)
dev.off()
```

### Python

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

### Julia

```julia
# Pooling proportions on the Freeman-Tukey double arcsine scale (our own small example: 8 samples)
using Metafor, CairoMakie

sample = ["Sample $i" for i in 1:8]
xi = [2, 14, 0, 15, 5, 22, 1, 19]        # number with the outcome
ni = [20, 45, 12, 60, 30, 120, 9, 40]   # sample size

# Freeman-Tukey double arcsine transformed proportions and their sampling variances
dat = escalc("PFT"; xi = xi, ni = ni)
yi, vi = dat.yi, dat.vi

# Random-effects model on the transformed scale
res = rma(yi, vi; method = "REML", slab = sample)
res

# Back-transform the pooled estimate to a proportion using the harmonic mean of the sample sizes
pred = predict(res; transf = transf_ipft_hm, targs = (ni = ni,))
pred

# Back-transform each sample on its own, using its own sample size (a different, per-sample back-transformation)
transf_ipft(yi; ni = ni)

# Forest plot on the proportion scale; the harmonic mean of the sample sizes is used for every back-transformation
back(x) = transf_ipft_hm(x; targs = (ni = ni,))   # in Julia, targs is a keyword, so wrap it in a small function
fp = forest_trace(res; transf = back, refline = nothing, xlab = "Proportion", header = true)
Metafor.render_trace(fp.trace; file = "forest-jl.png", size = (500, 350))
```

These snippets run on their own once the package is installed. The scripts that produced the saved results (`miller1978.R`, `miller1978.py`, `miller1978.jl`) run these snippets and
additionally write the numbers to a results file; `run_all.sh` runs the three in turn.

One interface difference: in R and Python the extra arguments of the back-transformation are passed as `targs`. In Julia `predict` takes `targs` too, but the
forest function applies the transformation to one value at a time without the extra arguments, so the snippet wraps `transf_ipft_hm` in a small function
(`back`) that already holds the sample sizes.

## Results

On the transformed scale the pooled value is 0.4794. Back-transformed with the harmonic mean sample size, the pooled proportion is 0.2006 with a 95% confidence interval
of 0.1104 to 0.3072 and a 95% prediction interval of 0.0157 to 0.4909. The tables set R, Python and Julia side by side.

### Random-effects model (REML) on the double arcsine scale

| Random-effects model (REML) on the double arcsine scale | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Transformed proportions yi | 0.350662, 0.596073, 0.140517, ... (8 values) | 0.350662, 0.596073, 0.140517, ... (8 values) | 0.350662, 0.596073, 0.140517, ... (8 values) | 4.4e-16 | ok |
| Sampling variances vi | 0.0121951, 0.00549451, 0.02, ... (8 values) | 0.0121951, 0.00549451, 0.02, ... (8 values) | 0.0121951, 0.00549451, 0.02, ... (8 values) | 1.2e-17 | ok |
| Estimate (pooled, transformed scale) | 0.479381 | 0.479381 | 0.479381 | 5.0e-16 | ok |
| Standard error | 0.0594755 | 0.0594755 | 0.0594755 | 4.2e-17 | ok |
| z value | 8.06015 | 8.06015 | 8.06015 | 1.8e-15 | ok |
| p value | 7.6201e-16 | 7.6201e-16 | 7.6201e-16 | 1.5e-29 | ok |
| CI lower | 0.362811 | 0.362811 | 0.362811 | 4.4e-16 | ok |
| CI upper | 0.595951 | 0.595951 | 0.595951 | 6.7e-16 | ok |
| tau^2 | 0.0194739 | 0.0194739 | 0.0194739 | 3.5e-17 | ok |
| I^2 (percent) | 75.0918 | 75.0918 | 75.0918 | 4.3e-14 | ok |
| Q statistic (7 df) | 23.5731 | 23.5731 | 23.5731 | 2.8e-14 | ok |
| p value of Q | 0.00135378 | 0.00135378 | 0.00135378 | 3.3e-18 | ok |
| Log-likelihood | 2.20115 | 2.20115 | 2.20115 | 5.3e-15 | ok |

### Back-transformation to proportions

| Back-transformation to proportions | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled proportion (harmonic mean sample size) | 0.200559 | 0.200559 | 0.200559 | 3.3e-16 | ok |
| Confidence interval lower | 0.110372 | 0.110372 | 0.110372 | 1.8e-16 | ok |
| Confidence interval upper | 0.307158 | 0.307158 | 0.307158 | 1.7e-16 | ok |
| Prediction interval lower | 0.0157319 | 0.0157319 | 0.0157319 | 2.5e-16 | ok |
| Prediction interval upper | 0.490926 | 0.490926 | 0.490926 | 1.7e-16 | ok |
| Each sample back-transformed with its own n | 0.1, 0.311111, 0, ... (8 values) | 0.1, 0.311111, 0, ... (8 values) | 0.1, 0.311111, 0, ... (8 values) | 3.6e-16 | ok |

### Forest plot

The same plot drawn by each language, on the proportion scale (R first, then Python, then Julia).

![Forest plot of eight proportions, R](forest-r.png)

![Forest plot of eight proportions, Python](forest-py.png)

![Forest plot of eight proportions, Julia](forest-jl.png)

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 19 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 4.3e-14, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`. The between-sample variance comes from an iterative optimiser, so it is the quantity most likely to
differ in the last digits; the closed-form quantities (the transformed values and variances) agree to rounding error.

## How to read it

- **Why a transformation.** On the raw scale a proportion near 0 or 1 has a tiny variance, and a count of zero gives a variance of exactly zero, which breaks inverse-variance weighting. On the double arcsine scale
  the variance is roughly 1 / (n + 0.5), so every sample, including those with zero events, gets a usable weight.
- **One sample size for the pooled value.** The pooled estimate is not tied to any one sample, so its back-transformation needs a single n. The harmonic mean of the eight sample sizes
  is the compromise built into `transf.ipft.hm`. Back-transforming each sample with its own n (the last block of the first table) is fine for the individual samples but there is no
  such choice for the pooled value, which is why the two functions exist.
- **Confidence and prediction intervals.** The interval limits are transformed with the same function, so they are exact on the transformed scale and asymmetric on the proportion scale. The prediction interval is wider than the confidence interval here because
  the samples are heterogeneous (tau^2 = 0.0195, I^2 = 75.1 percent).
- **Caveat.** The pooled proportion depends mildly on the harmonic mean, which in turn depends on which samples are included. Report the value you used, and consider a logit-scale model as a check.
- **Credit.** Inspired by the metafor project page on Miller (1978), https://www.metafor-project.org/doku.php/analyses:miller1978 ; see the original for the R version. The data, code, figures and text on this page were written for this project.
