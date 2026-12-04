# Numbers checked against R: Random-effects meta-regression of the BCG vaccine trials

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Random-effects meta-regression of the BCG vaccine trials</p>
```

This page is for readers who want to see how closely the numbers of [Random-effects meta-regression of the BCG vaccine trials](../../analyses/berkey1995.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Random-effects meta-regression of the BCG vaccine trials](../../analyses/berkey1995.md)

```{raw} html
<p class="count-line" data-n="62" data-big="2.6e-13" data-bad="0"><strong>Values listed on this page: 62</strong> (Python beside R, in the tables below). Largest difference 2.6e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Random-effects meta-regression of the BCG vaccine trials with the empirical Bayes estimator
library(metafor)
library(metadat)

# Log risk ratios for the 13 trials
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Intercept-only random-effects model, empirical Bayes estimate of tau^2
res0 <- rma(yi, vi, data = dat, method = "EB")

# Add absolute latitude as a moderator (EB again), and fit the same model with fixed effects
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "EB")
res_fe <- rma(yi, vi, mods = ~ ablat, data = dat, method = "FE")

# Wald-type test of the moderator
an <- anova(res1, btt = 2)

# Predicted risk ratio (back-transformed) at three latitudes
pr <- predict(res1, newmods = c(15, 35, 55), transf = exp)
```

## Python beside R

### Intercept only (EB)

| Intercept only (EB) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept: estimate | -0.714968 | -0.714968 | 2.2e-16 | ok |
| Intercept: standard error | 0.180892 | 0.180892 | 4.4e-16 | ok |
| Intercept: z value | -3.95245 | -3.95245 | 4.4e-16 | ok |
| Intercept: p value | 7.73537e-05 | 7.73537e-05 | 2.6e-19 | ok |
| Intercept: ci lower | -1.06951 | -1.06951 | 4.0e-15 | ok |
| Intercept: ci upper | -0.360426 | -0.360426 | 5.0e-16 | ok |
| tau2 (between-trial variance) | 0.318069 | 0.318069 | 5.6e-17 | ok |
| I2 (percent) | 92.3303 | 92.3303 | 4.3e-14 | ok |
| H2 | 13.0384 | 13.0384 | 2.1e-14 | ok |
| QE (Q for residual heterogeneity) | 152.233 | 152.233 | 2.6e-13 | ok |
| p value of QE | 1.99676e-26 | 1.99676e-26 | 8.0e-41 | ok |

### EB with latitude

| EB with latitude | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept: estimate | 0.221915 | 0.221915 | 1.4e-15 | ok |
| Intercept: standard error | 0.317476 | 0.317476 | 2.8e-16 | ok |
| Intercept: z value | 0.698998 | 0.698998 | 3.1e-15 | ok |
| Intercept: p value | 0.484553 | 0.484553 | 1.7e-15 | ok |
| Intercept: ci lower | -0.400326 | -0.400326 | 1.0e-15 | ok |
| Intercept: ci upper | 0.844156 | 0.844156 | 7.8e-16 | ok |
| Latitude: estimate | -0.0285645 | -0.0285645 | 4.9e-17 | ok |
| Latitude: standard error | 0.00907025 | 0.00907025 | 8.7e-18 | ok |
| Latitude: z value | -3.14925 | -3.14925 | 2.7e-15 | ok |
| Latitude: p value | 0.00163688 | 0.00163688 | ≤ 3.1e-17 | ok |
| Latitude: ci lower | -0.0463419 | -0.0463419 | 2.1e-17 | ok |
| Latitude: ci upper | -0.0107872 | -0.0107872 | 7.5e-17 | ok |
| tau2 (between-trial variance) | 0.142134 | 0.142134 | 1.1e-16 | ok |
| I2 (percent) | 80.1116 | 80.1116 | 1.4e-14 | ok |
| H2 | 5.02804 | 5.02804 | 3.6e-15 | ok |
| QE (Q for residual heterogeneity) | 30.7331 | 30.7331 | 1.7e-13 | ok |
| p value of QE | 0.00121429 | 0.00121429 | 5.1e-17 | ok |
| QM (test of the moderator) | 9.9178 | 9.9178 | 2.3e-14 | ok |
| p value of QM | 0.00163688 | 0.00163688 | 2.1e-17 | ok |
| R2 (percent) | 55.3133 | 55.3133 | 4.3e-14 | ok |

### Fixed effects with latitude

| Fixed effects with latitude | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept: estimate | 0.343565 | 0.343565 | 1.1e-16 | ok |
| Intercept: standard error | 0.0810488 | 0.0810488 | 2.8e-17 | ok |
| Intercept: z value | 4.23899 | 4.23899 | 8.9e-16 | ok |
| Intercept: p value | 2.24532e-05 | 2.24532e-05 | 6.1e-20 | ok |
| Intercept: ci lower | 0.184712 | 0.184712 | 5.0e-16 | ok |
| Intercept: ci upper | 0.502417 | 0.502417 | 2.2e-16 | ok |
| Latitude: estimate | -0.0292369 | -0.0292369 | 5.6e-17 | ok |
| Latitude: standard error | 0.00265243 | 0.00265243 | 3.5e-18 | ok |
| Latitude: z value | -11.0227 | -11.0227 | 2.5e-14 | ok |
| Latitude: p value | 2.97014e-28 | 2.97014e-28 | 1.6e-41 | ok |
| Latitude: ci lower | -0.0344356 | -0.0344356 | 1.4e-17 | ok |
| Latitude: ci upper | -0.0240383 | -0.0240383 | 2.4e-17 | ok |
| QE (Q for residual heterogeneity) | 30.7331 | 30.7331 | 1.7e-13 | ok |
| QM (test of the moderator) | 121.5 | 121.5 | 5.7e-14 | ok |
| p value of QM | 2.97014e-28 | 2.97014e-28 | 2.9e-41 | ok |

### anova() of the latitude coefficient

| anova() of the latitude coefficient | Python | R | Python minus R | Check |
|---|---|---|---|---|
| QM | 9.9178 | 9.9178 | 2.3e-14 | ok |
| p value | 0.00163688 | 0.00163688 | 2.1e-17 | ok |

### Predicted risk ratio

| Predicted risk ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Latitude 15: prediction | 0.813384 | 0.813384 | 2.2e-16 | ok |
| Latitude 15: CI lower | 0.547437 | 0.547437 | 2.2e-16 | ok |
| Latitude 15: CI upper | 1.20853 | 1.20853 | 2.2e-15 | ok |
| Latitude 15: prediction interval lower | 0.351736 | 0.351736 | 1.7e-16 | ok |
| Latitude 15: prediction interval upper | 1.88094 | 1.88094 | 4.0e-15 | ok |
| Latitude 35: prediction | 0.459396 | 0.459396 | 4.4e-16 | ok |
| Latitude 35: CI lower | 0.35207 | 0.35207 | 0 | ok |
| Latitude 35: CI upper | 0.59944 | 0.59944 | 5.6e-16 | ok |
| Latitude 35: prediction interval lower | 0.209462 | 0.209462 | 1.1e-16 | ok |
| Latitude 35: prediction interval upper | 1.00755 | 1.00755 | 8.9e-16 | ok |
| Latitude 55: prediction | 0.259465 | 0.259465 | 5.0e-16 | ok |
| Latitude 55: CI lower | 0.159354 | 0.159354 | 7.2e-16 | ok |
| Latitude 55: CI upper | 0.422468 | 0.422468 | 2.8e-16 | ok |
| Latitude 55: prediction interval lower | 0.107059 | 0.107059 | 3.5e-16 | ok |
| Latitude 55: prediction interval upper | 0.628831 | 0.628831 | 1.1e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Regression of the log risk ratio on absolute latitude, R](../../analyses/berkey1995_files/fig_berkey1995_R.png)

## Summary of the check

*About the counts.* The tables on this page list 62 values. The text below may count saved quantities that are not all listed in a table (it names 63), so its numbers can differ from the 62 listed here.

The tables above set the R value beside the Python value for 63 quantities. The largest absolute difference from R in any of them is 2.6e-13;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`. The EB estimate of tau2 is a closed-form iteration (not a general numerical optimiser), which is why Python and R agree this closely.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
