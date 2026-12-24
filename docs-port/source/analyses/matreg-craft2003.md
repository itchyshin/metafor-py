# Regression from pooled correlation matrices

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Regression from pooled correlation matrices</p>
```

R functions used here: [`matreg`](https://wviechtb.github.io/metafor/reference/matreg.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 164 values, 1 of them above the tolerance of the check (largest difference 1.5e-06). The recorded reason is on the [details page](../r-check/analyses/matreg-craft2003.md).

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

## Code

1. Call `rcalc` with the formula `ri ~ var1 + var2 | study` and the sample size column. It returns a data set with one row per correlation (`yi`, and a label
   `var1.var2` for the pair) and the covariance matrix `V` of all of them, including the covariances between correlations of the same study.
2. Pool the six correlation types with `rma.mv`: the pair label is the only moderator (no intercept), so each pair gets its own pooled value, and
   `random = ~ var1.var2 | study` with `struct = "DIAG"` gives each pair its own between-study variance. A fixed-effects fit is shown for comparison.
3. Arrange the six pooled values as a 4 x 4 matrix with `vec2mat` (the lower triangle is filled column by column, which is the order of the pair labels) and name the rows.
4. Call `matreg` to regress `perf` on `acog`, `asom` and `conf`. Passing `V = vcov(res)` carries the uncertainty of the pooled correlations into the standard errors.
5. For contrast, call `matreg` again with `n = 1000` instead of `V`, which treats the matrix as if it came from one sample.
6. Repeat the pooling on Fisher z values (`rtoz = TRUE`) and let `matreg(ztor = TRUE)` convert back to correlations.
7. Draw the pooled correlations and the two sets of regression coefficients.

```python
# Pooling correlations from 10 studies, then regressing performance on anxiety and confidence
import numpy as np
import pandas as pd
import metafor as mf

d = pd.DataFrame(mf.load_dataset("dat.craft2003"))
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

Idioms differ. In Python the formula is a string and the sample size column is named with a string (`ni="ni"`), the 4 x 4 matrix is passed together with its
names as a tuple `(matrix, names)`, and `matreg` returns a dictionary whose `"tab"` entry holds the coefficient table. R reads all of this from the formula and the row names of the matrix.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res)
print(res_fe)
print(mr)
print(mr_n)
print(resz)
print(mrz)
```

What the code prints with those lines added:

```text
Multivariate Meta-Analysis Model (k = 51; method: REML)

Variance Components:

outer factor: study     (nlvls = 9)
inner factor: var1.var2 (nlvls = 6)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    0.0000  0.0000      9     no  acog.asom 
tau^2.2    0.0076  0.0873      8     no  acog.conf 
tau^2.3    0.1336  0.3655      9     no  acog.perf 
tau^2.4    0.0113  0.1064      8     no  asom.conf 
tau^2.5    0.0516  0.2271      9     no  asom.perf 
tau^2.6    0.0426  0.2063      8     no  conf.perf 

Test for Residual Heterogeneity:
QE(df = 45) = 334.8358, p-val < .0001

Test of Moderators (coefficients 1:6):
QM(df = 6) = 412.0714, p-val < .0001

Model Results:

                    estimate      se     zval    pval    ci.lb    ci.ub      
var1.var2acog.asom    0.5352  0.0288  18.5996  <.0001   0.4788   0.5916  *** 
var1.var2acog.conf   -0.4564  0.0462  -9.8696  <.0001  -0.5471  -0.3658  *** 
var1.var2acog.perf   -0.0868  0.1294  -0.6710  0.5022  -0.3405   0.1668      
var1.var2asom.conf   -0.4635  0.0516  -8.9787  <.0001  -0.5647  -0.3623  *** 
var1.var2asom.perf   -0.1558  0.0875  -1.7804  0.0750  -0.3274   0.0157    . 
var1.var2conf.perf    0.3184  0.0846   3.7659  0.0002   0.1527   0.4842  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 51; method: FE)

Variance Components: none

Test for Residual Heterogeneity:
QE(df = 45) = 334.8358, p-val < .0001

Test of Moderators (coefficients 1:6):
QM(df = 6) = 1199.3003, p-val < .0001

Model Results:

                    estimate      se      zval    pval    ci.lb    ci.ub      
var1.var2acog.asom    0.5602  0.0257   21.8278  <.0001   0.5099   0.6105  *** 
var1.var2acog.conf   -0.4991  0.0289  -17.2891  <.0001  -0.5556  -0.4425  *** 
var1.var2acog.perf   -0.2508  0.0309   -8.1118  <.0001  -0.3114  -0.1902  *** 
var1.var2asom.conf   -0.5067  0.0303  -16.7002  <.0001  -0.5662  -0.4473  *** 
var1.var2asom.perf   -0.3507  0.0324  -10.8347  <.0001  -0.4141  -0.2872  *** 
var1.var2conf.perf    0.6168  0.0267   23.1351  <.0001   0.5646   0.6691  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


      estimate      se     zval    pval    ci.lb   ci.ub     
acog    0.0940  0.2025   0.4645  0.6423  -0.3028  0.4909     
asom   -0.0493  0.1551  -0.3177  0.7507  -0.3532  0.2547     
conf    0.3385  0.1283   2.6377  0.0083   0.0870  0.5901  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


      estimate      se     tval   df    pval    ci.lb   ci.ub      
acog    0.0940  0.0369   2.5500  997  0.0109   0.0217  0.1664    * 
asom   -0.0493  0.0370  -1.3303  997  0.1837  -0.1219  0.0234      
conf    0.3385  0.0352   9.6290  997  <.0001   0.2695  0.4075  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 51; method: REML)

Variance Components:

outer factor: study     (nlvls = 9)
inner factor: var1.var2 (nlvls = 6)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    0.0000  0.0000      9     no  acog.asom 
tau^2.2    0.0099  0.0993      8     no  acog.conf 
tau^2.3    0.1478  0.3845      9     no  acog.perf 
tau^2.4    0.0147  0.1214      8     no  asom.conf 
tau^2.5    0.0481  0.2194      9     no  asom.perf 
tau^2.6    0.0599  0.2447      8     no  conf.perf 

Test for Residual Heterogeneity:
QE(df = 45) = 272.3337, p-val < .0001

Test of Moderators (coefficients 1:6):
QM(df = 6) = 240.6726, p-val < .0001

Model Results:

                    estimate      se     zval    pval    ci.lb    ci.ub      
var1.var2acog.asom    0.5701  0.0412  13.8302  <.0001   0.4893   0.6509  *** 
var1.var2acog.conf   -0.4621  0.0570  -8.1089  <.0001  -0.5738  -0.3504  *** 
var1.var2acog.perf   -0.0979  0.1389  -0.7053  0.4806  -0.3701   0.1742      
var1.var2asom.conf   -0.4726  0.0631  -7.4917  <.0001  -0.5963  -0.3490  *** 
var1.var2asom.perf   -0.1699  0.0879  -1.9339  0.0531  -0.3422   0.0023    . 
var1.var2conf.perf    0.3393  0.0992   3.4218  0.0006   0.1449   0.5336  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


      estimate      se     zval    pval    ci.lb   ci.ub     
acog    0.0782  0.2048   0.3819  0.7026  -0.3231  0.4795     
asom   -0.0618  0.1472  -0.4202  0.6743  -0.3503  0.2266     
conf    0.3334  0.1281   2.6020  0.0093   0.0823  0.5845  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

Why 9 rows are left out when only 6 correlations are missing: the model drops every row whose value or covariance entries are missing. The 6 missing correlations account for 6 rows.

The pooled correlation matrix (R values):

| | acog | asom | conf | perf |
|---|---|---|---|---|
| **acog** | 1.000 | 0.535 | -0.456 | -0.087 |
| **asom** | 0.535 | 1.000 | -0.463 | -0.156 |
| **conf** | -0.456 | -0.463 | 1.000 | 0.318 |
| **perf** | -0.087 | -0.156 | 0.318 | 1.000 |

### rcalc(): the data set and the covariance matrix V

| rcalc(): the data set and the covariance matrix V | Python |
|---|---|
| Rows (6 correlations per study, 10 studies) | 60 |
| Correlations missing | 6 |
| Sum of all non-missing elements of V | 0.845683 |
| Sum of the diagonal of V (non-missing) | 1.02889 |

### Figure

Left: the six pooled correlations with 95% confidence intervals. Right: the standardized regression coefficients for performance, with the uncertainty of the pooled
correlations carried through (filled squares) and with the matrix treated as one large sample (open circles, dotted). Each panel is written for this page with matplotlib.

![Pooled correlations and regression coefficients, Python](matreg-craft2003_files/fig_matreg-craft2003_Python.png)

## How to read this

The two anxiety measures correlate positively with each other (0.54), and both correlate negatively with self-confidence (-0.46 and -0.46). Of the three links to performance, only the correlation with self-confidence is clearly away from zero (0.32); the anxiety correlations with performance are small and their intervals contain zero. The between-study variance is largest for the cognitive anxiety - performance pair (tau2 = 0.134): studies disagree most about that link. In the joint regression only self-confidence has a coefficient clearly away from zero (0.34, p = 0.0083); the coefficients of cognitive and somatic anxiety (0.09 and -0.05) are not distinguishable from zero. Taken together the three predictors explain about 11 percent of the variance in performance (R2 = 0.107). Anxiety adds little once confidence is in the model, partly because the predictors are strongly correlated with each other.

Wolfgang Viechtbauer's reference pages for the functions used here: [`matreg`](https://wviechtb.github.io/metafor/reference/matreg.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
