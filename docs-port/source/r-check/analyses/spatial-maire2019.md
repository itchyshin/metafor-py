# Numbers checked against R: Spatially correlated effects: distance-based structures

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Spatially correlated effects: distance-based structures</p>
```

This page is for readers who want to see how closely the numbers of [Spatially correlated effects: distance-based structures](../../analyses/spatial-maire2019.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Spatially correlated effects: distance-based structures](../../analyses/spatial-maire2019.md)

```{raw} html
<p class="count-line" data-n="70" data-big="4.0e-09" data-bad="0"><strong>Values listed on this page: 70</strong> (Python beside R, in the tables below). Largest difference 4.0e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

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

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Fitted correlation against river distance, R](../../analyses/spatial-maire2019_files/fig1_spatial-maire2019_R.png)

![Profile likelihood of tau2 and rho, R](../../analyses/spatial-maire2019_files/fig2_spatial-maire2019_R.png)

## Summary of the check

*About the counts.* The tables on this page list 70 values. The text below may count saved quantities that are not all listed in a table (it names 74), so its numbers can differ from the 70 listed here.

The tables above set the R value beside the Python value for 74 quantities. The largest difference from R in any of them, measured as |a - b| / max(1, |a|) (so that tau2, which is of the order of 10 000, is judged on a relative scale), is 4.0e-09;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. The profile grids, which are laid out from the fitted values and refitted at each point, agree as closely as the fits themselves. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
