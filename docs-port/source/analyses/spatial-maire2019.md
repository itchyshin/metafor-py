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

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res0)
print(res_exp)
print(res_gau)
for name, fit in (("exponential", res_exp), ("Gaussian", res_gau), ("rational quadratic", res_rat), ("spherical", res_sph)):
    print(name, "logLik", round(float(mf.logLik(fit)), 4), "AIC", round(float(mf.AIC(fit)), 4))
print(pr)
```

What the code prints with those lines added:

```text
Random-Effects Model (k = 35; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 10522.1763 (SE = 3358.8625)
tau (square root of estimated tau^2 value):      102.5777
I^2 (total heterogeneity / total variability):   83.41%
H^2 (total variability / sampling variability):  6.03

Test for Heterogeneity:
Q(df = 34) = 191.4837, p-val < .0001

Model Results:

estimate       se    zval    pval     ci.lb     ci.ub      
187.5809  20.0424  9.3592  <.0001  148.2984  226.8633  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 35; method: REML)

Variance Components:

outer factor: const         (nlvls = 1)
inner term:   ~site_station (nlvls = 35)

               estim     sqrt  fixed 
tau^2      9899.5476  99.4965     no 
rho          38.3725              no 

Test for Heterogeneity:
Q(df = 34) = 191.4837, p-val < .0001

Model Results:

estimate       se    zval    pval     ci.lb     ci.ub      
179.8375  31.5443  5.7011  <.0001  118.0118  241.6632  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 35; method: REML)

Variance Components:

outer factor: const         (nlvls = 1)
inner term:   ~site_station (nlvls = 35)

                estim      sqrt  fixed 
tau^2      10585.5805  102.8863     no 
rho          128.9950               no 

Test for Heterogeneity:
Q(df = 34) = 191.4837, p-val < .0001

Model Results:

estimate       se    zval    pval     ci.lb     ci.ub      
183.2994  39.6480  4.6232  <.0001  105.5907  261.0081  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

exponential logLik -199.7604 AIC 405.5208
Gaussian logLik -202.628 AIC 411.256
rational quadratic logLik -202.7328 AIC 411.4657
spherical logLik -200.4475 AIC 406.895

     pred      se    ci.lb    ci.ub    pi.lb    pi.ub 
 179.8375 31.5443 118.0118 241.6632 -24.7379 384.4130 
```

## Results

### The data and the distance matrix

| The data and the distance matrix | Python |
|---|---|
| Stations | 35 |
| Sum of all entries of the distance matrix | 7.52353e+06 |
| Pairs of stations connected through the river network | 223 |
| Largest distance among connected pairs (km) | 423 |
| Mean trend statistic s1 | 202.429 |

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
