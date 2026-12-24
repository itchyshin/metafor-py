# Spatially correlated effects: distance-based structures

## Description

Sometimes the effects in a meta-analysis are not independent because they come from places that are close to each other: two sampling stations on the same river
share their environment, so their true effects are alike, and the closer they are the more alike. A spatial random-effects structure puts this into the model:
the correlation between the random effects of two stations is a decreasing function of the distance between them, controlled by a range parameter (called `rho`
in `rma.mv`), next to the usual variance (`tau2`). This page fits such models to trends in fish communities along French rivers and asks what changes compared
with treating the stations as independent.

The data are the `dat.maire2019` data set of the metadat package (the Python data package holds the same two tables). It has one row for each of 35
sampling stations at 11 sites, with Mann-Kendall trend statistics for three groups of species and their sampling variances (corrected for autocorrelation over time), and a
second table, a 35 x 35 matrix of river distances in kilometres. Stations not linked through the river network were given a distance of 10,000 km, which forces their correlation to
be zero; 223 of the 595 pairs of stations are connected. This page uses the first outcome, the trend of non-local species (`s1`, positive = increasing). The first rows show the structure:

| site | station | site_station | s1 | vars1 | s2 | vars2 | s3 | vars3 |
|---|---|---|---|---|---|---|---|---|
| site1 | sta1 | site1_sta1 | 168 | 3502.7 | 9 | 2301 | -109 | 2301 |
| site1 | sta2 | site1_sta2 | 123 | 2301 | -9 | 2301 | -71 | 1603.5 |

Versions: R metafor 5.3-4, Python metafor.

## Steps

1. Load the data frame and the distance matrix. The rows and columns of the matrix are in the order of the stations in the data frame, and they carry the station names.
2. Fit an ordinary random-effects model (`rma`) as the starting point.
3. Fit spatial models with `rma.mv`. The random-effects term is `~ site_station | const`: the stations (inner factor) all belong to one group (`const` is a column of ones), so all
   pairs of stations can be correlated. `struct` picks the shape of the decay and `dist` hands over the distance matrix instead of letting `rma.mv` compute distances from coordinates.
4. Compare four decay shapes with the log-likelihood and AIC.
5. Use `predict` on the exponential model for the average trend, and `profile` to see how well the data determine `tau2` and `rho`.
6. Draw the fitted decay curves and the profile likelihoods.

### Python

```python
# Trends in fish communities at 35 river stations, with the correlation between stations decaying with river distance
import numpy as np
import pandas as pd
import metadat
import metafor as mf

# Mann-Kendall trend statistic for non-local species (s1), its sampling variance (vars1), and the matrix of river distances (km)
x = metadat.load("dat.maire2019")
dat = pd.DataFrame(x["dat"])
dmat = (np.asarray(x["dmat"]["values"], dtype=float), x["dmat"]["row_names"])     # matrix together with its station names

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

### R

```r
# Trends in fish communities at 35 river stations, with the correlation between stations decaying with river distance
library(metafor)
library(metadat)

# Mann-Kendall trend statistic for non-local species (s1), its sampling variance (vars1), and the matrix of river distances (km)
dat <- dat.maire2019$dat
dmat <- dat.maire2019$dmat

# Ordinary random-effects model: stations are treated as independent
res0 <- rma(s1, vars1, data = dat)

# Spatial random effects: correlation between two stations falls with their distance (exponential and Gaussian decay)
res_exp <- rma.mv(s1, vars1, random = ~ site_station | const, struct = "SPEXP", data = dat, dist = list(dmat))
res_gau <- rma.mv(s1, vars1, random = ~ site_station | const, struct = "SPGAU", data = dat, dist = list(dmat))

# Other decay shapes (rational quadratic and spherical)
res_rat <- rma.mv(s1, vars1, random = ~ site_station | const, struct = "SPRAT", data = dat, dist = list(dmat))
res_sph <- rma.mv(s1, vars1, random = ~ site_station | const, struct = "SPSPH", data = dat, dist = list(dmat))

# Average trend with confidence and prediction interval under the exponential model
pr <- predict(res_exp)

# Profile likelihood of the variance (tau2) and of the range parameter (rho) of the exponential model
prof <- profile(res_exp, plot = FALSE)      # no component named: every variance component is profiled
prof_tau2 <- prof[[1]]
prof_rho <- prof[[2]]
```

The scripts that produced the saved results (`spatial-maire2019.R`, `.py`, `.jl`) run these snippets and additionally write the numbers to `results_*.json`; the `probe_*`
scripts run the extra checks in the section on what is not yet available.

Idioms differ. In Python the distance matrix goes in as a tuple of the matrix and its names, inside a list (`dist=[(matrix, names)]`), and the random-effects term is a string. In R it is
`dist = list(dmat)` with a matrix that carries its row names. `profile` with no component named profiles every variance component and
returns the pieces as a list in R (`prof[[1]]`) and as `prof["parts"]` in Python.

## Results

The summary shows R 5.3-4 values. The tables after it set R and Python side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Ordinary random-effects model: mean trend (standard error) | 187.58 (20.04) |
| Ordinary model: tau2, I2 | 10522, 83.4 percent |
| Exponential spatial model: mean trend (standard error) | 179.84 (31.54) |
| Exponential model: tau2, rho (km) | 9900, 38.37 |
| 95% confidence interval and prediction interval of the mean trend | 118.0 to 241.7; -24.7 to 384.4 |
| Log-likelihood: ordinary, exponential, Gaussian, rational quadratic, spherical | -209.90, -199.76, -202.63, -202.73, -200.45 |
| AIC: ordinary, exponential, Gaussian, rational quadratic, spherical | 423.81, 405.52, 411.26, 411.47, 406.90 |
| Profile-likelihood 95% interval of tau2 and of rho (exponential model) | 4659 to 40317; 9.4 to 383.7 |

### The data and the distance matrix

| The data and the distance matrix | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Stations | 35 | 35 | 0 | ok |
| Sum of all entries of the distance matrix | 7.52353e+06 | 7.52353e+06 | 0 | ok |
| Pairs of stations connected through the river network | 223 | 223 | 0 | ok |
| Largest distance among connected pairs (km) | 423 | 423 | 0 | ok |
| Mean trend statistic s1 | 202.429 | 202.429 | 2.1e-15 | ok |

### Ordinary random-effects model (stations independent)

| Ordinary random-effects model (stations independent) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Estimate (mean trend statistic) | 187.581 | 187.581 | 2.9e-15 | ok |
| Standard error | 20.0424 | 20.0424 | 2.1e-15 | ok |
| tau2 | 10522.2 | 10522.2 | 2.8e-15 | ok |
| I2 (percent) | 83.4089 | 83.4089 | 1.7e-16 | ok |
| H2 | 6.02734 | 6.02734 | 8.8e-16 | ok |
| QE (34 df) | 191.484 | 191.484 | 1.5e-16 | ok |
| Log-likelihood (REML) | -209.903 | -209.903 | 1.8e-15 | ok |
| AIC | 423.805 | 423.805 | 6.7e-16 | ok |
| BIC | 426.858 | 426.858 | 9.3e-16 | ok |

### Exponential decay (SPEXP)

| Exponential decay (SPEXP) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Estimate | 179.838 | 179.838 | 1.1e-11 | ok |
| Standard error | 31.5443 | 31.5443 | 2.6e-10 | ok |
| z value | 5.70111 | 5.70111 | 2.5e-10 | ok |
| p value | 1.19031e-08 | 1.19031e-08 | 9.8e-17 | ok |
| CI lower | 118.012 | 118.012 | 1.2e-10 | ok |
| CI upper | 241.663 | 241.663 | 7.4e-11 | ok |
| tau2 | 9899.55 | 9899.55 | 5.9e-10 | ok |
| rho (range parameter, km) | 38.3725 | 38.3725 | 4.4e-11 | ok |
| Log-likelihood (REML) | -199.76 | -199.76 | 4.3e-16 | ok |
| AIC | 405.521 | 405.521 | 4.2e-16 | ok |
| BIC | 410.1 | 410.1 | 8.3e-16 | ok |

### Gaussian decay (SPGAU)

| Gaussian decay (SPGAU) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Estimate | 183.299 | 183.299 | 1.5e-12 | ok |
| Standard error | 39.648 | 39.648 | 1.9e-10 | ok |
| z value | 4.62316 | 4.62316 | 1.9e-10 | ok |
| p value | 3.77931e-06 | 3.77931e-06 | 1.6e-14 | ok |
| CI lower | 105.591 | 105.591 | 1.4e-10 | ok |
| CI upper | 261.008 | 261.008 | 5.7e-11 | ok |
| tau2 | 10585.6 | 10585.6 | 4.0e-10 | ok |
| rho (range parameter, km) | 128.995 | 128.995 | 3.8e-11 | ok |
| Log-likelihood (REML) | -202.628 | -202.628 | 4.2e-16 | ok |
| AIC | 411.256 | 411.256 | 4.1e-16 | ok |
| BIC | 415.835 | 415.835 | 6.8e-16 | ok |

### Rational quadratic decay (SPRAT)

| Rational quadratic decay (SPRAT) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Estimate | 184.174 | 184.174 | 1.5e-11 | ok |
| Standard error | 44.9381 | 44.9381 | 2.3e-09 | ok |
| z value | 4.09839 | 4.09839 | 2.3e-09 | ok |
| p value | 4.1604e-05 | 4.1604e-05 | 1.7e-12 | ok |
| CI lower | 96.0967 | 96.0967 | 2.1e-09 | ok |
| CI upper | 272.251 | 272.251 | 7.5e-10 | ok |
| tau2 | 11534.5 | 11534.5 | 4.0e-09 | ok |
| rho (range parameter, km) | 130.762 | 130.762 | 2.6e-09 | ok |
| Log-likelihood (REML) | -202.733 | -202.733 | 4.2e-16 | ok |
| AIC | 411.466 | 411.466 | 4.1e-16 | ok |
| BIC | 416.045 | 416.045 | 8.2e-16 | ok |

### Spherical decay (SPSPH)

| Spherical decay (SPSPH) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Estimate | 182.604 | 182.604 | 1.4e-12 | ok |
| Standard error | 38.4392 | 38.4392 | 2.7e-11 | ok |
| z value | 4.75047 | 4.75047 | 2.9e-11 | ok |
| p value | 2.02948e-06 | 2.02948e-06 | 1.4e-15 | ok |
| CI lower | 107.265 | 107.265 | 2.2e-11 | ok |
| CI upper | 257.944 | 257.944 | 7.1e-12 | ok |
| tau2 | 11563.6 | 11563.6 | 7.6e-11 | ok |
| rho (range parameter, km) | 209.112 | 209.112 | 3.7e-11 | ok |
| Log-likelihood (REML) | -200.448 | -200.448 | 1.4e-16 | ok |
| AIC | 406.895 | 406.895 | 1.4e-16 | ok |
| BIC | 411.474 | 411.474 | 1.1e-15 | ok |

### predict() under the exponential model

| predict() under the exponential model | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| Prediction | 179.838 | 179.838 | 1.1e-11 | ok |
| Standard error | 31.5443 | 31.5443 | 2.6e-10 | ok |
| CI lower | 118.012 | 118.012 | 1.2e-10 | ok |
| CI upper | 241.663 | 241.663 | 7.4e-11 | ok |
| Prediction interval lower | -24.7379 | -24.7379 | 2.3e-09 | ok |
| Prediction interval upper | 384.413 | 384.413 | 1.6e-10 | ok |

### Profile likelihood (20 grid points per component; values shown are the last grid point, the difference is the largest over the grid)

| Profile likelihood (20 grid points per component; values shown are the last grid point, the difference is the largest over the grid) | Python | R | Python minus R, relative | Check |
|---|---|---|---|---|
| tau2: value at the maximum | 9899.55 | 9899.55 | 5.9e-10 | ok |
| tau2: log-likelihood at the maximum | -199.76 | -199.76 | 4.3e-16 | ok |
| tau2: grid of values | 19799.1 | 19799.1 | 5.9e-10 | ok |
| tau2: profile log-likelihood | -200.531 | -200.531 | ≤ 1.5e-11 | ok |
| tau2: estimate of the mean at each grid point | 185.26 | 185.26 | ≤ 2.9e-09 | ok |
| rho: value at the maximum | 38.3725 | 38.3725 | 4.4e-11 | ok |
| rho: log-likelihood at the maximum | -199.76 | -199.76 | 4.3e-16 | ok |
| rho: grid of values | 76.7449 | 76.7449 | 4.4e-11 | ok |
| rho: profile log-likelihood | -199.918 | -199.918 | ≤ 5.4e-13 | ok |
| rho: estimate of the mean at each grid point | 183.126 | 183.126 | ≤ 1.2e-10 | ok |

### Figures

The first figure draws the correlation each model implies between two stations at a given river distance, with the observed distances between connected pairs as ticks along the bottom;
the curves use the `rho` of each fitted model and are written for this page with base graphics (R) and matplotlib (Python). The second figure is each package's own profile plot of the
restricted log-likelihood for `tau2` and `rho`, with the dotted lines marking the maximum.

**Python**

![Fitted correlation against river distance, Python](fig1_spatial-maire2019_Python.png)

**R**

![Fitted correlation against river distance, R](fig1_spatial-maire2019_R.png)

**Python**

![Profile likelihood of tau2 and rho, Python](fig2_spatial-maire2019_Python.png)

**R**

![Profile likelihood of tau2 and rho, R](fig2_spatial-maire2019_R.png)

## Compared with R

The tables above set the R value beside the Python value for 74 quantities. The largest difference from R in any of them, measured as |a - b| / max(1, |a|) (so that tau2, which is of the order of 10 000, is judged on a relative scale), is 4.0e-09;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. The profile grids, which are laid out from the fitted values and refitted at each point, agree as closely as the fits themselves. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

## How to read it

- **What the stations share.** Treated as independent, the stations give a mean trend of 187.6 (standard error 20.0). Letting nearby stations be correlated moves the mean to 179.8 and raises its standard error to 31.5, about 1.6 times larger: the stations carry less independent
  information than 35 independent estimates would, so the honest interval is wider. The prediction interval (-25 to 384) reaches below zero, so a new station could show a falling trend even though the average is clearly positive.
- **How far the correlation reaches.** With exponential decay and rho = 38.4 km, two stations 10 km apart have a random-effect correlation of 0.77, at 50 km it is 0.27 and at 100 km 0.07. The correlation is therefore appreciable only between stations a few tens of kilometres apart, a small part of the range of connected distances (up to 423 km).
- **The decay shape matters for the range parameter, less for the mean.** The four shapes give rho between 38 and 209 km, because each function falls off differently (the figure), and mean trends between 179.8 and 184.2. Do not compare rho across shapes as if it were one quantity.
  The exponential model has the highest log-likelihood (-199.76) and the lowest AIC (405.52); the spherical model is next (406.90), and all spatial models beat the ordinary model (AIC 423.81), by 10 or more points.
- **How well is rho determined?** The profile intervals are wide: rho from 9 to 384 km and tau2 from 4659 to 40317. The upper limit of rho sits at the end of the range that `confint` searched, which R marks with a ">" sign, so the data cannot rule out much longer ranges.
  The profile plots show the same: a sharp rise on the left and a very flat tail on the right. Thirty-five stations are little information about a range parameter.
- **Not yet available.** Tested in Python and R; the table below shows what ran. Everything the main analysis uses runs in R and Python and agrees. The gaps are these.
  (1) `dist = "gcd"` (great-circle distance from longitude and latitude) runs in R. It raised a not-implemented error in Python when this page was written; it has been added since (a test call with made-up coordinates ran; the results have not been compared with R by a second person). Euclidean distances computed from coordinate columns run in both (table below), and a distance matrix you compute yourself works everywhere.
  (2) In Python `plot_profile` did not take the axis label and title from the profile object when this page was written (it wrote tau2 on every panel, also for rho); the figure code passes `xlab` and `main` to fix the label. Later versions take titles and labels from the profile object and equal R's on 19 components (second check, 1 December), so the extra arguments are no longer needed.
  (3) `struct = "SPLIN"` stops with a convergence error in both R and Python on these data, so it is not a gap in the package; it is why the page compares four shapes and not five.

| Check | Python | R |
|---|---|---|
| `dist = "gcd"` (great-circle distances from longitude and latitude; made-up coordinates, only to see whether the option runs; the result is from the run for this page, and Python has added the option since) | raises an error | runs |
| `dist = "euclidean"` computed from two coordinate columns (the same fixed made-up coordinates in R and Python) | runs | runs |
| User distance matrix with the station names as the inner (grouping) term and matrix names matched to it | runs | runs |
| User distance matrix with a numeric station number as the inner term | not needed | not needed |
| `struct = "SPLIN"` on these data | raises an error (no convergence) | raises an error (no convergence) |
| `confint()` of the exponential model: profile intervals for tau2 and rho | runs, agrees with R to 5.9e-10 | runs |
| `profile()` of the exponential model without a `refit` argument | runs | runs |

This page follows the Maire et al. (2019) fish-community trend data in metadat. The code, text and figures on this page were written for this project.
