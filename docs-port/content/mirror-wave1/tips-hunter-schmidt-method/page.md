# Hunter and Schmidt estimator for correlations

## Description

Hunter and Schmidt proposed a way to meta-analyse correlations that predates most of the random-effects machinery used today. It has three ingredients:
the raw correlation is the effect size (no Fisher transformation), studies are weighted by their sample size, and the between-study variance is
what is left of the observed variance of the correlations after the variance expected from sampling error alone is taken away. metafor contains a
moment estimator of tau^2 named `HS` (a Hunter-Schmidt type estimator) and an option to supply your own weights, so the pieces can be assembled in `rma()`.

This page uses the validity data of a meta-analysis of employment interviews, 160 correlations between interview scores and job performance, with the
sample size of each correlation. The data come from the companion data package (`metadat` in R and Python, `Metadat` in Julia), data set `dat.mcdaniel1994`; the
rows are not shown here. We fit the model in R metafor 5.3-4, metafor for Python and metafor for Julia and check that the three agree.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute raw correlations and their sampling variances with `escalc` (measure `COR`).
2. Fit the random-effects model with three estimators of tau^2 (REML, DL, HS) and look at how much they differ.
3. Refit the HS model with sample-size weights through the `weights` argument and see which numbers change.
4. Recompute the sampling variances from the average correlation (`vtype = "AV"`), the version that matches the Hunter-Schmidt tradition.
5. Look at the weights with `weights()` and repeat the two key calculations by hand.
6. Draw a funnel plot of the correlations.

### R

```r
# Hunter-Schmidt estimator for correlations: McDaniel (1994) validity data, 160 correlations
library(metafor)
library(metadat)

# Raw correlations as the effect size; the default sampling variance uses each study's own r
dat <- escalc(measure = "COR", ri = ri, ni = ni, data = dat.mcdaniel1994)

# Three estimators of tau^2, same inverse-variance weights in the mean
res.reml <- rma(yi, vi, data = dat, method = "REML")
res.dl   <- rma(yi, vi, data = dat, method = "DL")
res.hs   <- rma(yi, vi, data = dat, method = "HS")

# Hunter-Schmidt tradition: weight the studies by sample size
res.hsn <- rma(yi, vi, data = dat, method = "HS", weights = ni)

# Sampling variances from the average correlation (vtype = "AV"), also with sample-size weights
dat.av   <- escalc(measure = "COR", ri = ri, ni = ni, data = dat.mcdaniel1994, vtype = "AV")
res.hsav <- rma(yi, vi, data = dat.av, method = "HS", weights = ni)

# What the weights are: the model-implied weights as percentages, first three studies
w.iv <- weights(res.hs)[1:3]
w.n  <- weights(res.hsn)[1:3]

# Hunter-Schmidt "bare-bones" calculation by hand
n    <- dat$ni
rbar <- sum(n * dat$ri) / sum(n)                     # sample-size weighted mean correlation
s2r  <- sum(n * (dat$ri - rbar)^2) / sum(n)          # observed variance of the correlations
s2e  <- (1 - rbar^2)^2 / (mean(n) - 1)               # expected sampling-error variance
tau2.bare <- s2r - s2e

# metafor's HS estimator by hand: (weighted RSS - k) / sum of weights
wi <- 1 / dat$vi
mu <- sum(wi * dat$yi) / sum(wi)
tau2.hand <- (sum(wi * (dat$yi - mu)^2) - length(dat$yi)) / sum(wi)

# Funnel plot of the correlations
png("funnel_R.png", width = 7, height = 5.5, units = "in", res = 150)
funnel(res.hs, xlab = "Correlation", level = c(90, 95, 99), shade = c("white", "gray85", "gray70"), refline = coef(res.hs))
dev.off()
```

### Python

```python
# Hunter-Schmidt estimator for correlations: McDaniel (1994) validity data, 160 correlations
import numpy as np
import metadat
import metafor as mf

d = metadat.load("dat.mcdaniel1994", as_frame=True)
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

### Julia

```julia
# Hunter-Schmidt estimator for correlations: McDaniel (1994) validity data, 160 correlations
using Metafor, Metadat, Statistics

d  = Metadat.dat_mcdaniel1994()
ri = Float64.(d.ri); ni = Float64.(d.ni)

# Raw correlations as the effect size; the default sampling variance uses each study's own r
dat = escalc("COR"; ri = ri, ni = ni)

# Three estimators of tau^2, same inverse-variance weights in the mean
res_reml = rma(dat.yi, dat.vi; method = "REML")
res_dl   = rma(dat.yi, dat.vi; method = "DL")
res_hs   = rma(dat.yi, dat.vi; method = "HS")

# Hunter-Schmidt tradition: weight the studies by sample size
res_hsn = rma(dat.yi, dat.vi; method = "HS", weights = ni)

# Sampling variances from the average correlation (vtype = "AV"), also with sample-size weights
dat_av   = escalc("COR"; ri = ri, ni = ni, vtype = "AV")
res_hsav = rma(dat_av.yi, dat_av.vi; method = "HS", weights = ni)

# What the weights are: the model-implied weights as percentages, first three studies
w_iv = weights(res_hs)[1:3]
w_n  = weights(res_hsn)[1:3]

# Hunter-Schmidt "bare-bones" calculation by hand
rbar = sum(ni .* ri) / sum(ni)                       # sample-size weighted mean correlation
s2r  = sum(ni .* (ri .- rbar) .^ 2) / sum(ni)        # observed variance of the correlations
s2e  = (1 - rbar^2)^2 / (mean(ni) - 1)               # expected sampling-error variance
tau2_bare = s2r - s2e

# metafor's HS estimator by hand: (weighted RSS - k) / sum of weights
wi = 1 ./ Float64.(dat.vi)
mu = sum(wi .* dat.yi) / sum(wi)
tau2_hand = (sum(wi .* (dat.yi .- mu) .^ 2) - length(ri)) / sum(wi)

# Funnel plot of the correlations
using CairoMakie
using Metafor: render_trace, funnel_trace
r = funnel_trace(res_hs; xlab = "Correlation", level = [90, 95, 99], shade = ["white", "gray85", "gray70"], refline = res_hs.beta[1])
render_trace(hasproperty(r, :trace) ? r.trace : r.calls; file = "funnel_Julia.png", size = (700, 550))
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results (`hs.R`, `hs.py`, `hs.jl`) run the snippets and then write
the numbers to the results files.

## Results

The R 5.3-4 numbers first, then the three languages side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Number of correlations | 160 |
| tau^2 with REML, DL and HS | 0.0331, 0.1546, 0.1383 |
| Mean correlation, HS, inverse-variance weights (standard error) | 0.2415 (0.0309) |
| Mean correlation, HS, weights = ni (standard error) | 0.2005 (0.0805) |
| tau^2 with vtype = "AV" and weights = ni | 0.0179 |
| Bare-bones tau^2 by hand | 0.0180 |

### Three estimators of tau^2 (inverse-variance weights)

| Three estimators of tau^2 (inverse-variance weights) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, REML | 0.0331027 | 0.0331027 | 0.0331027 | 3.5e-17 | ok |
| tau^2, DL | 0.15461 | 0.15461 | 0.15461 | 1.9e-16 | ok |
| tau^2, HS | 0.138303 | 0.138303 | 0.138303 | 1.1e-16 | ok |
| Mean correlation, REML | 0.244376 | 0.244376 | 0.244376 | 5.0e-16 | ok |
| Mean correlation, DL | 0.241389 | 0.241389 | 0.241389 | 1.1e-16 | ok |
| Mean correlation, HS | 0.241501 | 0.241501 | 0.241501 | 3.1e-16 | ok |
| Standard error of the mean, HS | 0.0309372 | 0.0309372 | 0.0309372 | 5.2e-17 | ok |
| z value, HS | 7.80617 | 7.80617 | 7.80617 | 4.4e-15 | ok |
| CI lower, HS | 0.180865 | 0.180865 | 0.180865 | 6.1e-16 | ok |
| CI upper, HS | 0.302136 | 0.302136 | 0.302136 | 5.6e-17 | ok |
| Q statistic (159 df) | 6136.92 | 6136.92 | 6136.92 | 1.8e-12 | ok |
| I^2 (percent), HS | 97.1125 | 97.1125 | 97.1125 | 2.8e-14 | ok |
| H^2, HS | 34.6315 | 34.6315 | 34.6315 | 1.4e-14 | ok |

### HS with sample-size weights (weights = ni)

| HS with sample-size weights (weights = ni) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 | 0.138303 | 0.138303 | 0.138303 | 1.1e-16 | ok |
| Mean correlation | 0.200486 | 0.200486 | 0.200486 | 2.2e-16 | ok |
| Standard error | 0.0804651 | 0.0804651 | 0.0804651 | 5.6e-17 | ok |
| z value | 2.49159 | 2.49159 | 2.49159 | 2.2e-15 | ok |
| p value | 0.0127172 | 0.0127172 | 0.0127172 | 6.2e-17 | ok |
| CI lower | 0.0427774 | 0.0427774 | 0.0427774 | 5.1e-16 | ok |
| CI upper | 0.358195 | 0.358195 | 0.358195 | 3.9e-16 | ok |

### Sampling variances from the average correlation (vtype = AV)

| Sampling variances from the average correlation (vtype = AV) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| vi, study 1 | 0.00755104 | 0.00755104 | 0.00755104 | 4.3e-18 | ok |
| vi, study 2 | 0.00980028 | 0.00980028 | 0.00980028 | 1.7e-18 | ok |
| vi, study 3 | 0.0135474 | 0.0135474 | 0.0135474 | 6.9e-18 | ok |
| tau^2 (HS, weights = ni) | 0.0179103 | 0.0179103 | 0.0179103 | 1.7e-17 | ok |
| Mean correlation | 0.200486 | 0.200486 | 0.200486 | 2.2e-16 | ok |
| Standard error | 0.0295064 | 0.0295064 | 0.0295064 | 4.5e-17 | ok |

### Weights and the by-hand calculations

| Weights and the by-hand calculations | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Weight of study 1, inverse variance (percent) | 0.653316 | 0.653316 | 0.653316 | 5.6e-16 | ok |
| Weight of study 2, inverse variance (percent) | 0.642937 | 0.642937 | 0.642937 | 1.1e-16 | ok |
| Weight of study 1, weights = ni (percent) | 0.487244 | 0.487244 | 0.487244 | 5.6e-17 | ok |
| Weight of study 2, weights = ni (percent) | 0.376327 | 0.376327 | 0.376327 | 3.3e-16 | ok |
| Sample-size weighted mean correlation | 0.200486 | 0.200486 | 0.200486 | 1.7e-16 | ok |
| Observed variance of the correlations | 0.0239156 | 0.0239156 | 0.0239156 | 3.8e-17 | ok |
| Expected sampling-error variance | 0.0058761 | 0.0058761 | 0.0058761 | 0 | ok |
| Bare-bones tau^2 (observed minus expected) | 0.0180395 | 0.0180395 | 0.0180395 | 3.1e-17 | ok |
| HS tau^2 computed by hand | 0.138303 | 0.138303 | 0.138303 | 5.6e-17 | ok |

### Funnel plot

The same funnel plot from the three packages, with the HS mean as reference line and shaded 90, 95 and 99 percent regions. The shading and the axis ticks differ a little
between the three drawing systems; the points are the same.

| R | Python | Julia |
|---|---|---|
| ![Funnel plot drawn in R](funnel_R.png) | ![Funnel plot drawn in Python](funnel_Python.png) | ![Funnel plot drawn in Julia](funnel_Julia.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 35 quantities. The largest absolute difference from R in any of them is 1.8e-12;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.
Every quantity on this page is closed-form, so agreement is at rounding level.

## How to read it

- **What `method = "HS"` does.** It is a moment estimator: tau^2 = (weighted sum of squares around the weighted mean minus k) divided by the sum of the weights. The row "HS tau^2 computed by hand" reproduces
  metafor's value (0.1383) from that formula.
- **The weights argument changes the mean, not tau^2.** With `weights = ni` the tau^2 stays at 0.1383, because the estimator always uses inverse-variance weights. Only the mean
  (0.2415 to 0.2005) and its standard error (0.0309 to 0.0805) change. The sample-size weighted mean is the same number as the sample-size weighted average of the raw correlations,
  0.2005 in the by-hand block.
- **Sampling variances matter more than the estimator name.** With `vtype = "AV"` all studies use the average correlation inside the variance formula, so the sampling variances no longer depend on each study's own correlation.
  tau^2 then drops from 0.1383 to 0.0179, close to the bare-bones value 0.0180 computed from observed minus expected variance. The two are not identical because the by-hand
  calculation weights by n and uses the mean sample size, while `rma` weights by inverse variance.
- **The estimators disagree a lot on these data.** REML gives 0.0331 and DL gives 0.1546 with the same sampling variances. A plausible reason is that the per-study variance formula makes studies with large correlations look very precise, so
  a few high-weight points dominate the moment estimators; this was not investigated further. If tau^2 matters for your question, report more than one estimator and say which variances you used.
- **Choose by the question.** If you want to follow the Hunter-Schmidt convention, use `vtype = "AV"`, `method = "HS"` and `weights = ni`. If you want a conventional random-effects analysis, the
  Fisher z transformation (`measure = "ZCOR"`) usually behaves better than raw correlations; that is a different page.

## Not yet available

Nothing that this page needs is missing from the Python or Julia copies. The corrections for measurement error and range restriction that Hunter and Schmidt also describe are not part of `escalc` in any of the three languages and are not shown.

## Credit

Inspired by the "Hunter and Schmidt Method" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:hunter_schmidt_method; see the original for the R version. The text, code and figures on this page were written for this project.
