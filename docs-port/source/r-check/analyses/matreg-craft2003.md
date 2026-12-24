# Numbers checked against R: Regression from pooled correlation matrices

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Regression from pooled correlation matrices</p>
```

This page is for readers who want to see how closely the numbers of [Regression from pooled correlation matrices](../../analyses/matreg-craft2003.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Regression from pooled correlation matrices](../../analyses/matreg-craft2003.md)

```{raw} html
<p class="count-line" data-n="164" data-big="1.5e-06" data-bad="1"><strong>Values listed on this page: 164</strong> (Python beside R, in the tables below). Largest difference 1.5e-06; 1 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Pooling correlations from 10 studies, then regressing performance on anxiety and confidence
library(metafor)
library(metadat)

# Correlations among cognitive anxiety, somatic anxiety, self-confidence and performance (acog, asom, conf, perf)
# rcalc() turns the correlations of each study into a data set and a covariance matrix V of the dependent correlations
tmp <- rcalc(ri ~ var1 + var2 | study, ni = ni, data = dat.craft2003)
dat <- tmp$dat
V <- tmp$V

# Pool the six correlation types: random effects, one tau^2 per correlation type
res <- rma.mv(yi, V, mods = ~ 0 + var1.var2, random = ~ var1.var2 | study, struct = "DIAG", data = dat)

# Same, with fixed effects only
res_fe <- rma.mv(yi, V, mods = ~ 0 + var1.var2, data = dat, method = "FE")

# Pooled correlations as a 4 x 4 matrix (lower triangle filled column by column)
R <- vec2mat(coef(res))
rownames(R) <- colnames(R) <- c("acog", "asom", "conf", "perf")

# Standardized regression of performance on the three predictors; V carries the uncertainty of the pooled correlations
mr <- matreg(y = "perf", x = c("acog", "asom", "conf"), R = R, V = vcov(res))

# The same regression treating R as if it came from one sample of 1000 subjects (ignores the meta-analysis)
mr_n <- matreg(y = "perf", x = c("acog", "asom", "conf"), R = R, n = 1000)

# Fisher z route: pool z-transformed correlations, then let matreg() convert back (ztor = TRUE)
tmpz <- rcalc(ri ~ var1 + var2 | study, ni = ni, data = dat.craft2003, rtoz = TRUE)
resz <- rma.mv(yi, tmpz$V, mods = ~ 0 + var1.var2, random = ~ var1.var2 | study, struct = "DIAG", data = tmpz$dat)
Rz <- vec2mat(coef(resz)); rownames(Rz) <- colnames(Rz) <- c("acog", "asom", "conf", "perf")
mrz <- matreg(y = "perf", x = c("acog", "asom", "conf"), R = Rz, V = vcov(resz), ztor = TRUE)
```

## Python beside R

### rcalc(): the data set and the covariance matrix V

| rcalc(): the data set and the covariance matrix V | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Rows (6 correlations per study, 10 studies) | 60 | 60 | 0 | ok |
| Correlations missing | 6 | 6 | 0 | ok |
| Sum of all non-missing elements of V | 0.845683 | 0.845683 | 1.2e-15 | ok |
| Sum of the diagonal of V (non-missing) | 1.02889 | 1.02889 | 3.8e-15 | ok |

### Pooled correlations: random effects (REML, DIAG)

| Pooled correlations: random effects (REML, DIAG) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog - asom: estimate | 0.53524 | 0.53524 | 1.8e-12 | ok |
| acog - asom: standard error | 0.028777 | 0.028777 | 1.5e-13 | ok |
| acog - asom: CI lower | 0.478838 | 0.478838 | 1.5e-12 | ok |
| acog - asom: CI upper | 0.591642 | 0.591642 | 2.1e-12 | ok |
| acog - asom: tau2 | 1.88892e-11 | 1.88892e-11 | 5.6e-18 | ok |
| acog - conf: estimate | -0.456417 | -0.456417 | 2.0e-12 | ok |
| acog - conf: standard error | 0.0462447 | 0.0462447 | 2.1e-13 | ok |
| acog - conf: CI lower | -0.547055 | -0.547055 | 1.6e-12 | ok |
| acog - conf: CI upper | -0.365779 | -0.365779 | 2.4e-12 | ok |
| acog - conf: tau2 | 0.00762699 | 0.00762699 | 1.7e-13 | ok |
| acog - perf: estimate | -0.0868338 | -0.0868338 | 4.3e-13 | ok |
| acog - perf: standard error | 0.129401 | 0.129401 | 8.5e-12 | ok |
| acog - perf: CI lower | -0.340454 | -0.340454 | 1.6e-11 | ok |
| acog - perf: CI upper | 0.166787 | 0.166787 | 1.7e-11 | ok |
| acog - perf: tau2 | 0.133606 | 0.133606 | 2.0e-11 | ok |
| asom - conf: estimate | -0.463482 | -0.463482 | 1.3e-12 | ok |
| asom - conf: standard error | 0.0516201 | 0.0516201 | 7.3e-12 | ok |
| asom - conf: CI lower | -0.564656 | -0.564656 | 1.6e-11 | ok |
| asom - conf: CI upper | -0.362308 | -0.362308 | 1.3e-11 | ok |
| asom - conf: tau2 | 0.0113129 | 0.0113129 | 5.6e-12 | ok |
| asom - perf: estimate | -0.155832 | -0.155832 | 3.5e-12 | ok |
| asom - perf: standard error | 0.0875272 | 0.0875272 | 1.8e-11 | ok |
| asom - perf: CI lower | -0.327383 | -0.327383 | 3.2e-11 | ok |
| asom - perf: CI upper | 0.0157176 | 0.0157176 | 3.9e-11 | ok |
| asom - perf: tau2 | 0.051573 | 0.051573 | 2.7e-11 | ok |
| conf - perf: estimate | 0.318445 | 0.318445 | 7.8e-12 | ok |
| conf - perf: standard error | 0.0845613 | 0.0845613 | 1.2e-11 | ok |
| conf - perf: CI lower | 0.152708 | 0.152708 | 3.0e-11 | ok |
| conf - perf: CI upper | 0.484182 | 0.484182 | 1.5e-11 | ok |
| conf - perf: tau2 | 0.0425759 | 0.0425759 | 1.5e-11 | ok |
| QE (residual heterogeneity, 45 df) | 334.836 | 334.836 | 2.3e-13 | ok |
| QM (test of the six correlations) | 412.071 | 412.071 | 3.6e-09 | ok |
| Log-likelihood | 10.3645 | 10.3645 | 1.8e-15 | ok |
| AIC | 3.27104 | 3.27104 | 1.6e-14 | ok |
| k (rows used) | 51 | 51 | 0 | ok |

### Pooled correlations: fixed effects

| Pooled correlations: fixed effects | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog - asom: estimate | 0.560237 | 0.560237 | 2.2e-16 | ok |
| acog - asom: standard error | 0.0256662 | 0.0256662 | 4.2e-17 | ok |
| acog - conf: estimate | -0.499052 | -0.499052 | 2.8e-16 | ok |
| acog - conf: standard error | 0.0288651 | 0.0288651 | 5.2e-17 | ok |
| acog - perf: estimate | -0.250795 | -0.250795 | 0 | ok |
| acog - perf: standard error | 0.0309173 | 0.0309173 | 2.1e-17 | ok |
| asom - conf: estimate | -0.506743 | -0.506743 | 0 | ok |
| asom - conf: standard error | 0.0303435 | 0.0303435 | 2.8e-17 | ok |
| asom - perf: estimate | -0.350653 | -0.350653 | 6.7e-16 | ok |
| asom - perf: standard error | 0.0323639 | 0.0323639 | 2.1e-17 | ok |
| conf - perf: estimate | 0.616821 | 0.616821 | 5.6e-16 | ok |
| conf - perf: standard error | 0.0266617 | 0.0266617 | 1.4e-17 | ok |
| Log-likelihood | -95.2676 | -95.2676 | 1.4e-14 | ok |

### The pooled 4 x 4 correlation matrix (16 elements)

| The pooled 4 x 4 correlation matrix (16 elements) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| R[acog, acog] | 1 | 1 | 0 | ok |
| R[asom, acog] | 0.53524 | 0.53524 | 1.8e-12 | ok |
| R[conf, acog] | -0.456417 | -0.456417 | 2.0e-12 | ok |
| R[perf, acog] | -0.0868338 | -0.0868338 | 4.3e-13 | ok |
| R[acog, asom] | 0.53524 | 0.53524 | 1.8e-12 | ok |
| R[asom, asom] | 1 | 1 | 0 | ok |
| R[conf, asom] | -0.463482 | -0.463482 | 1.3e-12 | ok |
| R[perf, asom] | -0.155832 | -0.155832 | 3.5e-12 | ok |
| R[acog, conf] | -0.456417 | -0.456417 | 2.0e-12 | ok |
| R[asom, conf] | -0.463482 | -0.463482 | 1.3e-12 | ok |
| R[conf, conf] | 1 | 1 | 0 | ok |
| R[perf, conf] | 0.318445 | 0.318445 | 7.8e-12 | ok |
| R[acog, perf] | -0.0868338 | -0.0868338 | 4.3e-13 | ok |
| R[asom, perf] | -0.155832 | -0.155832 | 3.5e-12 | ok |
| R[conf, perf] | 0.318445 | 0.318445 | 7.8e-12 | ok |
| R[perf, perf] | 1 | 1 | 0 | ok |

### matreg() with V from the meta-analysis

| matreg() with V from the meta-analysis | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog: coefficient | 0.0940492 | 0.0940492 | 4.9e-13 | ok |
| acog: standard error | 0.202472 | 0.202472 | 1.5e-11 | ok |
| acog: test statistic | 0.464504 | 0.464504 | 3.2e-11 | ok |
| acog: p value | 0.642286 | 0.642286 | 2.3e-11 | ok |
| acog: CI lower | -0.302789 | -0.302789 | 2.9e-11 | ok |
| acog: CI upper | 0.490888 | 0.490888 | 3.0e-11 | ok |
| asom: coefficient | -0.0492655 | -0.0492655 | 9.0e-12 | ok |
| asom: standard error | 0.155077 | 0.155077 | 2.7e-11 | ok |
| asom: test statistic | -0.317684 | -0.317684 | 1.1e-10 | ok |
| asom: p value | 0.750725 | 0.750725 | 8.6e-11 | ok |
| asom: CI lower | -0.353211 | -0.353211 | 4.4e-11 | ok |
| asom: CI upper | 0.25468 | 0.25468 | 6.2e-11 | ok |
| conf: coefficient | 0.338537 | 0.338537 | 1.2e-11 | ok |
| conf: standard error | 0.128347 | 0.128347 | 1.1e-11 | ok |
| conf: test statistic | 2.63767 | 2.63767 | 3.2e-10 | ok |
| conf: p value | 0.00834789 | 0.00834789 | 7.8e-12 | ok |
| conf: CI lower | 0.0869811 | 0.0869811 | 3.3e-11 | ok |
| conf: CI upper | 0.590093 | 0.590093 | 9.5e-12 | ok |
| R2 | 0.107316 | 0.107316 | 4.9e-12 | ok |
| QM (3 df) | 16.3067 | 16.3067 | 3.2e-09 | ok |
| p value of QM | 0.000981049 | 0.000981049 | 1.5e-12 | ok |
| vcov of the coefficients [acog, acog] | 0.040995 | 0.040995 | 6.1e-12 | ok |
| vcov of the coefficients [acog, asom] | -0.0205635 | -0.0205635 | 5.7e-12 | ok |
| vcov of the coefficients [acog, conf] | 0.0114381 | 0.0114381 | 7.6e-13 | ok |
| vcov of the coefficients [asom, asom] | 0.0240489 | 0.0240489 | 8.4e-12 | ok |
| vcov of the coefficients [asom, conf] | 0.00418023 | 0.00418023 | 5.2e-13 | ok |
| vcov of the coefficients [conf, conf] | 0.016473 | 0.016473 | 2.8e-12 | ok |

### matreg() treating R as one sample (n = 1000)

| matreg() treating R as one sample (n = 1000) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog: coefficient | 0.0940492 | 0.0940492 | 4.9e-13 | ok |
| acog: standard error | 0.0368817 | 0.0368817 | 9.6e-14 | ok |
| acog: test statistic | 2.55003 | 2.55003 | 2.0e-11 | ok |
| acog: p value | 0.0109201 | 0.0109201 | 6.2e-13 | ok |
| acog: CI lower | 0.0216746 | 0.0216746 | 6.8e-13 | ok |
| acog: CI upper | 0.166424 | 0.166424 | 3.0e-13 | ok |
| asom: coefficient | -0.0492655 | -0.0492655 | 9.0e-12 | ok |
| asom: standard error | 0.037034 | 0.037034 | 2.6e-14 | ok |
| asom: test statistic | -1.33028 | -1.33028 | 2.4e-10 | ok |
| asom: p value | 0.183731 | 0.183731 | 8.0e-11 | ok |
| asom: CI lower | -0.121939 | -0.121939 | 9.1e-12 | ok |
| asom: CI upper | 0.023408 | 0.023408 | 9.0e-12 | ok |
| conf: coefficient | 0.338537 | 0.338537 | 1.2e-11 | ok |
| conf: standard error | 0.0351582 | 0.0351582 | 1.1e-13 | ok |
| conf: test statistic | 9.62896 | 9.62896 | 3.7e-10 | ok |
| conf: p value | 4.80495e-21 | 4.80495e-21 | 1.6e-29 | ok |
| conf: CI lower | 0.269545 | 0.269545 | 1.2e-11 | ok |
| conf: CI upper | 0.40753 | 0.40753 | 1.2e-11 | ok |
| R2 | 0.107316 | 0.107316 | 4.9e-12 | ok |
| Adjusted R2 | 0.10463 | 0.10463 | 4.9e-12 | ok |
| F (3 and 997 df) | 39.9522 | 39.9522 | 2.0e-09 | ok |
| p value of F | 2.20461e-24 | 2.20461e-24 | 6.0e-33 | ok |
| vcov of the coefficients [acog, acog] | 0.00136026 | 0.00136026 | 7.1e-15 | ok |
| vcov of the coefficients [acog, asom] | -0.000560777 | -0.000560777 | 1.7e-15 | ok |
| vcov of the coefficients [acog, conf] | 0.000360934 | 0.000360934 | 7.4e-15 | ok |
| vcov of the coefficients [asom, asom] | 0.00137152 | 0.00137152 | 1.9e-15 | ok |
| vcov of the coefficients [asom, conf] | 0.000379725 | 0.000379725 | 1.2e-15 | ok |
| vcov of the coefficients [conf, conf] | 0.0012361 | 0.0012361 | 7.9e-15 | ok |

### Pooled Fisher z values behind the z route

| Pooled Fisher z values behind the z route | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog - asom: pooled z | 0.570139 | 0.570139 | 4.1e-10 | ok |
| acog - asom: tau2 | 6.72366e-11 | 6.72209e-11 | 1.6e-14 | ok |
| acog - conf: pooled z | -0.462072 | -0.462072 | 1.3e-10 | ok |
| acog - conf: tau2 | 0.00986639 | 0.00986639 | 3.1e-10 | ok |
| acog - perf: pooled z | -0.0979323 | -0.0979323 | 6.4e-11 | ok |
| acog - perf: tau2 | 0.14784 | 0.14784 | 6.8e-09 | ok |
| asom - conf: pooled z | -0.47263 | -0.47263 | 1.9e-09 | ok |
| asom - conf: tau2 | 0.0147394 | 0.0147394 | 2.2e-09 | ok |
| asom - perf: pooled z | -0.169942 | -0.169942 | 5.6e-10 | ok |
| asom - perf: tau2 | 0.048136 | 0.048136 | 2.6e-10 | ok |
| conf - perf: pooled z | 0.339274 | 0.339274 | 1.5e-10 | ok |
| conf - perf: tau2 | 0.0598902 | 0.0598902 | 7.0e-10 | ok |
| Log-likelihood | 2.40174 | 2.40174 | 8.5e-14 | ok |
| QM (test of the six pooled z values) | 240.673 | 240.673 | 1.5e-06 | DIFFERENCE over 1e-6 |

### Fisher z route: rcalc(rtoz) then matreg(ztor)

| Fisher z route: rcalc(rtoz) then matreg(ztor) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acog: coefficient | 0.0781931 | 0.0781931 | 3.7e-11 | ok |
| acog: standard error | 0.20476 | 0.20476 | 4.1e-09 | ok |
| acog: test statistic | 0.381878 | 0.381878 | 7.8e-09 | ok |
| acog: p value | 0.702552 | 0.702552 | 5.8e-09 | ok |
| acog: CI lower | -0.323128 | -0.323128 | 8.1e-09 | ok |
| acog: CI upper | 0.479515 | 0.479515 | 8.0e-09 | ok |
| asom: coefficient | -0.0618449 | -0.0618449 | 1.8e-11 | ok |
| asom: standard error | 0.147176 | 0.147176 | 5.1e-10 | ok |
| asom: test statistic | -0.420209 | -0.420209 | 1.6e-09 | ok |
| asom: p value | 0.674333 | 0.674333 | 1.2e-09 | ok |
| asom: CI lower | -0.350305 | -0.350305 | 9.8e-10 | ok |
| asom: CI upper | 0.226616 | 0.226616 | 1.0e-09 | ok |
| conf: coefficient | 0.333359 | 0.333359 | 4.3e-11 | ok |
| conf: standard error | 0.128116 | 0.128116 | 7.3e-10 | ok |
| conf: test statistic | 2.60201 | 2.60201 | 1.5e-08 | ok |
| conf: p value | 0.0092678 | 0.0092678 | 4.1e-10 | ok |
| conf: CI lower | 0.0822567 | 0.0822567 | 1.5e-09 | ok |
| conf: CI upper | 0.584461 | 0.584461 | 1.4e-09 | ok |
| R2 | 0.111728 | 0.111728 | 9.7e-11 | ok |
| QM (3 df) | 16.3018 | 16.3018 | 1.3e-07 | ok |
| p value of QM | 0.000983327 | 0.000983327 | 5.8e-11 | ok |
| vcov of the coefficients [acog, acog] | 0.0419265 | 0.0419265 | 1.7e-09 | ok |
| vcov of the coefficients [acog, asom] | -0.0196501 | -0.0196501 | 6.5e-10 | ok |
| vcov of the coefficients [acog, conf] | 0.0115506 | 0.0115506 | 5.0e-10 | ok |
| vcov of the coefficients [asom, asom] | 0.0216609 | 0.0216609 | 1.5e-10 | ok |
| vcov of the coefficients [asom, conf] | 0.00356224 | 0.00356224 | 2.4e-10 | ok |
| vcov of the coefficients [conf, conf] | 0.0164136 | 0.0164136 | 1.9e-10 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Pooled correlations and regression coefficients, R](../../analyses/matreg-craft2003_files/fig_matreg-craft2003_R.png)

## Summary of the check

The tables above set the R value beside the Python value for 164 quantities. The largest absolute difference from R in any of them is 1.5e-06;
1 quantity differs by more than the absolute tolerance of 1e-6 used in the check column. It is the QM statistic of the pooled Fisher z fit (about 240.67, absolute difference 1.5e-06, relative difference about 6e-09). The larger differences all occur in rows that depend on the variance components fitted by `rma.mv`. We suspect the optimisers (R and Python each run their own) because the fixed-effects fit and `matreg` given the same matrix agree to near machine precision, but we did not test this, for example by feeding the same variance components to both, so the cause is not established. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
