# Regression from pooled correlation matrices

## Description

Many primary studies report only a correlation matrix: how a handful of variables correlate with each other, not the raw data. A regression of one
variable on the others can still be recovered from such a matrix, and the matrices of several studies can be pooled first. This is the idea behind
two-stage meta-analytic structural equation modelling. Stage one pools the correlations across studies, with a covariance matrix that knows the
correlations from one study are not independent. Stage two treats the pooled matrix as the data and fits standardized regression coefficients, carrying
the uncertainty of stage one forward.

This page runs both stages on a small sports-psychology example: 10 studies that correlate four measures taken before competition, cognitive
anxiety (`acog`), somatic anxiety (`asom`), self-confidence (`conf`) and performance (`perf`). Does anxiety or confidence predict performance
once the other two are accounted for? The functions are `rcalc` (data set and covariance matrix of the dependent correlations), `rma.mv` (pooling),
`vec2mat` (from the six pooled values to a matrix) and `matreg` (the regression).

The data are the `dat.craft2003` data set of the metadat package (the Python and Julia data packages hold the same table): one row per correlation `ri`
between the pair `var1`, `var2`, with the sample size `ni` and the sport type (`sport`, individual or team). Two of the studies report only three of the six
correlations. The first rows show the structure:

| study | ni | sport | ri | var1 | var2 |
|---|---|---|---|---|---|
| 1 | 142 | I | -0.55 | acog | perf |
| 1 | 142 | I | -0.48 | asom | perf |
| 1 | 142 | I | 0.66 | conf | perf |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Call `rcalc` with the formula `ri ~ var1 + var2 | study` and the sample size column. It returns a data set with one row per correlation (`yi`, and a label
   `var1.var2` for the pair) and the covariance matrix `V` of all of them, including the covariances between correlations of the same study.
2. Pool the six correlation types with `rma.mv`: the pair label is the only moderator (no intercept), so each pair gets its own pooled value, and
   `random = ~ var1.var2 | study` with `struct = "DIAG"` gives each pair its own between-study variance. A fixed-effects fit is shown for comparison.
3. Arrange the six pooled values as a 4 x 4 matrix with `vec2mat` (the lower triangle is filled column by column, which is the order of the pair labels) and name the rows.
4. Call `matreg` to regress `perf` on `acog`, `asom` and `conf`. Passing `V = vcov(res)` carries the uncertainty of the pooled correlations into the standard errors.
5. For contrast, call `matreg` again with `n = 1000` instead of `V`, which treats the matrix as if it came from one sample.
6. Repeat the pooling on Fisher z values (`rtoz = TRUE`) and let `matreg(ztor = TRUE)` convert back to correlations.
7. Draw the pooled correlations and the two sets of regression coefficients, then compare the three languages.

### R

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

### Python

```python
# Pooling correlations from 10 studies, then regressing performance on anxiety and confidence
import numpy as np
import pandas as pd
import metadat
import metafor as mf

d = pd.DataFrame(metadat.load("dat.craft2003"))
names = ["acog", "asom", "conf", "perf"]

# Correlations among cognitive anxiety, somatic anxiety, self-confidence and performance (acog, asom, conf, perf)
# rcalc() turns the correlations of each study into a data set and a covariance matrix V of the dependent correlations
tmp = mf.rcalc("ri ~ var1 + var2 | study", ni="ni", data=d)
dat, V = tmp["dat"], tmp["V"]

# Pool the six correlation types: random effects, one tau^2 per correlation type
res = mf.rma_mv(dat["yi"], V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="DIAG", data=dat)

# Same, with fixed effects only
res_fe = mf.rma_mv(dat["yi"], V, mods="~ 0 + var1.var2", data=dat, method="FE")

# Pooled correlations as a 4 x 4 matrix (lower triangle filled column by column)
R = (mf.vec2mat(np.asarray(res.beta)), names)

# Standardized regression of performance on the three predictors; V carries the uncertainty of the pooled correlations
mr = mf.matreg("perf", ["acog", "asom", "conf"], R=R, V=mf.vcov(res))

# The same regression treating R as if it came from one sample of 1000 subjects (ignores the meta-analysis)
mr_n = mf.matreg("perf", ["acog", "asom", "conf"], R=R, n=1000)

# Fisher z route: pool z-transformed correlations, then let matreg() convert back (ztor=True)
tmpz = mf.rcalc("ri ~ var1 + var2 | study", ni="ni", data=d, rtoz=True)
resz = mf.rma_mv(tmpz["dat"]["yi"], tmpz["V"], mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="DIAG", data=tmpz["dat"])
Rz = (mf.vec2mat(np.asarray(resz.beta)), names)
mrz = mf.matreg("perf", ["acog", "asom", "conf"], R=Rz, V=mf.vcov(resz), ztor=True)
```

### Julia

```julia
# Pooling correlations from 10 studies, then regressing performance on anxiety and confidence
using Metafor, Metadat

d = Metadat.dat_craft2003()
names = ["acog", "asom", "conf", "perf"]

# Correlations among cognitive anxiety, somatic anxiety, self-confidence and performance (acog, asom, conf, perf)
# rcalc() turns the correlations of each study into a data set and a covariance matrix V of the dependent correlations
tmp = rcalc(RFormula("ri ~ var1 + var2 | study"); ni = :ni, data = d)
dat, V = tmp.dat, tmp.V

# Pool the six correlation types: random effects, one tau^2 per correlation type
res = rma_mv(dat["yi"], V; mods = "~ 0 + var1.var2", random = "~ var1.var2 | study", struct_ = "DIAG", data = dat)

# Same, with fixed effects only
res_fe = rma_mv(dat["yi"], V; mods = "~ 0 + var1.var2", data = dat, method = "FE")

# Pooled correlations as a 4 x 4 matrix (lower triangle filled column by column)
R = (mat = vec2mat(res.beta), names = names)

# Standardized regression of performance on the three predictors; V carries the uncertainty of the pooled correlations
mr = matreg("perf", ["acog", "asom", "conf"]; R = R, V = vcov(res))

# The same regression treating R as if it came from one sample of 1000 subjects (ignores the meta-analysis)
mr_n = matreg("perf", ["acog", "asom", "conf"]; R = R, n = 1000)

# Fisher z route: pool z-transformed correlations, then let matreg() convert back (ztor = true)
tmpz = rcalc(RFormula("ri ~ var1 + var2 | study"); ni = :ni, data = d, rtoz = true)
resz = rma_mv(tmpz.dat["yi"], tmpz.V; mods = "~ 0 + var1.var2", random = "~ var1.var2 | study", struct_ = "DIAG", data = tmpz.dat)
Rz = (mat = vec2mat(resz.beta), names = names)
mrz = matreg("perf", ["acog", "asom", "conf"]; R = Rz, V = vcov(resz), ztor = true)
```

The scripts that produced the saved results (`matreg-craft2003.R`, `.py`, `.jl`) run these snippets and additionally write the numbers to `results_*.json`; the
`probe_*` scripts run the extra checks listed in the section on what is not yet available.

Idioms differ. In Python the formula is a string and the sample size column is named with a string (`ni="ni"`), the 4 x 4 matrix is passed together with its
names as a tuple `(matrix, names)`, and `matreg` returns a dictionary whose `"tab"` entry holds the coefficient table. In Julia the formula is wrapped in `RFormula(...)`,
the column is given as the symbol `:ni`, the matrix and its names are a named tuple `(mat = ..., names = ...)`, and `struct_` stands in for the keyword `struct`. The data set that `rcalc` returns is not a
`DataFrame` in Julia, so columns are read as `dat["yi"]`. R reads all of this from the formula and the row names of the matrix.

## Results

The summary shows R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Correlations used by the model | 51 of 60 rows (6 correlations are missing in the data; the model leaves out 9 rows, see the note below) |
| Pooled correlation, acog - asom | 0.535 (standard error 0.029) |
| Pooled correlation, conf - perf | 0.318 (standard error 0.085) |
| Largest between-study variance among the six pairs | tau2 = 0.134 (acog - perf) |
| Regression coefficient for acog, asom, conf (with V) | 0.094, -0.049, 0.339 |
| Standard errors (with V) | 0.202, 0.155, 0.128 |
| p value for acog, asom, conf (with V) | 0.642, 0.751, 0.0083 |
| R2 and test of the three coefficients | 0.107; QM = 16.31, p = 0.0010 |
| Standard errors if the matrix is treated as one sample of 1000 | 0.037, 0.037, 0.035 |

Why 9 rows are left out when only 6 correlations are missing: the model drops every row whose value or covariance entries are missing. The 6 missing correlations account for 6 rows. The other 3 rows are the three correlations with performance reported by study 17, which are observed but whose covariances with the missing correlations among the predictors cannot be computed by `rcalc`, so their entries in `V` are missing and the fitting functions in all three languages drop them (each warns "9 rows with NAs omitted"). This was checked in R by printing the rows of `V` for study 17; the other two languages return the same `V` sums (first table below) and the same row count.

The pooled correlation matrix (R values):

| | acog | asom | conf | perf |
|---|---|---|---|---|
| **acog** | 1.000 | 0.535 | -0.456 | -0.087 |
| **asom** | 0.535 | 1.000 | -0.463 | -0.156 |
| **conf** | -0.456 | -0.463 | 1.000 | 0.318 |
| **perf** | -0.087 | -0.156 | 0.318 | 1.000 |

### rcalc(): the data set and the covariance matrix V

| rcalc(): the data set and the covariance matrix V | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Rows (6 correlations per study, 10 studies) | 60 | 60 | 60 | 0 | ok |
| Correlations missing | 6 | 6 | 6 | 0 | ok |
| Sum of all non-missing elements of V | 0.845683 | 0.845683 | 0.845683 | 1.2e-15 | ok |
| Sum of the diagonal of V (non-missing) | 1.02889 | 1.02889 | 1.02889 | 3.8e-15 | ok |

### Pooled correlations: random effects (REML, DIAG)

| Pooled correlations: random effects (REML, DIAG) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog - asom: estimate | 0.53524 | 0.53524 | 0.53524 | 2.4e-10 | ok |
| acog - asom: standard error | 0.028777 | 0.028777 | 0.028777 | 8.2e-12 | ok |
| acog - asom: CI lower | 0.478838 | 0.478838 | 0.478838 | 2.2e-10 | ok |
| acog - asom: CI upper | 0.591642 | 0.591642 | 0.591642 | 2.5e-10 | ok |
| acog - asom: tau2 | 1.88892e-11 | 1.88892e-11 | 1.88893e-11 | 4.3e-17 | ok |
| acog - conf: estimate | -0.456417 | -0.456417 | -0.456417 | 3.3e-11 | ok |
| acog - conf: standard error | 0.0462447 | 0.0462447 | 0.0462447 | 5.0e-11 | ok |
| acog - conf: CI lower | -0.547055 | -0.547055 | -0.547055 | 1.3e-10 | ok |
| acog - conf: CI upper | -0.365779 | -0.365779 | -0.365779 | 6.6e-11 | ok |
| acog - conf: tau2 | 0.00762699 | 0.00762699 | 0.00762699 | 3.7e-11 | ok |
| acog - perf: estimate | -0.0868338 | -0.0868338 | -0.0868338 | 1.7e-10 | ok |
| acog - perf: standard error | 0.129401 | 0.129401 | 0.129401 | 2.3e-10 | ok |
| acog - perf: CI lower | -0.340454 | -0.340454 | -0.340454 | 2.7e-10 | ok |
| acog - perf: CI upper | 0.166787 | 0.166787 | 0.166787 | 6.1e-10 | ok |
| acog - perf: tau2 | 0.133606 | 0.133606 | 0.133606 | 5.2e-10 | ok |
| asom - conf: estimate | -0.463482 | -0.463482 | -0.463482 | 4.5e-11 | ok |
| asom - conf: standard error | 0.0516201 | 0.0516201 | 0.0516201 | 6.4e-11 | ok |
| asom - conf: CI lower | -0.564656 | -0.564656 | -0.564656 | 8.1e-11 | ok |
| asom - conf: CI upper | -0.362308 | -0.362308 | -0.362308 | 1.7e-10 | ok |
| asom - conf: tau2 | 0.0113129 | 0.0113129 | 0.0113129 | 5.0e-11 | ok |
| asom - perf: estimate | -0.155832 | -0.155832 | -0.155832 | 3.1e-10 | ok |
| asom - perf: standard error | 0.0875272 | 0.0875272 | 0.0875272 | 1.4e-09 | ok |
| asom - perf: CI lower | -0.327383 | -0.327383 | -0.327383 | 2.5e-09 | ok |
| asom - perf: CI upper | 0.0157176 | 0.0157176 | 0.0157176 | 3.1e-09 | ok |
| asom - perf: tau2 | 0.051573 | 0.051573 | 0.051573 | 2.2e-09 | ok |
| conf - perf: estimate | 0.318445 | 0.318445 | 0.318445 | 3.4e-10 | ok |
| conf - perf: standard error | 0.0845613 | 0.0845613 | 0.0845613 | 4.7e-10 | ok |
| conf - perf: CI lower | 0.152708 | 0.152708 | 0.152708 | 1.3e-09 | ok |
| conf - perf: CI upper | 0.484182 | 0.484182 | 0.484182 | 5.9e-10 | ok |
| conf - perf: tau2 | 0.0425759 | 0.0425759 | 0.0425759 | 6.2e-10 | ok |
| QE (residual heterogeneity, 45 df) | 334.836 | 334.836 | 334.836 | 4.0e-13 | ok |
| QM (test of the six correlations) | 412.071 | 412.071 | 412.071 | 2.4e-07 | ok |
| Log-likelihood | 10.3645 | 10.3645 | 10.3645 | 5.3e-15 | ok |
| AIC | 3.27104 | 3.27104 | 3.27104 | 1.6e-14 | ok |
| k (rows used) | 51 | 51 | 51 | 0 | ok |

### Pooled correlations: fixed effects

| Pooled correlations: fixed effects | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog - asom: estimate | 0.560237 | 0.560237 | 0.560237 | 2.2e-16 | ok |
| acog - asom: standard error | 0.0256662 | 0.0256662 | 0.0256662 | 4.2e-17 | ok |
| acog - conf: estimate | -0.499052 | -0.499052 | -0.499052 | 2.8e-16 | ok |
| acog - conf: standard error | 0.0288651 | 0.0288651 | 0.0288651 | 5.2e-17 | ok |
| acog - perf: estimate | -0.250795 | -0.250795 | -0.250795 | 2.2e-16 | ok |
| acog - perf: standard error | 0.0309173 | 0.0309173 | 0.0309173 | 2.4e-17 | ok |
| asom - conf: estimate | -0.506743 | -0.506743 | -0.506743 | 2.2e-16 | ok |
| asom - conf: standard error | 0.0303435 | 0.0303435 | 0.0303435 | 2.8e-17 | ok |
| asom - perf: estimate | -0.350653 | -0.350653 | -0.350653 | 8.3e-16 | ok |
| asom - perf: standard error | 0.0323639 | 0.0323639 | 0.0323639 | 2.8e-17 | ok |
| conf - perf: estimate | 0.616821 | 0.616821 | 0.616821 | 5.6e-16 | ok |
| conf - perf: standard error | 0.0266617 | 0.0266617 | 0.0266617 | 1.4e-17 | ok |
| Log-likelihood | -95.2676 | -95.2676 | -95.2676 | 7.1e-14 | ok |

### The pooled 4 x 4 correlation matrix (16 elements)

| The pooled 4 x 4 correlation matrix (16 elements) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| R[acog, acog] | 1 | 1 | 1 | 0 | ok |
| R[asom, acog] | 0.53524 | 0.53524 | 0.53524 | 2.4e-10 | ok |
| R[conf, acog] | -0.456417 | -0.456417 | -0.456417 | 3.3e-11 | ok |
| R[perf, acog] | -0.0868338 | -0.0868338 | -0.0868338 | 1.7e-10 | ok |
| R[acog, asom] | 0.53524 | 0.53524 | 0.53524 | 2.4e-10 | ok |
| R[asom, asom] | 1 | 1 | 1 | 0 | ok |
| R[conf, asom] | -0.463482 | -0.463482 | -0.463482 | 4.5e-11 | ok |
| R[perf, asom] | -0.155832 | -0.155832 | -0.155832 | 3.1e-10 | ok |
| R[acog, conf] | -0.456417 | -0.456417 | -0.456417 | 3.3e-11 | ok |
| R[asom, conf] | -0.463482 | -0.463482 | -0.463482 | 4.5e-11 | ok |
| R[conf, conf] | 1 | 1 | 1 | 0 | ok |
| R[perf, conf] | 0.318445 | 0.318445 | 0.318445 | 3.4e-10 | ok |
| R[acog, perf] | -0.0868338 | -0.0868338 | -0.0868338 | 1.7e-10 | ok |
| R[asom, perf] | -0.155832 | -0.155832 | -0.155832 | 3.1e-10 | ok |
| R[conf, perf] | 0.318445 | 0.318445 | 0.318445 | 3.4e-10 | ok |
| R[perf, perf] | 1 | 1 | 1 | 0 | ok |

### matreg() with V from the meta-analysis

| matreg() with V from the meta-analysis | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog: coefficient | 0.0940492 | 0.0940492 | 0.0940492 | 2.4e-10 | ok |
| acog: standard error | 0.202472 | 0.202472 | 0.202472 | 6.2e-10 | ok |
| acog: test statistic | 0.464504 | 0.464504 | 0.464504 | 2.4e-10 | ok |
| acog: p value | 0.642286 | 0.642286 | 0.642286 | 1.7e-10 | ok |
| acog: CI lower | -0.302789 | -0.302789 | -0.302789 | 9.7e-10 | ok |
| acog: CI upper | 0.490888 | 0.490888 | 0.490888 | 1.4e-09 | ok |
| asom: coefficient | -0.0492655 | -0.0492655 | -0.0492655 | 4.9e-10 | ok |
| asom: standard error | 0.155077 | 0.155077 | 0.155077 | 2.0e-09 | ok |
| asom: test statistic | -0.317684 | -0.317684 | -0.317684 | 7.2e-09 | ok |
| asom: p value | 0.750725 | 0.750725 | 0.750725 | 5.5e-09 | ok |
| asom: CI lower | -0.353211 | -0.353211 | -0.353211 | 3.4e-09 | ok |
| asom: CI upper | 0.25468 | 0.25468 | 0.25468 | 4.4e-09 | ok |
| conf: coefficient | 0.338537 | 0.338537 | 0.338537 | 6.8e-10 | ok |
| conf: standard error | 0.128347 | 0.128347 | 0.128347 | 3.8e-10 | ok |
| conf: test statistic | 2.63767 | 2.63767 | 2.63767 | 1.3e-08 | ok |
| conf: p value | 0.00834789 | 0.00834789 | 0.00834789 | 3.2e-10 | ok |
| conf: CI lower | 0.0869811 | 0.0869811 | 0.0869811 | 1.4e-09 | ok |
| conf: CI upper | 0.590093 | 0.590093 | 0.590093 | 6.3e-11 | ok |
| R2 | 0.107316 | 0.107316 | 0.107316 | 2.3e-10 | ok |
| QM (3 df) | 16.3067 | 16.3067 | 16.3067 | 9.8e-08 | ok |
| p value of QM | 0.000981049 | 0.000981049 | 0.000981049 | 4.6e-11 | ok |
| vcov of the coefficients [acog, acog] | 0.040995 | 0.040995 | 0.040995 | 2.5e-10 | ok |
| vcov of the coefficients [acog, asom] | -0.0205635 | -0.0205635 | -0.0205635 | 3.3e-10 | ok |
| vcov of the coefficients [acog, conf] | 0.0114381 | 0.0114381 | 0.0114381 | 7.1e-11 | ok |
| vcov of the coefficients [asom, asom] | 0.0240489 | 0.0240489 | 0.0240489 | 6.1e-10 | ok |
| vcov of the coefficients [asom, conf] | 0.00418023 | 0.00418023 | 0.00418023 | 9.6e-11 | ok |
| vcov of the coefficients [conf, conf] | 0.016473 | 0.016473 | 0.016473 | 9.7e-11 | ok |

### matreg() treating R as one sample (n = 1000)

| matreg() treating R as one sample (n = 1000) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog: coefficient | 0.0940492 | 0.0940492 | 0.0940492 | 2.4e-10 | ok |
| acog: standard error | 0.0368817 | 0.0368817 | 0.0368817 | 8.7e-13 | ok |
| acog: test statistic | 2.55003 | 2.55003 | 2.55003 | 6.4e-09 | ok |
| acog: p value | 0.0109201 | 0.0109201 | 0.0109201 | 2.0e-10 | ok |
| acog: CI lower | 0.0216746 | 0.0216746 | 0.0216746 | 2.4e-10 | ok |
| acog: CI upper | 0.166424 | 0.166424 | 0.166424 | 2.4e-10 | ok |
| asom: coefficient | -0.0492655 | -0.0492655 | -0.0492655 | 4.9e-10 | ok |
| asom: standard error | 0.037034 | 0.037034 | 0.037034 | 1.2e-12 | ok |
| asom: test statistic | -1.33028 | -1.33028 | -1.33028 | 1.3e-08 | ok |
| asom: p value | 0.183731 | 0.183731 | 0.183731 | 4.4e-09 | ok |
| asom: CI lower | -0.121939 | -0.121939 | -0.121939 | 4.9e-10 | ok |
| asom: CI upper | 0.023408 | 0.023408 | 0.023408 | 5.0e-10 | ok |
| conf: coefficient | 0.338537 | 0.338537 | 0.338537 | 6.8e-10 | ok |
| conf: standard error | 0.0351582 | 0.0351582 | 0.0351582 | 4.5e-12 | ok |
| conf: test statistic | 9.62896 | 9.62896 | 9.62896 | 2.0e-08 | ok |
| conf: p value | 4.80495e-21 | 4.80495e-21 | 4.80495e-21 | 8.8e-28 | ok |
| conf: CI lower | 0.269545 | 0.269545 | 0.269545 | 6.9e-10 | ok |
| conf: CI upper | 0.40753 | 0.40753 | 0.40753 | 6.7e-10 | ok |
| R2 | 0.107316 | 0.107316 | 0.107316 | 2.3e-10 | ok |
| Adjusted R2 | 0.10463 | 0.10463 | 0.10463 | 2.3e-10 | ok |
| F (3 and 997 df) | 39.9522 | 39.9522 | 39.9522 | 9.7e-08 | ok |
| p value of F | 2.20461e-24 | 2.20461e-24 | 2.20461e-24 | 2.8e-31 | ok |
| vcov of the coefficients [acog, acog] | 0.00136026 | 0.00136026 | 0.00136026 | 6.4e-14 | ok |
| vcov of the coefficients [acog, asom] | -0.000560777 | -0.000560777 | -0.000560777 | 4.0e-13 | ok |
| vcov of the coefficients [acog, conf] | 0.000360934 | 0.000360934 | 0.000360934 | 1.4e-13 | ok |
| vcov of the coefficients [asom, asom] | 0.00137152 | 0.00137152 | 0.00137152 | 8.5e-14 | ok |
| vcov of the coefficients [asom, conf] | 0.000379725 | 0.000379725 | 0.000379725 | 1.0e-13 | ok |
| vcov of the coefficients [conf, conf] | 0.0012361 | 0.0012361 | 0.0012361 | 3.2e-13 | ok |

### Pooled Fisher z values behind the z route

| Pooled Fisher z values behind the z route | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog - asom: pooled z | 0.570139 | 0.570139 | 0.570139 | 4.1e-10 | ok |
| acog - asom: tau2 | 6.72209e-11 | 6.72366e-11 | 6.72197e-11 | 1.6e-14 | ok |
| acog - conf: pooled z | -0.462072 | -0.462072 | -0.462072 | 1.3e-10 | ok |
| acog - conf: tau2 | 0.00986639 | 0.00986639 | 0.00986639 | 3.1e-10 | ok |
| acog - perf: pooled z | -0.0979323 | -0.0979323 | -0.0979323 | 6.4e-11 | ok |
| acog - perf: tau2 | 0.14784 | 0.14784 | 0.14784 | 6.8e-09 | ok |
| asom - conf: pooled z | -0.47263 | -0.47263 | -0.47263 | 1.9e-09 | ok |
| asom - conf: tau2 | 0.0147394 | 0.0147394 | 0.0147394 | 2.2e-09 | ok |
| asom - perf: pooled z | -0.169942 | -0.169942 | -0.169942 | 5.6e-10 | ok |
| asom - perf: tau2 | 0.048136 | 0.048136 | 0.048136 | 2.6e-10 | ok |
| conf - perf: pooled z | 0.339274 | 0.339274 | 0.339274 | 1.5e-10 | ok |
| conf - perf: tau2 | 0.0598902 | 0.0598902 | 0.0598902 | 7.0e-10 | ok |
| Log-likelihood | 2.40174 | 2.40174 | 2.40174 | 8.5e-14 | ok |
| QM (test of the six pooled z values) | 240.673 | 240.673 | 240.673 | 1.5e-06 | DIFFERENCE over 1e-6 |

### Fisher z route: rcalc(rtoz) then matreg(ztor)

| Fisher z route: rcalc(rtoz) then matreg(ztor) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acog: coefficient | 0.0781931 | 0.0781931 | 0.0781931 | 3.7e-11 | ok |
| acog: standard error | 0.20476 | 0.20476 | 0.20476 | 4.1e-09 | ok |
| acog: test statistic | 0.381878 | 0.381878 | 0.381878 | 7.8e-09 | ok |
| acog: p value | 0.702552 | 0.702552 | 0.702552 | 5.8e-09 | ok |
| acog: CI lower | -0.323128 | -0.323128 | -0.323128 | 8.1e-09 | ok |
| acog: CI upper | 0.479515 | 0.479515 | 0.479515 | 8.0e-09 | ok |
| asom: coefficient | -0.0618449 | -0.0618449 | -0.0618449 | 1.8e-11 | ok |
| asom: standard error | 0.147176 | 0.147176 | 0.147176 | 5.1e-10 | ok |
| asom: test statistic | -0.420209 | -0.420209 | -0.420209 | 1.6e-09 | ok |
| asom: p value | 0.674333 | 0.674333 | 0.674333 | 1.2e-09 | ok |
| asom: CI lower | -0.350305 | -0.350305 | -0.350305 | 9.8e-10 | ok |
| asom: CI upper | 0.226616 | 0.226616 | 0.226616 | 1.0e-09 | ok |
| conf: coefficient | 0.333359 | 0.333359 | 0.333359 | 4.3e-11 | ok |
| conf: standard error | 0.128116 | 0.128116 | 0.128116 | 7.3e-10 | ok |
| conf: test statistic | 2.60201 | 2.60201 | 2.60201 | 1.5e-08 | ok |
| conf: p value | 0.0092678 | 0.0092678 | 0.0092678 | 4.1e-10 | ok |
| conf: CI lower | 0.0822567 | 0.0822567 | 0.0822567 | 1.5e-09 | ok |
| conf: CI upper | 0.584461 | 0.584461 | 0.584461 | 1.4e-09 | ok |
| R2 | 0.111728 | 0.111728 | 0.111728 | 9.7e-11 | ok |
| QM (3 df) | 16.3018 | 16.3018 | 16.3018 | 1.3e-07 | ok |
| p value of QM | 0.000983327 | 0.000983327 | 0.000983327 | 5.8e-11 | ok |
| vcov of the coefficients [acog, acog] | 0.0419265 | 0.0419265 | 0.0419265 | 1.7e-09 | ok |
| vcov of the coefficients [acog, asom] | -0.0196501 | -0.0196501 | -0.0196501 | 6.5e-10 | ok |
| vcov of the coefficients [acog, conf] | 0.0115506 | 0.0115506 | 0.0115506 | 5.0e-10 | ok |
| vcov of the coefficients [asom, asom] | 0.0216609 | 0.0216609 | 0.0216609 | 1.5e-10 | ok |
| vcov of the coefficients [asom, conf] | 0.00356224 | 0.00356224 | 0.00356224 | 2.4e-10 | ok |
| vcov of the coefficients [conf, conf] | 0.0164136 | 0.0164136 | 0.0164136 | 1.9e-10 | ok |

### Figure

Left: the six pooled correlations with 95% confidence intervals. Right: the standardized regression coefficients for performance, with the uncertainty of the pooled
correlations carried through (filled squares) and with the matrix treated as one large sample (open circles, dotted). Each panel is written for this page with base graphics (R), matplotlib (Python) and CairoMakie (Julia).

**R**

![Pooled correlations and regression coefficients, R](fig_matreg-craft2003_R.png)

**Python**

![Pooled correlations and regression coefficients, Python](fig_matreg-craft2003_Python.png)

**Julia**

![Pooled correlations and regression coefficients, Julia](fig_matreg-craft2003_Julia.png)

## Compared with R

The tables above set the R value beside the Python and Julia value for 164 quantities. The largest absolute difference from R in any of them is 1.5e-06;
1 quantity differs by more than the absolute tolerance of 1e-6 used in the check column. It is the QM statistic of the pooled Fisher z fit (about 240.67, absolute difference 1.5e-06, relative difference about 6e-09); the QM of the raw-correlation fit (about 412) differs by 2.4e-07. The larger differences all occur in rows that depend on the variance components fitted by `rma.mv`. We suspect the optimisers (each language runs its own) because the fixed-effects fit and `matreg` given the same matrix agree to near machine precision, but we did not test this, for example by feeding the same variance components to all three languages, so the cause is not established. Every value was written by the scripts in this folder to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Stage one.** The two anxiety measures correlate positively with each other (0.54), and both correlate negatively with self-confidence (-0.46 and -0.46). Of the three links to performance, only the correlation with self-confidence is
  clearly away from zero (0.32); the anxiety correlations with performance are small and their intervals contain zero. The between-study variance is largest for the cognitive anxiety - performance pair (tau2 = 0.134): studies disagree most about that link.
- **Stage two.** In the joint regression only self-confidence has a coefficient clearly away from zero (0.34, p = 0.0083); the coefficients of cognitive and somatic anxiety (0.09 and -0.05) are not distinguishable from zero. Taken together the three predictors
  explain about 11 percent of the variance in performance (R2 = 0.107). Anxiety adds little once confidence is in the model, partly because the predictors are strongly correlated with each other.
- **Why carrying V matters.** Treating the pooled matrix as one sample of 1000 gives standard errors of 0.037, 0.037 and 0.035, between 3.7 and 5.5 times too small (per coefficient: 5.5, 4.2 and 3.7) compared with 0.202, 0.155 and 0.128 when the sampling and between-study uncertainty of the pooled correlations are propagated. In that version cognitive anxiety looks
  significant (p = 0.011); with V it does not. The estimates themselves are identical, because they are the same function of the same matrix; only the uncertainty differs. The sample size in that call is an arbitrary choice, which is the point: `V` replaces it with the real uncertainty.
- **Raw correlations or Fisher z.** Pooling on the z scale and converting back gives similar coefficients (0.078, -0.062, 0.333); the small difference is the usual one between the two scales.
- **Small data.** 10 studies and six pooled correlations make for imprecise between-study variances. The unstructured version (`struct = "UN"`, 21 variance parameters) converges in all three languages here and gives pooled correlations close to the DIAG fit, but the data hardly support that many parameters; read the estimated correlations among the random effects with caution.
- **Not yet available.** Tested in all three languages (table below): everything used on this page works in R, Python and Julia. One call style is missing from two of them. Giving a single predictor as a bare name (`x = "conf"`) works in R, but fails in Python and in Julia: Python reads the string as
  separate letters and says it cannot find the variables "o, n, f"; Julia stops with an error from `round`. Putting the single name in a vector or list (`x = ["conf"]`, `c("conf")` in R) works in all three. The formula form, positions, a fixed-effects matrix, `predict` on the fitted regression and the unstructured fit all work in the three languages.

| Check | R | Python | Julia | Result |
|---|---|---|---|---|
| `perf ~ acog + asom + conf` as the first argument | runs | runs | runs | all three agree, largest difference 6.8e-10 |
| a single predictor given as a bare name, `x = "conf"` | runs | fails | fails | see the note below |
| a single predictor given inside a vector or list, `x = ["conf"]` | runs | runs | runs | all three agree, largest difference 3.4e-10 |
| variables given by position, `y = 4, x = 1:3` | runs | runs | runs | all three agree, largest difference 6.8e-10 |
| regression built from the fixed-effects pooled matrix | runs | runs | runs | all three agree, largest difference 1.2e-15 |
| `predict()` on the fitted regression at `newmods = (0, 0, 1)` | runs | runs | runs | all three agree, largest difference 6.8e-10 |
| pooled correlations with unstructured random effects, `struct = "UN"` (21 variance parameters) | runs | runs | runs | all three agree, largest difference 5.2e-08 |

The data set is `dat.craft2003` from the metadat package. The analysis, code, text and figures on this page were written for this project; no external page was used as a reference.
