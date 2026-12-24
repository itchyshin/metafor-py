# Stratified 2 x 2 tables: Mantel-Haenszel and logistic models

## Description

A classic task in epidemiology is to pool the exposure-disease association across strata (age bands, centres, studies) without letting the strata confound the comparison.
This page does it for a small, invented set of eight 2 x 2 tables (exposed or unexposed against disease or no disease), using four tools of the metafor family:
`escalc` for the per-stratum log odds ratios, `rma.mh` for Mantel-Haenszel pooling of odds ratios, risk ratios and risk differences, `to.table` to arrange the counts as a 2 x 2 x 8 array,
and `rma.glmm` for logistic-model alternatives that work on the counts directly. The same code runs in R metafor 5.3-4, metafor for Python and metafor for Julia; every number shown comes from all three.

The counts are made up for this page (they are not from any book or study) and include one stratum with an empty cell, to show that Mantel-Haenszel pooling copes with it.
The page is an original write-up inspired by the stratified-table examples in an epidemiology textbook that the metafor project site works through (see the credit line at the end).

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Enter the eight tables as four count vectors (`ai`, `bi`, `ci`, `di`).
2. Compute log odds ratios and variances per stratum with `escalc`, and pool them by inverse variance (equal effects).
3. Pool with Mantel-Haenszel for the odds ratio, risk ratio and risk difference, and read the Cochran-Mantel-Haenszel test and Tarone's homogeneity test.
4. Convert the counts to a 2 x 2 x 8 array with `to.table`.
5. Fit logistic-model alternatives with `rma.glmm`: unconditional with fixed stratum effects (UM.FS, equal effects and ML), unconditional with random stratum effects (UM.RS) and conditional with an approximate likelihood (CM.AL).
6. Compare the numbers across languages.

### R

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

### Python

```python
# Stratified 2x2 tables: Mantel-Haenszel estimates, inverse-variance pooling, and logistic-model alternatives (rma_glmm)
import numpy as np
import metafor as mf

# Invented counts for eight strata (for example age bands) of a cohort study:
# ai = exposed with the disease, bi = exposed without, ci = unexposed with, di = unexposed without
ai = np.array([12, 9, 22, 6, 14, 3, 8, 2], dtype=float)
bi = np.array([188, 141, 78, 44, 136, 37, 52, 48], dtype=float)
ci = np.array([6, 4, 5, 3, 10, 0, 5, 6], dtype=float)
di = np.array([194, 146, 95, 47, 140, 40, 55, 44], dtype=float)
cells = dict(ai=ai, bi=bi, ci=ci, di=di)

# Log odds ratios and sampling variances per stratum (0.5 is added to the cells of the stratum with a zero)
es = mf.escalc(measure="OR", **cells)

# Inverse-variance pooling of the log odds ratios, equal-effects model
fe = mf.rma(es["yi"], es["vi"], method="FE")

# Mantel-Haenszel pooled odds ratio, risk ratio and risk difference
mh_or = mf.rma_mh(measure="OR", **cells)
mh_rr = mf.rma_mh(measure="RR", **cells)
mh_rd = mf.rma_mh(measure="RD", **cells)
print(mh_or.beta, mh_or.MH, mh_or.MHp, mh_or.TA, mh_or.TAp)

# The 2 x 2 x 8 array of tables
tab = mf.to_table(measure="OR", **cells)
print(tab.shape)
print(np.asarray(tab)[:, :, 0])

# Logistic-model alternatives for the odds ratio: unconditional with fixed stratum effects (UM.FS),
# with random stratum effects (UM.RS), and conditional with an approximate likelihood (CM.AL)
g_fs_fe = mf.rma_glmm(measure="OR", model="UM.FS", method="FE", **cells)
g_fs_ml = mf.rma_glmm(measure="OR", model="UM.FS", method="ML", **cells)
g_rs_ml = mf.rma_glmm(measure="OR", model="UM.RS", method="ML", **cells)
g_al_ml = mf.rma_glmm(measure="OR", model="CM.AL", method="ML", **cells)
print(g_fs_ml.beta, g_fs_ml.se, g_fs_ml.tau2)
```

### Julia

```julia
# Stratified 2x2 tables: Mantel-Haenszel estimates, inverse-variance pooling, and logistic-model alternatives (rma_glmm)
using Metafor

# Invented counts for eight strata (for example age bands) of a cohort study:
# ai = exposed with the disease, bi = exposed without, ci = unexposed with, di = unexposed without
ai = [12.0, 9, 22, 6, 14, 3, 8, 2]
bi = [188.0, 141, 78, 44, 136, 37, 52, 48]
ci = [6.0, 4, 5, 3, 10, 0, 5, 6]
di = [194.0, 146, 95, 47, 140, 40, 55, 44]

# Log odds ratios and sampling variances per stratum (0.5 is added to the cells of the stratum with a zero)
es = escalc("OR"; ai = ai, bi = bi, ci = ci, di = di)

# Inverse-variance pooling of the log odds ratios, equal-effects model
fe = rma(es.yi, es.vi; method = "FE")

# Mantel-Haenszel pooled odds ratio, risk ratio and risk difference
mh_or = rma_mh(; measure = "OR", ai = ai, bi = bi, ci = ci, di = di)
mh_rr = rma_mh(; measure = "RR", ai = ai, bi = bi, ci = ci, di = di)
mh_rd = rma_mh(; measure = "RD", ai = ai, bi = bi, ci = ci, di = di)
println(mh_or.beta, " ", mh_or.MH, " ", mh_or.MHp, " ", mh_or.TA, " ", mh_or.TAp)

# The 2 x 2 x 8 array of tables
tab = to_table("OR"; ai = ai, bi = bi, ci = ci, di = di)
println(size(tab))
println(tab[:, :, 1])

# Logistic-model alternatives for the odds ratio: unconditional with fixed stratum effects (UM.FS),
# with random stratum effects (UM.RS), and conditional with an approximate likelihood (CM.AL)
g_fs_fe = rma_glmm(; measure = "OR", model = "UM.FS", method = "FE", ai = ai, bi = bi, ci = ci, di = di)
g_fs_ml = rma_glmm(; measure = "OR", model = "UM.FS", method = "ML", ai = ai, bi = bi, ci = ci, di = di)
g_rs_ml = rma_glmm(; measure = "OR", model = "UM.RS", method = "ML", ai = ai, bi = bi, ci = ci, di = di)
g_al_ml = rma_glmm(; measure = "OR", model = "CM.AL", method = "ML", ai = ai, bi = bi, ci = ci, di = di)
println(g_fs_ml.beta, " ", g_fs_ml.se, " ", g_fs_ml.tau2)
```

The snippets run on their own once the packages are installed. The scripts that produced the saved results (`rothman2008.R`, `rothman2008.py`, `rothman2008.jl`) run these snippets and also write the numbers to the results files.
Python and Julia use the same argument names for the counts; in Julia the measure of `to_table` and `escalc` is the first positional argument and `rma_mh` and `rma_glmm` take keyword arguments only.

## Results

R 5.3-4 values first, then the three languages side by side. The odds ratios are on the log scale unless the label says otherwise.

| Quantity | R metafor 5.3-4 |
|---|---|
| Mantel-Haenszel odds ratio | 2.054 (95% CI 1.377 to 3.063) |
| Inverse-variance odds ratio | 2.001 (95% CI 1.318 to 3.039) |
| Mantel-Haenszel risk ratio | 1.949 (95% CI 1.342 to 2.829) |
| Mantel-Haenszel risk difference | 0.0462 (95% CI 0.0211 to 0.0714) |
| CMH test | chi-square = 12.27, p = 0.00046 |
| Tarone test of homogeneity | chi-square = 12.47, p = 0.0860 |
| UM.FS (equal effects) odds ratio | 2.071 |
| UM.FS (ML) odds ratio, tau^2 | 2.025, 0.1093 |
| UM.RS (ML) odds ratio, tau^2 | 2.022, 0.1846 |
| CM.AL (ML) odds ratio, tau^2 | 1.930, 0.0809 |

### Per-stratum log odds ratios (escalc)

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| stratum 1: log OR | 0.724563 | 0.724563 | 0.724563 | 3.3e-16 | ok |
| stratum 1: variance | 0.260474 | 0.260474 | 0.260474 | 1.1e-16 | ok |
| stratum 6 (zero cell): log OR | 2.02287 | 2.02287 | 2.02287 | 1.3e-15 | ok |
| stratum 6 (zero cell): variance | 2.33707 | 2.33707 | 2.33707 | 4.0e-15 | ok |
| sum of the 8 log ORs | 5.73702 | 5.73702 | 5.73702 | 4.4e-15 | ok |
| sum of the 8 variances | 5.04397 | 5.04397 | 5.04397 | 1.8e-15 | ok |

### Inverse-variance pooling (equal effects)

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| log OR | 0.693864 | 0.693864 | 0.693864 | 2.2e-16 | ok |
| SE | 0.213019 | 0.213019 | 0.213019 | 1.9e-16 | ok |
| z value | 3.25729 | 3.25729 | 3.25729 | 1.8e-15 | ok |
| p value | 0.00112482 | 0.00112482 | 0.00112482 | 8.7e-19 | ok |
| CI lower | 0.276354 | 0.276354 | 0.276354 | 8.9e-16 | ok |
| CI upper | 1.11137 | 1.11137 | 1.11137 | 8.9e-16 | ok |
| Q (7 df) | 10.069 | 10.069 | 10.069 | 5.3e-15 | ok |
| p value of Q | 0.184699 | 0.184699 | 0.184699 | 3.9e-16 | ok |
| pooled OR | 2.00143 | 2.00143 | 2.00143 | 4.4e-16 | ok |

### Mantel-Haenszel

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| OR: log OR | 0.719853 | 0.719853 | 0.719853 | 1.1e-16 | ok |
| OR: SE | 0.203929 | 0.203929 | 0.203929 | 1.4e-16 | ok |
| OR: p value | 0.000415693 | 0.000415693 | 0.000415693 | 6.5e-19 | ok |
| OR: CI lower (log) | 0.320159 | 0.320159 | 0.320159 | 8.9e-16 | ok |
| OR: CI upper (log) | 1.11955 | 1.11955 | 1.11955 | 2.9e-15 | ok |
| OR: Q | 10.0839 | 10.0839 | 10.0839 | 3.7e-14 | ok |
| RR: log RR | 0.667172 | 0.667172 | 0.667172 | 3.3e-16 | ok |
| RR: SE | 0.190177 | 0.190177 | 0.190177 | 4.4e-16 | ok |
| RR: p value | 0.000451219 | 0.000451219 | 0.000451219 | 9.2e-19 | ok |
| RR: CI lower (log) | 0.294431 | 0.294431 | 0.294431 | 1.4e-15 | ok |
| RR: CI upper (log) | 1.03991 | 1.03991 | 1.03991 | 2.7e-15 | ok |
| RD: risk difference | 0.04625 | 0.04625 | 0.04625 | 0 | ok |
| RD: SE | 0.0128385 | 0.0128385 | 0.0128385 | 4.0e-17 | ok |
| RD: p value | 0.000315225 | 0.000315225 | 0.000315225 | 4.9e-19 | ok |
| RD: CI lower | 0.0210871 | 0.0210871 | 0.0210871 | 8.7e-17 | ok |
| RD: CI upper | 0.0714129 | 0.0714129 | 0.0714129 | 8.3e-17 | ok |
| OR: pooled odds ratio | 2.05413 | 2.05413 | 2.05413 | 0 | ok |
| OR: Cochran-Mantel-Haenszel chi-square | 12.266 | 12.266 | 12.266 | 1.4e-14 | ok |
| OR: p value of the CMH test | 0.000461281 | 0.000461281 | 0.000461281 | 3.3e-19 | ok |
| OR: Tarone chi-square | 12.4737 | 12.4737 | 12.4737 | 1.2e-14 | ok |
| OR: p value of Tarone's test | 0.0860169 | 0.0860169 | 0.0860169 | 0 | ok |

### Table array from to.table (2 x 2 x 8)

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| number of cells | 32 | 32 | 32 | 0 | ok |
| sum of all cells | 1600 | 1600 | 1600 | 0 | ok |
| cell [1, 1, 1] (stratum 1, exposed cases) | 12 | 12 | 12 | 0 | ok |
| cell [2, 2, 6] (stratum 6, unexposed non-cases) | 40 | 40 | 40 | 0 | ok |
| exposed cases summed over strata | 76 | 76 | 76 | 0 | ok |

### rma.glmm odds-ratio models

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| UM.FS, equal effects (FE): log OR | 0.728061 | 0.728061 | 0.728061 | 2.2e-16 | ok |
| UM.FS, equal effects (FE): SE | 0.205216 | 0.205216 | 0.205216 | 5.6e-17 | ok |
| UM.FS, equal effects (FE): z value | 3.54777 | 3.54777 | 3.54777 | 4.0e-15 | ok |
| UM.FS, equal effects (FE): p value | 0.000388507 | 0.000388507 | 0.000388507 | 4.4e-18 | ok |
| UM.FS, equal effects (FE): CI lower | 0.325844 | 0.325844 | 0.325844 | 1.6e-15 | ok |
| UM.FS, equal effects (FE): CI upper | 1.13028 | 1.13028 | 1.13028 | 2.0e-15 | ok |
| UM.FS, equal effects (FE): tau^2 | 0 | 0 | 0 | 0 | ok |
| UM.FS, equal effects (FE): Wald-type Q | 9.29825 | 9.29825 | 9.29825 | 3.5e-12 | ok |
| UM.FS, equal effects (FE): LRT-type Q | 13.3503 | 13.3503 | 13.3503 | 1.4e-14 | ok |
| UM.FS, equal effects (FE): log-likelihood | -33.8732 | -33.8732 | -33.8732 | 3.8e-13 | ok |
| UM.FS, ML: log OR | 0.705622 | 0.705622 | 0.705622 | 1.1e-09 | ok |
| UM.FS, ML: SE | 0.243773 | 0.243773 | 0.243773 | 2.9e-08 | ok |
| UM.FS, ML: z value | 2.89459 | 2.89459 | 2.89459 | 3.4e-07 | ok |
| UM.FS, ML: p value | 0.00379654 | 0.00379655 | 0.00379655 | 4.1e-09 | ok |
| UM.FS, ML: CI lower | 0.227836 | 0.227836 | 0.227836 | 5.6e-08 | ok |
| UM.FS, ML: CI upper | 1.18341 | 1.18341 | 1.18341 | 5.7e-08 | ok |
| UM.FS, ML: tau^2 | 0.109251 | 0.109251 | 0.109251 | 9.3e-09 | ok |
| UM.FS, ML: Wald-type Q | 9.29825 | 9.29825 | 9.29825 | 3.5e-12 | ok |
| UM.FS, ML: LRT-type Q | 13.3503 | 13.3503 | 13.3503 | 1.4e-14 | ok |
| UM.FS, ML: log-likelihood | -31.5208 | -31.5208 | -31.5208 | 1.3e-07 | ok |
| UM.RS, ML: log OR | 0.703967 | 0.703967 | 0.703967 | 7.9e-09 | ok |
| UM.RS, ML: SE | 0.262496 | 0.262496 | 0.262496 | 1.1e-07 | ok |
| UM.RS, ML: z value | 2.68182 | 2.68182 | 2.68182 | 1.2e-06 | DIFFERENCE over 1.0e-06 |
| UM.RS, ML: p value | 0.00732227 | 0.0073223 | 0.00732228 | 2.6e-08 | ok |
| UM.RS, ML: CI lower | 0.189484 | 0.189484 | 0.189484 | 2.3e-07 | ok |
| UM.RS, ML: CI upper | 1.21845 | 1.21845 | 1.21845 | 2.1e-07 | ok |
| UM.RS, ML: tau^2 | 0.184592 | 0.184592 | 0.184592 | 1.2e-07 | ok |
| UM.RS, ML: Wald-type Q | 23.7834 | 23.7834 | 23.7834 | 8.2e-14 | ok |
| UM.RS, ML: LRT-type Q | 14.966 | 14.966 | 14.966 | 1.1e-11 | ok |
| UM.RS, ML: log-likelihood | -41.2225 | -41.2225 | -41.2225 | 1.6e-10 | ok |
| CM.AL, ML: log OR | 0.657365 | 0.657365 | 0.657365 | 1.9e-09 | ok |
| CM.AL, ML: SE | 0.228013 | 0.228013 | 0.228013 | 3.4e-09 | ok |
| CM.AL, ML: z value | 2.88302 | 2.88302 | 2.88302 | 5.1e-08 | ok |
| CM.AL, ML: p value | 0.00393884 | 0.00393884 | 0.00393884 | 6.4e-10 | ok |
| CM.AL, ML: CI lower | 0.210468 | 0.210468 | 0.210468 | 8.6e-09 | ok |
| CM.AL, ML: CI upper | 1.10426 | 1.10426 | 1.10426 | 4.8e-09 | ok |
| CM.AL, ML: tau^2 | 0.0809096 | 0.0809096 | 0.0809096 | 1.4e-08 | ok |
| CM.AL, ML: Wald-type Q | 8.1241 | 8.1241 | 8.1241 | 1.1e-13 | ok |
| CM.AL, ML: LRT-type Q | 12.0882 | 12.0882 | 12.0882 | 7.3e-14 | ok |
| CM.AL, ML: log-likelihood | -14.7548 | -14.7548 | -14.7548 | 2.1e-07 | ok |

### Not yet available

- **CM.EL (conditional model with exact likelihood).** In R this model needs the BiasedUrn package, which is not installed in the R setup used here, so `rma.glmm(..., model = "CM.EL")` could not be run in R and no
  three-way comparison is shown. The Python and Julia copies implement the model with their own code, but that code was not checked against R on this page. Run the same call in R with BiasedUrn installed to compare.
- **The ledger status of `rma.glmm` is partial in both copies.** Python and Julia use their own optimisation code in place of lme4, so the fits above agree with R to about 1e-6 or better on this data set (one quantity, the z value of the UM.RS fit, differs by slightly more than 1e-6 and is flagged in the table), but other
  models, measures or data can show larger differences than those on this page.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 81 quantities. The largest absolute difference from R in any of them is 1.2e-06 (for: UM.RS, ML: z value); 1 quantities differ by more than 1e-6 (flagged in the check column). Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The Mantel-Haenszel quantities are closed-form and agree to rounding error. The `rma.glmm` fits are iterative (a logistic regression with fixed stratum effects, or a mixed model with a random effect), so their agreement is a little looser: the largest differences, up to about 1e-6, are in the standard errors and test statistics of the ML fits.

## How to read it

- **Mantel-Haenszel and inverse-variance agree here.** The pooled odds ratio is 2.054 by Mantel-Haenszel and 2.001 by inverse variance. With sparse strata
  the Mantel-Haenszel weights are more stable than inverse-variance weights, because they do not divide by per-stratum variance estimates, which are poorly determined when counts are small. The inverse-variance method here used 0.5 added to the cells of stratum 6 (see the table of per-stratum values).
- **The common-effect test and the homogeneity test.** The CMH test (p = 0.00046) says the pooled association differs from no effect; Tarone's test (p = 0.0860) finds no clear evidence that
  the stratum odds ratios differ, though with eight small strata such a test has little power. The inverse-variance Q test gives p = 0.1847, a similar message.
- **Risk ratio and risk difference.** On the same tables the pooled risk ratio is 1.949 and the pooled risk difference is 0.0462. Which measure to report depends on the question: a ratio
  summarises relative change, a difference tells you how many additional cases per exposed person.
- **The logistic models.** With equal effects the unconditional model (UM.FS) gives an odds ratio of 2.071, close to the Mantel-Haenszel value. When a random effect is allowed the estimates move
  (2.025 for UM.FS and 2.022 for UM.RS) and tau^2 is estimated above zero (0.1093 and 0.1846), whereas the Mantel-Haenszel method assumes one common odds ratio.
  The conditional model with an approximate likelihood (CM.AL) conditions the stratum effects away and gives 1.930. With only eight strata, these differences are within the width of the confidence intervals.
- **Invented data.** Nothing here is evidence about a real exposure. The counts were chosen so that the strata are small and one has an empty cell.

## Credit

Inspired by the Rothman, Greenland and Lash (2008) analyses on the metafor project site (https://www.metafor-project.org/doku.php/analyses:rothman2008); see the original for the R version. The counts, text and code on this page were written for this project.
