# Numbers checked against R: Speeding up model fitting

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Speeding up model fitting</p>
```

This page is for readers who want to see how closely the numbers of [Speeding up model fitting](../../notes/speeding-up-model-fitting.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Speeding up model fitting](../../notes/speeding-up-model-fitting.md)

```{raw} html
<p class="count-line" data-n="25" data-big="1.6e-07" data-bad="0"><strong>Values listed on this page: 25</strong> (Python beside R, in the tables below). Largest difference 1.6e-07; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Speeding up the fitting of a multilevel model: sparse matrices (800 simulated effect sizes, 100 studies)
library(metafor)
dat <- read.csv("sim-speed.csv")          # columns: study, esid, x, yi, vi (simulated, seed 20261130)

# Sampling covariance matrix: known variances, correlation 0.5 between effects from the same study
V <- vcalc(vi, cluster = study, obs = esid, data = dat, rho = 0.5)

# Dense fit and sparse fit of the same model: random intercepts for studies and effect sizes within studies
t_dense  <- system.time(res_dense  <- rma.mv(yi, V, mods = ~ x, random = ~ 1 | study / esid, data = dat))["elapsed"]
t_sparse <- system.time(res_sparse <- rma.mv(yi, V, mods = ~ x, random = ~ 1 | study / esid, data = dat, sparse = TRUE))["elapsed"]

# A cheaper model for comparison: study-level random effect only
t_one <- system.time(res_one <- rma.mv(yi, V, mods = ~ x, random = ~ 1 | study, data = dat))["elapsed"]
res_dense
```

## Python beside R

### Estimates

| Input | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of effect sizes | 800 | 800 | 0 | ok |
| Rows of the sampling covariance matrix | 800 | 800 | 0 | ok |
| Sum of all elements of V | 117.812 | 117.812 | 5.7e-14 | ok |

| Dense fit (two random effects) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.307988 | 0.307988 | 4.6e-12 | ok |
| Slope of x | 0.194011 | 0.194011 | 9.5e-12 | ok |
| Standard error of the intercept | 0.0336992 | 0.0336992 | 3.9e-11 | ok |
| Standard error of the slope | 0.0163433 | 0.0163433 | 8.2e-12 | ok |
| sigma^2, studies | 0.0911568 | 0.0911568 | 2.6e-10 | ok |
| sigma^2, effect sizes within studies | 0.0485973 | 0.0485973 | 3.2e-11 | ok |
| Log-likelihood | -172.808 | -172.808 | 1.7e-13 | ok |
| QE (798 df) | 4336.79 | 4336.79 | 0 | ok |
| QM | 140.921 | 140.921 | 1.6e-07 | ok |

| Sparse fit (sparse = TRUE), same model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.307988 | 0.307988 | 2.2e-12 | ok |
| Slope of x | 0.194011 | 0.194011 | 5.7e-12 | ok |
| Standard error of the intercept | 0.0336992 | 0.0336992 | 2.1e-11 | ok |
| Standard error of the slope | 0.0163433 | 0.0163433 | 1.9e-12 | ok |
| sigma^2, studies | 0.0911568 | 0.0911568 | 1.4e-10 | ok |
| sigma^2, effect sizes within studies | 0.0485973 | 0.0485973 | 1.1e-11 | ok |
| Log-likelihood | -172.808 | -172.808 | 1.7e-13 | ok |
| QM | 140.921 | 140.921 | 4.1e-08 | ok |

| Cheaper model: random effect for studies only | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.285858 | 0.285858 | 2.2e-13 | ok |
| Slope of x | 0.200869 | 0.200869 | 1.2e-12 | ok |
| sigma^2, studies | 0.121033 | 0.121033 | 1.7e-10 | ok |
| Log-likelihood | -892.211 | -892.211 | 1.0e-12 | ok |
| QM | 525.911 | 525.911 | 5.2e-08 | ok |

### Time

| Fit | Python | R |
|---|---|---|
| Dense, two random effects (seconds) | 0.90 | 2.11 |
| Sparse = TRUE, two random effects (seconds) | 0.96 | 0.45 |
| Studies only, dense (seconds) | 0.43 | 0.84 |
| Dense time divided by sparse time | 0.94 | 4.69 |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 25 quantities (the timings are not compared). The largest absolute difference from R in any of them is at most 2.1e-07; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder.
The variance components agree to within about 1e-10 and the test statistic QM to about 2e-7, because R and Python use different numerical optimisers for the variance components.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
