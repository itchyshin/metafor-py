# Numbers checked against R: Stratified 2 x 2 tables: Mantel-Haenszel and logistic models

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Stratified 2 x 2 tables: Mantel-Haenszel and logistic models</p>
```

This page is for readers who want to see how closely the numbers of [Stratified 2 x 2 tables: Mantel-Haenszel and logistic models](../../analyses/rothman2008.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Stratified 2 x 2 tables: Mantel-Haenszel and logistic models](../../analyses/rothman2008.md)

```{raw} html
<p class="count-line" data-n="80" data-big="1.2e-06" data-bad="1"><strong>Values listed on this page: 80</strong> (Python beside R, in the tables below). Largest difference 1.2e-06; 1 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Stratified 2x2 tables: Mantel-Haenszel estimates, inverse-variance pooling, and logistic-model alternatives (rma.glmm)
library(metafor)

# Invented counts for eight strata (for example age bands) of a cohort study:
# ai = exposed with the disease, bi = exposed without, ci = unexposed with, di = unexposed without
dat <- data.frame(stratum = 1:8,
                  ai = c(12,  9, 22,  6,  14,  3,  8,  2),
                  bi = c(188, 141, 78, 44, 136, 37, 52, 48),
                  ci = c(6,   4,  5,  3,  10,  0,  5,  6),
                  di = c(194, 146, 95, 47, 140, 40, 55, 44))

# Log odds ratios and sampling variances per stratum (0.5 is added to the cells of the stratum with a zero)
es <- escalc(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat)

# Inverse-variance pooling of the log odds ratios, equal-effects model
fe <- rma(yi, vi, data = es, method = "FE")

# Mantel-Haenszel pooled odds ratio, risk ratio and risk difference
mh_or <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR")
mh_rr <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RR")
mh_rd <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RD")
mh_or

# The 2 x 2 x 8 array of tables
tab <- to.table(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat)
dim(tab)
tab[, , 1]

# Logistic-model alternatives for the odds ratio: unconditional with fixed stratum effects (UM.FS),
# with random stratum effects (UM.RS), and conditional with an approximate likelihood (CM.AL)
g_fs_fe <- rma.glmm(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat, model = "UM.FS", method = "FE")
g_fs_ml <- rma.glmm(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat, model = "UM.FS", method = "ML")
g_rs_ml <- rma.glmm(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat, model = "UM.RS", method = "ML")
g_al_ml <- rma.glmm(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = dat, model = "CM.AL", method = "ML")
g_fs_ml
```

## Python beside R

### Per-stratum log odds ratios (escalc)

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| stratum 1: log OR | 0.724563 | 0.724563 | 3.3e-16 | ok |
| stratum 1: variance | 0.260474 | 0.260474 | 1.1e-16 | ok |
| stratum 6 (zero cell): log OR | 2.02287 | 2.02287 | 1.3e-15 | ok |
| stratum 6 (zero cell): variance | 2.33707 | 2.33707 | 4.0e-15 | ok |
| sum of the 8 log ORs | 5.73702 | 5.73702 | 4.4e-15 | ok |
| sum of the 8 variances | 5.04397 | 5.04397 | 1.8e-15 | ok |

### Inverse-variance pooling (equal effects)

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| log OR | 0.693864 | 0.693864 | 2.2e-16 | ok |
| SE | 0.213019 | 0.213019 | 1.9e-16 | ok |
| z value | 3.25729 | 3.25729 | 1.8e-15 | ok |
| p value | 0.00112482 | 0.00112482 | 8.7e-19 | ok |
| CI lower | 0.276354 | 0.276354 | 1.1e-16 | ok |
| CI upper | 1.11137 | 1.11137 | 8.9e-16 | ok |
| Q (7 df) | 10.069 | 10.069 | 5.3e-15 | ok |
| p value of Q | 0.184699 | 0.184699 | 3.1e-16 | ok |
| pooled OR | 2.00143 | 2.00143 | ≤ 4.4e-16 | ok |

### Mantel-Haenszel

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| OR: log OR | 0.719853 | 0.719853 | 1.1e-16 | ok |
| OR: SE | 0.203929 | 0.203929 | 1.4e-16 | ok |
| OR: p value | 0.000415693 | 0.000415693 | 6.5e-19 | ok |
| OR: CI lower (log) | 0.320159 | 0.320159 | 5.6e-17 | ok |
| OR: CI upper (log) | 1.11955 | 1.11955 | 2.9e-15 | ok |
| OR: Q | 10.0839 | 10.0839 | 3.7e-14 | ok |
| RR: log RR | 0.667172 | 0.667172 | 3.3e-16 | ok |
| RR: SE | 0.190177 | 0.190177 | 4.4e-16 | ok |
| RR: p value | 0.000451219 | 0.000451219 | 9.2e-19 | ok |
| RR: CI lower (log) | 0.294431 | 0.294431 | 5.6e-16 | ok |
| RR: CI upper (log) | 1.03991 | 1.03991 | 1.8e-15 | ok |
| RD: risk difference | 0.04625 | 0.04625 | 0 | ok |
| RD: SE | 0.0128385 | 0.0128385 | 4.0e-17 | ok |
| RD: p value | 0.000315225 | 0.000315225 | 3.8e-19 | ok |
| RD: CI lower | 0.0210871 | 0.0210871 | 2.8e-17 | ok |
| RD: CI upper | 0.0714129 | 0.0714129 | 2.8e-17 | ok |
| OR: pooled odds ratio | 2.05413 | 2.05413 | 0 | ok |
| OR: Cochran-Mantel-Haenszel chi-square | 12.266 | 12.266 | 1.4e-14 | ok |
| OR: p value of the CMH test | 0.000461281 | 0.000461281 | 5.4e-20 | ok |
| OR: Tarone chi-square | 12.4737 | 12.4737 | 1.2e-14 | ok |
| OR: p value of Tarone's test | 0.0860169 | 0.0860169 | 0 | ok |

### Table array from to.table (2 x 2 x 8)

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| number of cells | 32 | 32 | 0 | ok |
| sum of all cells | 1600 | 1600 | 0 | ok |
| cell [1, 1, 1] (stratum 1, exposed cases) | 12 | 12 | 0 | ok |
| cell [2, 2, 6] (stratum 6, unexposed non-cases) | 40 | 40 | 0 | ok |
| exposed cases summed over strata | 76 | 76 | 0 | ok |

### rma.glmm odds-ratio models

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| UM.FS, equal effects (FE): log OR | 0.728061 | 0.728061 | 0 | ok |
| UM.FS, equal effects (FE): SE | 0.205216 | 0.205216 | 5.6e-17 | ok |
| UM.FS, equal effects (FE): z value | 3.54777 | 3.54777 | 4.0e-15 | ok |
| UM.FS, equal effects (FE): p value | 0.000388507 | 0.000388507 | 4.4e-18 | ok |
| UM.FS, equal effects (FE): CI lower | 0.325844 | 0.325844 | 8.9e-16 | ok |
| UM.FS, equal effects (FE): CI upper | 1.13028 | 1.13028 | 8.9e-16 | ok |
| UM.FS, equal effects (FE): tau^2 | 0 | 0 | 0 | ok |
| UM.FS, equal effects (FE): Wald-type Q | 9.29825 | 9.29825 | 3.5e-12 | ok |
| UM.FS, equal effects (FE): LRT-type Q | 13.3503 | 13.3503 | 1.4e-14 | ok |
| UM.FS, equal effects (FE): log-likelihood | -33.8732 | -33.8732 | 3.8e-13 | ok |
| UM.FS, ML: log OR | 0.705622 | 0.705622 | 6.4e-11 | ok |
| UM.FS, ML: SE | 0.243773 | 0.243773 | 2.9e-08 | ok |
| UM.FS, ML: z value | 2.89459 | 2.89459 | 3.4e-07 | ok |
| UM.FS, ML: p value | 0.00379655 | 0.00379654 | 4.1e-09 | ok |
| UM.FS, ML: CI lower | 0.227836 | 0.227836 | 5.6e-08 | ok |
| UM.FS, ML: CI upper | 1.18341 | 1.18341 | 5.7e-08 | ok |
| UM.FS, ML: tau^2 | 0.109251 | 0.109251 | 5.3e-10 | ok |
| UM.FS, ML: Wald-type Q | 9.29825 | 9.29825 | 3.5e-12 | ok |
| UM.FS, ML: LRT-type Q | 13.3503 | 13.3503 | 1.4e-14 | ok |
| UM.FS, ML: log-likelihood | -31.5208 | -31.5208 | 7.2e-09 | ok |
| UM.RS, ML: log OR | 0.703967 | 0.703967 | 7.1e-09 | ok |
| UM.RS, ML: SE | 0.262496 | 0.262496 | 1.1e-07 | ok |
| UM.RS, ML: z value | 2.68182 | 2.68182 | 1.2e-06 | DIFFERENCE over 1.0e-06 |
| UM.RS, ML: p value | 0.0073223 | 0.00732227 | 2.6e-08 | ok |
| UM.RS, ML: CI lower | 0.189484 | 0.189484 | 2.3e-07 | ok |
| UM.RS, ML: CI upper | 1.21845 | 1.21845 | 2.1e-07 | ok |
| UM.RS, ML: tau^2 | 0.184592 | 0.184592 | 1.0e-07 | ok |
| UM.RS, ML: Wald-type Q | 23.7834 | 23.7834 | 7.1e-15 | ok |
| UM.RS, ML: LRT-type Q | 14.966 | 14.966 | 1.1e-11 | ok |
| UM.RS, ML: log-likelihood | -41.2225 | -41.2225 | 1.4e-10 | ok |
| CM.AL, ML: log OR | 0.657365 | 0.657365 | 5.5e-10 | ok |
| CM.AL, ML: SE | 0.228013 | 0.228013 | 1.3e-09 | ok |
| CM.AL, ML: z value | 2.88302 | 2.88302 | 1.9e-08 | ok |
| CM.AL, ML: p value | 0.00393884 | 0.00393884 | 2.4e-10 | ok |
| CM.AL, ML: CI lower | 0.210468 | 0.210468 | 3.1e-09 | ok |
| CM.AL, ML: CI upper | 1.10426 | 1.10426 | 2.0e-09 | ok |
| CM.AL, ML: tau^2 | 0.0809096 | 0.0809096 | 4.1e-09 | ok |
| CM.AL, ML: Wald-type Q | 8.1241 | 8.1241 | 1.1e-13 | ok |
| CM.AL, ML: LRT-type Q | 12.0882 | 12.0882 | 7.3e-14 | ok |
| CM.AL, ML: log-likelihood | -14.7548 | -14.7548 | 6.1e-08 | ok |

## Summary of the check

*About the counts.* The tables on this page list 80 values. The text below may count saved quantities that are not all listed in a table (it names 1, 81), so its numbers can differ from the 80 listed here.

The tables above set the R 5.3-4 value beside the Python value for 81 quantities. The largest absolute difference from R in any of them is 1.2e-06 (for: UM.RS, ML: z value); 1 quantities differ by more than 1e-6 (flagged in the check column). Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The Mantel-Haenszel quantities are closed-form and agree to rounding error. The `rma.glmm` fits are iterative (a logistic regression with fixed stratum effects, or a mixed model with a random effect), so their agreement is a little looser: the largest differences, up to about 1e-6, are in the standard errors and test statistics of the ML fits.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
