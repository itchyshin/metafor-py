# Numbers checked against R: Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Outliers and influential studies: residuals, leave-one-out, Cook&#x27;s distance and DFBETAS</p>
```

This page is for readers who want to see how closely the numbers of [Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS](../../analyses/influence.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS](../../analyses/influence.md)

```{raw} html
<p class="count-line" data-n="16" data-big="3.1e-12" data-bad="0"><strong>Values listed on this page: 16</strong> (Python beside R, in the tables below). Largest difference 3.1e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)
res <- rma(yi, vi, data = dat, method = "REML")

raw <- residuals(res)         # raw residuals
rst <- rstandard(res)         # standardised residuals
rsd <- rstudent(res)          # externally standardised residuals
hat <- hatvalues(res)
wts <- weights(res)           # percentage weights
loo <- leave1out(res)         # refit with each study left out in turn
inf <- influence(res)         # all case-deletion diagnostics at once
cd  <- cooks.distance(res)
dfb <- dfbetas(res)

png("influence-plot.png", width = 1400, height = 1000, res = 150)
plot(inf)                     # the influence plot
dev.off()

res_wo <- rma(yi, vi, data = dat[-3, ], method = "REML")   # without study 3

cat("full estimate", res$beta, "\n")
cat("full tau2", res$tau2, "\n")
cat("resid raw", raw, "\n")
cat("rstandard z", rst$z, "\n")
cat("rstudent z", rsd$z, "\n")
cat("hat", hat, "\n")
cat("weights", wts, "\n")
cat("loo estimate", loo$estimate, "\n")
cat("loo tau2", loo$tau2, "\n")
cat("cooks", cd, "\n")
cat("dfbetas", dfb$intrcpt, "\n")
cat("infl dffits", inf$inf$dffits, "\n")
cat("infl flagged", as.numeric(inf$is.infl), "\n")
cat("without3 estimate", res_wo$beta, "\n")
cat("without3 se", res_wo$se, "\n")
cat("without3 tau2", res_wo$tau2, "\n")
cat("without3 I2", res_wo$I2, "\n")
```

## Python beside R

### Pooled result with and without study 3

| All nine studies | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate (standardised mean difference) | -0.537108 | -0.537108 | 2.9e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 6.0e-15 | ok |
| p value | 0.0818378 | 0.0818378 | 3.8e-15 | ok |
| CI lower | -1.14207 | -1.14207 | 1.8e-14 | ok |
| CI upper | 0.0678571 | 0.0678571 | 7.6e-15 | ok |
| tau^2 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| I^2 (%) | 95.4949 | 95.4949 | 2.0e-13 | ok |
| Q (df = 8) | 123.729 | 123.729 | 3.1e-12 | ok |

| Study 3 left out | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate (standardised mean difference) | -0.281764 | -0.281764 | 6.1e-15 | ok |
| Standard error | 0.216171 | 0.216171 | 1.2e-15 | ok |
| p value | 0.192427 | 0.192427 | 7.1e-15 | ok |
| CI lower | -0.705451 | -0.705451 | 9.4e-15 | ok |
| CI upper | 0.141923 | 0.141923 | 3.7e-15 | ok |
| tau^2 | 0.309668 | 0.309668 | 5.2e-15 | ok |
| I^2 (%) | 89.3745 | 89.3745 | 1.8e-13 | ok |
| Q (df = 7) | 37.1817 | 37.1817 | 1.3e-12 | ok |

### Residuals and leverage (R values; the last row compares Python with R)

| Study | Raw residual | Standardised residual | Studentised residual | Leverage (hat value) | Weight (%) |
|---|---|---|---|---|---|
| 1 | 0.181939 | 0.216129 | 0.203143 | 0.118511 | 11.8511 |
| 2 | 0.189168 | 0.216985 | 0.205392 | 0.111389 | 11.1389 |
| 3 | -1.78046 | -2.06781 | -3.21003 | 0.113872 | 11.3872 |
| 4 | -1.35087 | -1.45992 | -1.56404 | 0.100132 | 10.0132 |
| 5 | 0.153144 | 0.161338 | 0.155271 | 0.095628 | 9.5628 |
| 6 | 0.709257 | 0.828715 | 0.808775 | 0.115097 | 11.5097 |
| 7 | 0.80916 | 0.930722 | 0.920082 | 0.111938 | 11.1938 |
| 8 | 0.112512 | 0.133486 | 0.126168 | 0.118247 | 11.8247 |
| 9 | 0.826664 | 0.966319 | 0.959669 | 0.115186 | 11.5186 |
| Largest difference from R (Python) | 6.8e-14 | 5.9e-14 | 1.3e-13 | 5.8e-16 | 4.4e-14 |

### Leave-one-out (R values)

| Study | Estimate without this study | Standard error | tau^2 | I^2 (%) | Q |
|---|---|---|---|---|---|
| 1 | -0.563638 | 0.351878 | 0.916237 | 95.1265 | 123.398 |
| 2 | -0.562994 | 0.349483 | 0.909693 | 96.2374 | 123.665 |
| 3 | -0.281764 | 0.216171 | 0.309668 | 89.3745 | 37.1817 |
| 4 | -0.386755 | 0.301167 | 0.669975 | 95.1987 | 109.812 |
| 5 | -0.555513 | 0.344378 | 0.896623 | 96.3945 | 123.726 |
| 6 | -0.630053 | 0.336249 | 0.833838 | 95.655 | 113.474 |
| 7 | -0.639509 | 0.331462 | 0.811429 | 95.7769 | 115.477 |
| 8 | -0.554404 | 0.352409 | 0.919472 | 95.2713 | 123.712 |
| 9 | -0.644914 | 0.330406 | 0.802734 | 95.4832 | 108.634 |
| Largest difference from R (Python) | 9.7e-15 | 7.0e-15 | 3.5e-14 | 2.7e-13 | 4.2e-12 |

### Case-deletion diagnostics (R values)

| Study | DFFITS | Cook's distance | DFBETAS (intercept) | Covariance ratio | Flagged (1 = yes) |
|---|---|---|---|---|---|
| 1 | 0.0799435 | 0.00738783 | 0.0802619 | 1.29963 | 0 |
| 2 | 0.0785826 | 0.00703331 | 0.0785752 | 1.282 | 0 |
| 3 | -1.26914 | 0.684364 | -1.25646 | 0.490488 | 1 |
| 4 | -0.521353 | 0.23728 | -0.525789 | 0.952026 | 0 |
| 5 | 0.0566924 | 0.00355528 | 0.0562443 | 1.24482 | 0 |
| 6 | 0.293595 | 0.090675 | 0.293815 | 1.18675 | 0 |
| 7 | 0.327816 | 0.110063 | 0.327828 | 1.15319 | 0 |
| 8 | 0.0520335 | 0.00313972 | 0.0522373 | 1.30356 | 0 |
| 9 | 0.346784 | 0.121988 | 0.346861 | 1.14586 | 0 |
| Largest difference from R (Python) | 5.3e-14 | 2.7e-14 | 5.5e-14 | 2.4e-14 | 0.0e+00 |

## Summary of the check

Across every number saved for this page (273 numbers, including ones not shown above; a quantity returned by two functions, such as the studentised residual from `rstudent` and from `influence`, is counted twice), the largest absolute difference from R is 4.2e-12 in the Python version. No value differs from R by more than 1e-6. The flagged study is the same in R and Python. All steps on this page exist in Python; nothing was left out.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
