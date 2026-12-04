# Spatially correlated effects: distance-based structures

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Spatially correlated effects: distance-based structures</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 70 values, largest difference 4.0e-09. [Details](../r-check/analyses/spatial-maire2019.md)

## Description

Sometimes the effects in a meta-analysis are not independent because they come from places that are close to each other: two sampling stations on the same river
share their environment, so their true effects are alike, and the closer they are the more alike. A spatial random-effects structure puts this into the model:
the correlation between the random effects of two stations is a decreasing function of the distance between them, controlled by a range parameter (called `rho`
in `rma.mv`), next to the usual variance (`tau2`). This page fits such models to trends in fish communities along French rivers and asks what changes compared
with treating the stations as independent.

The data are the `dat.maire2019` data set of the metadat package (<code>metafor</code> for Python ships the same data). It has one row for each of 35
sampling stations at 11 sites, with Mann-Kendall trend statistics for three groups of species and their sampling variances (corrected for autocorrelation over time), and a
second table, a 35 x 35 matrix of river distances in kilometres. Stations not linked through the river network were given a distance of 10,000 km, which forces their correlation to
be zero; 223 of the 595 pairs of stations are connected. This page uses the first outcome, the trend of non-local species (`s1`, positive = increasing). The first rows show the structure:

## Code

1. Load the data frame and the distance matrix. The rows and columns of the matrix are in the order of the stations in the data frame, and they carry the station names.
2. Fit an ordinary random-effects model (`rma`) as the starting point.
3. Fit spatial models with `rma.mv`. The random-effects term is `~ site_station | const`: the stations (inner factor) all belong to one group (`const` is a column of ones), so all
   pairs of stations can be correlated. `struct` picks the shape of the decay and `dist` hands over the distance matrix instead of letting `rma.mv` compute distances from coordinates.
4. Compare four decay shapes with the log-likelihood and AIC.
5. Use `predict` on the exponential model for the average trend, and `profile` to see how well the data determine `tau2` and `rho`.
6. Draw the fitted decay curves and the profile likelihoods.

```python
# Trends in fish communities at 35 river stations, with the correlation between stations decaying with river distance
import numpy as np
import pandas as pd
import metafor as mf

# Mann-Kendall trend statistic for non-local species (s1), its sampling variance (vars1), and the matrix of river distances (km)
x = mf.load_dataset("dat.maire2019")
dat = pd.DataFrame(x["dat"])
dmat = (x["dmat"].to_numpy(dtype=float), list(x["dmat"].index))     # matrix together with its station names

# Ordinary random-effects model: stations are treated as independent
res0 = mf.rma(dat["s1"], dat["vars1"])

# Spatial random effects: correlation between two stations falls with their distance (exponential and Gaussian decay)
kw = dict(random="~ site_station | const", data=dat, dist=[dmat])
res_exp = mf.rma_mv(dat["s1"], dat["vars1"], struct="SPEXP", **kw)
res_gau = mf.rma_mv(dat["s1"], dat["vars1"], struct="SPGAU", **kw)

# Other decay shapes (rational quadratic and spherical)
res_rat = mf.rma_mv(dat["s1"], dat["vars1"], struct="SPRAT", **kw)
res_sph = mf.rma_mv(dat["s1"], dat["vars1"], struct="SPSPH", **kw)

# Average trend with confidence and prediction interval under the exponential model
pr = mf.predict(res_exp)

# Profile likelihood of the variance (tau2) and of the range parameter (rho) of the exponential model
prof = mf.profile(res_exp, plot=False)      # no component named: every variance component is profiled
prof_tau2, prof_rho = prof["parts"]
```

Idioms differ. In Python the distance matrix goes in as a tuple of the matrix and its names, inside a list (`dist=[(matrix, names)]`), and the random-effects term is a string. In R it is `dist = list(dmat)` with a matrix that carries its row names.

## Results

### The data and the distance matrix

| The data and the distance matrix | Python |
|---|---|
| Stations | 35 |
| Sum of all entries of the distance matrix | 7.52353e+06 |
| Pairs of stations connected through the river network | 223 |
| Largest distance among connected pairs (km) | 423 |
| Mean trend statistic s1 | 202.429 |

### Ordinary random-effects model (stations independent)

| Ordinary random-effects model (stations independent) | Python |
|---|---|
| Estimate (mean trend statistic) | 187.581 |
| Standard error | 20.0424 |
| tau2 | 10522.2 |
| I2 (percent) | 83.4089 |
| H2 | 6.02734 |
| QE (34 df) | 191.484 |
| Log-likelihood (REML) | -209.903 |
| AIC | 423.805 |
| BIC | 426.858 |

### Exponential decay (SPEXP)

| Exponential decay (SPEXP) | Python |
|---|---|
| Estimate | 179.838 |
| Standard error | 31.5443 |
| z value | 5.70111 |
| p value | 1.19031e-08 |
| CI lower | 118.012 |
| CI upper | 241.663 |
| tau2 | 9899.55 |
| rho (range parameter, km) | 38.3725 |
| Log-likelihood (REML) | -199.76 |
| AIC | 405.521 |
| BIC | 410.1 |

### Gaussian decay (SPGAU)

| Gaussian decay (SPGAU) | Python |
|---|---|
| Estimate | 183.299 |
| Standard error | 39.648 |
| z value | 4.62316 |
| p value | 3.77931e-06 |
| CI lower | 105.591 |
| CI upper | 261.008 |
| tau2 | 10585.6 |
| rho (range parameter, km) | 128.995 |
| Log-likelihood (REML) | -202.628 |
| AIC | 411.256 |
| BIC | 415.835 |

### Rational quadratic decay (SPRAT)

| Rational quadratic decay (SPRAT) | Python |
|---|---|
| Estimate | 184.174 |
| Standard error | 44.9381 |
| z value | 4.09839 |
| p value | 4.1604e-05 |
| CI lower | 96.0967 |
| CI upper | 272.251 |
| tau2 | 11534.5 |
| rho (range parameter, km) | 130.762 |
| Log-likelihood (REML) | -202.733 |
| AIC | 411.466 |
| BIC | 416.045 |

### Spherical decay (SPSPH)

| Spherical decay (SPSPH) | Python |
|---|---|
| Estimate | 182.604 |
| Standard error | 38.4392 |
| z value | 4.75047 |
| p value | 2.02948e-06 |
| CI lower | 107.265 |
| CI upper | 257.944 |
| tau2 | 11563.6 |
| rho (range parameter, km) | 209.112 |
| Log-likelihood (REML) | -200.448 |
| AIC | 406.895 |
| BIC | 411.474 |

### predict() under the exponential model

| predict() under the exponential model | Python |
|---|---|
| Prediction | 179.838 |
| Standard error | 31.5443 |
| CI lower | 118.012 |
| CI upper | 241.663 |
| Prediction interval lower | -24.7379 |
| Prediction interval upper | 384.413 |

### Profile likelihood (20 grid points per component; values shown are the last grid point, the difference is the largest over the grid)

| Profile likelihood (20 grid points per component; values shown are the last grid point, the difference is the largest over the grid) | Python |
|---|---|
| tau2: value at the maximum | 9899.55 |
| tau2: log-likelihood at the maximum | -199.76 |
| tau2: grid of values | 19799.1 |
| tau2: profile log-likelihood | -200.531 |
| tau2: estimate of the mean at each grid point | 185.26 |
| rho: value at the maximum | 38.3725 |
| rho: log-likelihood at the maximum | -199.76 |
| rho: grid of values | 76.7449 |
| rho: profile log-likelihood | -199.918 |
| rho: estimate of the mean at each grid point | 183.126 |

### Figures

The first figure draws the correlation each model implies between two stations at a given river distance, with the observed distances between connected pairs as ticks along the bottom;
the curves use the `rho` of each fitted model and are written for this page with matplotlib. The second figure is the profile plot of the
restricted log-likelihood for `tau2` and `rho`, with the dotted lines marking the maximum.

![Fitted correlation against river distance, Python](spatial-maire2019_files/fig1_spatial-maire2019_Python.png)

![Profile likelihood of tau2 and rho, Python](spatial-maire2019_files/fig2_spatial-maire2019_Python.png)

## How to read this

Treated as independent, the 35 stations give a mean trend of 187.6 (standard error 20.0). Letting nearby stations be correlated moves the mean to 179.8 and raises its standard error to 31.5, about 1.6 times larger, because the stations carry less independent information than 35 independent estimates would. The prediction interval (-25 to 384) reaches below zero, so a new station could show a falling trend even though the average is clearly positive. With exponential decay and rho = 38.4 km, the random-effect correlation is 0.77 at 10 km, 0.27 at 50 km and 0.07 at 100 km, so it matters only between stations a few tens of kilometres apart. The four shapes give rho between 38 and 209 km but mean trends of only 179.8 to 184.2.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
