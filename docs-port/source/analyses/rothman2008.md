# Stratified 2 x 2 tables: Mantel-Haenszel and logistic models

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Stratified 2 x 2 tables: Mantel-Haenszel and logistic models</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:rothman2008).

Checked against R <code>metafor</code> 5.3-4: 80 values, 1 of them above the tolerance of the check (largest difference 1.2e-06). The recorded reason is on the [details page](../r-check/analyses/rothman2008.md).

## Description

A classic task in epidemiology is to pool the exposure-disease association across strata (age bands, centres, studies) without letting the strata confound the comparison. This page does it for a small, invented set of eight 2 x 2 tables (exposed or unexposed against disease or no disease), using four tools of the <code>metafor</code> family: `escalc` for the per-stratum log odds ratios, `rma.mh` for Mantel-Haenszel pooling of odds ratios, risk ratios and risk differences, `to.table` to arrange the counts as a 2 x 2 x 8 array, and `rma.glmm` for logistic-model alternatives that work on the counts directly.

The counts are made up for this page (they are not from any book or study) and include one stratum with an empty cell, to show that Mantel-Haenszel pooling copes with it.
The page is an original write-up inspired by the stratified-table examples in an epidemiology textbook that the <code>metafor</code> project site works through (see the credit line at the end).

## Code

1. Enter the eight tables as four count vectors (`ai`, `bi`, `ci`, `di`).
2. Compute log odds ratios and variances per stratum with `escalc`, and pool them by inverse variance (equal effects).
3. Pool with Mantel-Haenszel for the odds ratio, risk ratio and risk difference, and read the Cochran-Mantel-Haenszel test and Tarone's homogeneity test.
4. Convert the counts to a 2 x 2 x 8 array with `to.table`.
5. Fit logistic-model alternatives with `rma.glmm`: unconditional with fixed stratum effects (UM.FS, equal effects and ML), unconditional with random stratum effects (UM.RS) and conditional with an approximate likelihood (CM.AL).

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

The snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[0.71985291] 12.266019466466215 0.00046128114962818703 12.473743040047287 0.0860169427893199
(2, 2, 8)
[[ 12. 188.]
 [  6. 194.]]
[0.70562209] [0.24377276] 0.1092511175902683
```

## Results

The odds ratios are on the log scale unless the label says otherwise.

### Per-stratum log odds ratios (escalc)

| Quantity | Python |
|---|---|
| stratum 1: log OR | 0.724563 |
| stratum 1: variance | 0.260474 |
| stratum 6 (zero cell): log OR | 2.02287 |
| stratum 6 (zero cell): variance | 2.33707 |
| sum of the 8 log ORs | 5.73702 |
| sum of the 8 variances | 5.04397 |

### Inverse-variance pooling (equal effects)

| Quantity | Python |
|---|---|
| log OR | 0.693864 |
| SE | 0.213019 |
| z value | 3.25729 |
| p value | 0.00112482 |
| CI lower | 0.276354 |
| CI upper | 1.11137 |
| Q (7 df) | 10.069 |
| p value of Q | 0.184699 |
| pooled OR | 2.00143 |

### Mantel-Haenszel

| Quantity | Python |
|---|---|
| OR: log OR | 0.719853 |
| OR: SE | 0.203929 |
| OR: p value | 0.000415693 |
| OR: CI lower (log) | 0.320159 |
| OR: CI upper (log) | 1.11955 |
| OR: Q | 10.0839 |
| RR: log RR | 0.667172 |
| RR: SE | 0.190177 |
| RR: p value | 0.000451219 |
| RR: CI lower (log) | 0.294431 |
| RR: CI upper (log) | 1.03991 |
| RD: risk difference | 0.04625 |
| RD: SE | 0.0128385 |
| RD: p value | 0.000315225 |
| RD: CI lower | 0.0210871 |
| RD: CI upper | 0.0714129 |
| OR: pooled odds ratio | 2.05413 |
| OR: Cochran-Mantel-Haenszel chi-square | 12.266 |
| OR: p value of the CMH test | 0.000461281 |
| OR: Tarone chi-square | 12.4737 |
| OR: p value of Tarone's test | 0.0860169 |

### rma.glmm odds-ratio models

| Quantity | Python |
|---|---|
| UM.FS, equal effects (FE): log OR | 0.728061 |
| UM.FS, equal effects (FE): SE | 0.205216 |
| UM.FS, equal effects (FE): z value | 3.54777 |
| UM.FS, equal effects (FE): p value | 0.000388507 |
| UM.FS, equal effects (FE): CI lower | 0.325844 |
| UM.FS, equal effects (FE): CI upper | 1.13028 |
| UM.FS, equal effects (FE): tau^2 | 0 |
| UM.FS, equal effects (FE): Wald-type Q | 9.29825 |
| UM.FS, equal effects (FE): LRT-type Q | 13.3503 |
| UM.FS, equal effects (FE): log-likelihood | -33.8732 |
| UM.FS, ML: log OR | 0.705622 |
| UM.FS, ML: SE | 0.243773 |
| UM.FS, ML: z value | 2.89459 |
| UM.FS, ML: p value | 0.00379655 |
| UM.FS, ML: CI lower | 0.227836 |
| UM.FS, ML: CI upper | 1.18341 |
| UM.FS, ML: tau^2 | 0.109251 |
| UM.FS, ML: Wald-type Q | 9.29825 |
| UM.FS, ML: LRT-type Q | 13.3503 |
| UM.FS, ML: log-likelihood | -31.5208 |
| UM.RS, ML: log OR | 0.703967 |
| UM.RS, ML: SE | 0.262496 |
| UM.RS, ML: z value | 2.68182 |
| UM.RS, ML: p value | 0.0073223 |
| UM.RS, ML: CI lower | 0.189484 |
| UM.RS, ML: CI upper | 1.21845 |
| UM.RS, ML: tau^2 | 0.184592 |
| UM.RS, ML: Wald-type Q | 23.7834 |
| UM.RS, ML: LRT-type Q | 14.966 |
| UM.RS, ML: log-likelihood | -41.2225 |
| CM.AL, ML: log OR | 0.657365 |
| CM.AL, ML: SE | 0.228013 |
| CM.AL, ML: z value | 2.88302 |
| CM.AL, ML: p value | 0.00393884 |
| CM.AL, ML: CI lower | 0.210468 |
| CM.AL, ML: CI upper | 1.10426 |
| CM.AL, ML: tau^2 | 0.0809096 |
| CM.AL, ML: Wald-type Q | 8.1241 |
| CM.AL, ML: LRT-type Q | 12.0882 |
| CM.AL, ML: log-likelihood | -14.7548 |


## How to read this

The pooled odds ratio is 2.054 by Mantel-Haenszel and 2.001 by inverse variance; with sparse strata the Mantel-Haenszel weights are steadier, because they do not divide by per-stratum variance estimates, which are poorly determined when counts are small. The CMH test (p = 0.00046) says the pooled association differs from no effect. Tarone's test (p = 0.0860) finds no clear evidence that the stratum odds ratios differ, but with eight small strata such a test has little power, and the inverse-variance Q test (p = 0.1847) says much the same. On the same tables the pooled risk ratio is 1.949 and the pooled risk difference is 0.0462.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:rothman2008).

## Credit

Inspired by the Rothman, Greenland and Lash (2008) analyses on the <code>metafor</code> project site (https://www.metafor-project.org/doku.php/analyses:rothman2008); see the original for the R version. The counts, text and code on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
