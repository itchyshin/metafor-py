# Weights in models fitted with rma.mv()

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Weights in models fitted with rma.mv()</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models).

Checked against R <code>metafor</code> 5.3-4: 19 values, largest difference 5.2e-08. [Details](../r-check/notes/weights-in-rma-mv-models.md)

## Description

Meta-analysis rests on weighting: precise estimates count for more than imprecise ones. For a set of independent estimates, as handled by `rma()`, the rule is simple and every textbook gives it. In the more general models fitted by `rma.mv()`, with several random effects or correlated sampling errors, an estimate no longer has a weight of its own: the model produces a whole weight matrix, and the "weight" of one estimate is a row sum of it. This page works through both cases and shows that the matrix route reproduces the model estimate exactly.

Part 1 uses the 13 BCG vaccine trials (`dat.bcg`, log risk ratios) and compares the weights of an equal-effects and a random-effects model in a forest plot. Part 2 uses the 56 effect sizes from schools nested in districts (`dat.konstantopoulos2011`) and a multilevel model with random effects for districts and for schools within districts.

## Code

1. Turn the 13 BCG trials into log risk ratios, fit an equal-effects and a random-effects model with `rma()` and read off the weights with `weights()` (percent of the total).
2. Rebuild the random-effects weights by hand (inverse of tau^2 plus the sampling variance, rescaled to percent), check that their weighted mean is the model estimate, and draw a forest plot with the two weight columns and the two pooled estimates.
3. Fit the multilevel model with `rma.mv()` and show that the same shortcut, with the inverse of sigma^2.1 + sigma^2.2 + v_i as weights, misses the model estimate.
4. Obtain the marginal covariance matrix M (`vcov(type = "obs")`) and the weight matrix W (`weights(type = "matrix")`), confirm that W is the inverse of M, and recover the estimate and its standard error by generalized least squares.
5. Take the row sums of W as effective weights (`weights(type = "rowsum")` gives them in percent) and compare the total weight each district receives with the shortcut weights.

```python
# Study weights for independent and for dependent effect sizes: BCG vaccine trials, then schools nested in districts
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

## Part A: 13 independent log risk ratios
raw = mf.load_dataset("dat.bcg")
bcg = mf.escalc("RR", ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])
yi, vi = np.asarray(bcg["yi"], float), np.asarray(bcg["vi"], float)
label = [f"{a}, {y}" for a, y in zip(raw["author"], raw["year"])]
fit_fe = mf.rma(yi, sei=np.sqrt(vi), method="EE")
fit_re = mf.rma(yi, sei=np.sqrt(vi), method="REML")
pct_fe = np.asarray(mf.weights(fit_fe), float)          # percent of the total weight
pct_re = np.asarray(mf.weights(fit_re), float)

# By hand: add tau^2 to each sampling variance, invert, rescale to percent
v_tot = vi + fit_re.tau2
pct_hand = 100 * (1 / v_tot) / np.sum(1 / v_tot)
print(np.allclose(pct_hand, pct_re))
manual_re = np.average(yi, weights=1 / v_tot)           # the random-effects estimate
print(manual_re, fit_re.beta)

# Forest plot: weight columns on the left, both pooled estimates at the bottom
mf.forest(yi, vi=vi, slab=label, xlim=(-11, 4), ylim=(-3.5, 16), atransf=np.exp, at=np.log([0.1, 0.25, 0.5, 1, 2]),
          xlab="Risk ratio (log scale)", ilab=np.column_stack([[f"{w:.1f}" for w in pct_re], [f"{w:.1f}" for w in pct_fe]]),
          ilab_lab=["RE (%)", "EE (%)"], ilab_xpos=[-6.2, -4.7])
mf.addpoly(fit_re, row=-1.5, mlab="Random effects")
mf.addpoly(fit_fe, row=-2.5, mlab="Equal effects")
plt.gcf().set_size_inches(9, 5.5); plt.savefig("weights-forest_Python.png", dpi=200); plt.close("all")

## Part B: 56 dependent effect sizes, schools nested in districts
sch = mf.load_dataset("dat.konstantopoulos2011")
yi2, vi2 = sch["yi"].to_numpy(float), sch["vi"].to_numpy(float)
fit_ml = mf.rma_mv(yi2, vi2, random=["~ 1 | district/school"], data=sch)
print(fit_ml)

# The same shortcut as above (total variance of each estimate) does not give the model estimate
w_short = 1 / (vi2 + fit_ml.sigma2.sum())
naive_beta = np.average(yi2, weights=w_short)
print(naive_beta, fit_ml.beta)

# Marginal covariance matrix M and its inverse W, first four estimates (all in district 11)
M = np.asarray(mf.vcov(fit_ml, type="obs"), float)
W = mf.weights(fit_ml, type="matrix")[0]                # returned together with the row labels
print(np.allclose(W, np.linalg.inv(M)))
print(np.round(M[:4, :4], 3))
print(np.round(W[:4, :4], 3))

# Generalized least squares written out, with the standard error from sum(W)
X = np.asarray(mf.model_matrix(fit_ml), float)
gls = np.linalg.solve(X.T @ W @ X, X.T @ (W @ yi2))
gls_se = np.sqrt(1 / W.sum())
print(gls, gls_se, fit_ml.se)

# Effective weights: row sums of W, in percent
eff = W.sum(axis=1)
pct_eff = 100 * eff / eff.sum()
wr = np.asarray(mf.weights(fit_ml, type="rowsum"), float)
print(np.allclose(pct_eff, wr))
rowsum_beta = np.average(yi2, weights=eff)

# Total weight per district: effective weights versus the shortcut weights
dist = sch["district"].to_numpy()
share_gls = pd.Series(pct_eff).groupby(dist).sum()
share_naive = pd.Series(100 * w_short / w_short.sum()).groupby(dist).sum()
print(pd.DataFrame({"naive": share_naive, "effective": share_gls}).round(1))
```

In Python `weights(fit_ml, type = "matrix")` returns the matrix together with the row labels, so the matrix is the first element of the result.

## Output

What the code above prints:

```text
True
-0.714532348365101 [-0.71453235]

Multivariate Meta-Analysis Model (k = 56; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed           factor 
sigma^2.1  0.0651  0.2551     11     no         district 
sigma^2.2  0.0327  0.1809     56     no  district/school 

Test for Heterogeneity:
Q(df = 55) = 578.8640, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.1847  0.0846  2.1845  0.0289  0.0190  0.3504  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

0.12759702060036587 [0.18471316]
True
[[0.216 0.065 0.065 0.065]
 [0.065 0.216 0.065 0.065]
 [0.065 0.065 0.242 0.065]
 [0.065 0.065 0.065 0.242]]
[[ 5.533 -1.102 -0.939 -0.939]
 [-1.102  5.533 -0.939 -0.939]
 [-0.939 -0.939  4.857 -0.801]
 [-0.939 -0.939 -0.801  4.857]]
[0.18471316] 0.08455591875843615 [0.08455592]
True
     naive  effective
11     3.7        6.8
12     7.3        9.2
18     5.1        8.5
27     7.9        9.5
56     7.9        9.5
58    20.7       10.3
71     5.7        8.9
86    17.0       10.3
91    11.6        9.9
108    8.2        9.2
644    4.8        7.8
```

## Results

| Trial | EE weight (percent) | RE weight (percent) |
|---|---|---|
| Aronson, 1948 | 0.5 | 5.1 |
| Ferguson & Simes, 1949 | 0.8 | 6.4 |
| Rosenthal et al, 1960 | 0.4 | 4.4 |
| Hart & Sutherland, 1977 | 8.2 | 9.7 |
| Frimodt-Moller et al, 1973 | 3.2 | 8.9 |
| Stein & Aronson, 1953 | 23.8 | 10.1 |
| Vandiviere et al, 1973 | 0.7 | 6.0 |
| TPT Madras, 1980 | 41.4 | 10.2 |
| Coetzee & Berjak, 1968 | 2.9 | 8.7 |
| Rosenthal et al, 1961 | 2.2 | 8.4 |
| Comstock et al, 1974 | 13.2 | 9.9 |
| Comstock & Webster, 1969 | 0.3 | 3.8 |
| Comstock et al, 1976 | 2.3 | 8.4 |

| 1 | 2 | 3 | 4 |
|---|---|---|---|
| 0.216 | 0.065 | 0.065 | 0.065 |
| 0.065 | 0.216 | 0.065 | 0.065 |
| 0.065 | 0.065 | 0.242 | 0.065 |
| 0.065 | 0.065 | 0.065 | 0.242 |

| 1 | 2 | 3 | 4 |
|---|---|---|---|
| 5.533 | -1.102 | -0.939 | -0.939 |
| -1.102 | 5.533 | -0.939 | -0.939 |
| -0.939 | -0.939 | 4.857 | -0.801 |
| -0.939 | -0.939 | -0.801 | 4.857 |

| District | Naive share (percent) | Share from the row sums of W (percent) |
|---|---|---|
| 11 | 3.7 | 6.8 |
| 12 | 7.3 | 9.2 |
| 18 | 5.1 | 8.5 |
| 27 | 7.9 | 9.5 |
| 56 | 7.9 | 9.5 |
| 58 | 20.7 | 10.3 |
| 71 | 5.7 | 8.9 |
| 86 | 17.0 | 10.3 |
| 91 | 11.6 | 9.9 |
| 108 | 8.2 | 9.2 |
| 644 | 4.8 | 7.8 |

### Independent estimates: BCG trials, rma()

| Independent estimates: BCG trials, rma() | Python |
|---|---|
| Equal-effects estimate (log risk ratio) | -0.430285 |
| Equal-effects standard error | 0.0404988 |
| Random-effects estimate (log risk ratio) | -0.714532 |
| Random-effects standard error | 0.179782 |
| tau^2 (REML) | 0.313243 |
| Weighted mean with weights 1 / (tau^2 + v_i) | -0.714532 |
| Share of weight held by the three largest studies, EE (percent) | 78.3663 |
| Share of weight held by the three largest studies, RE (percent) | 30.2102 |
| Equal-effects weights, all 13 trials (percent) | 13 values |
| Random-effects weights, all 13 trials (percent) | 13 values |


## How to read this

The three most precise trials hold 78.4 percent of the total weight, and one trial alone (TPT Madras) holds 41.4 percent. Because that trial has a risk ratio near 1, it pulls the equal-effects pooled risk ratio towards 1 (0.65). With tau^2 = 0.313, much larger than most sampling variances, adding it to every variance makes the weights more alike: the same three trials now hold 30.2 percent, the smallest trials keep a few percent each, and the pooled risk ratio moves to 0.49. The weighted mean with weights 1 / (tau^2 + v_i) returns the model estimate (-0.714532 against -0.714532). Weights 1 / (sigma^2.1 + sigma^2.2 + v_i) give 0.1276, but the model estimate is 0.1847. The diagonal of M does equal sigma^2.1 + sigma^2.2 + v_i, but M also has non-zero off-diagonal elements equal to sigma^2.1 inside every district, because estimates from the same district share the district effect.


## Figures

![Forest plot of the BCG trials with equal-effects and random-effects weights, drawn in Python](weights-in-rma-mv-models_files/weights-forest_Python.png)

The figure shows the trials, their weights and the pooled estimates.

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models).

## Not yet available

Two small differences remain. The original page drew a heading over the weight columns with low-level text and line commands; here the two weight columns carry only their own labels (`ilab.lab`) and no joint heading is drawn. In Python the matrix from `weights(type = "matrix")` comes with the row labels (see above), unlike in R, where it is the matrix alone.

## Credit

Inspired by the "Weights in Models Fitted with the rma.mv() Function" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models](https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models), which covers the same topic for R.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
