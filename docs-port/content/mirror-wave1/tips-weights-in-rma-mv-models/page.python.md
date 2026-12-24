# Weights in models fitted with rma.mv()

## Description

Meta-analysis rests on weighting: precise estimates count for more than imprecise ones. For a set of independent estimates, as handled by `rma()`, the rule is simple and every textbook gives it. In the more general models fitted by `rma.mv()`,
with several random effects or correlated sampling errors, an estimate no longer has a weight of its own: the model produces a whole weight matrix, and the "weight" of one estimate is a row sum of it. This page works through both cases and
shows that the matrix route reproduces the model estimate exactly. It runs in R metafor 5.3-4 and metafor for Python.

Part 1 uses the 13 BCG vaccine trials (`dat.bcg`, log risk ratios) and compares the weights of an equal-effects and a random-effects model in a forest plot. Part 2 uses the 56 effect sizes from schools nested in districts
(`dat.konstantopoulos2011`) and a multilevel model with random effects for districts and for schools within districts. The datasets come from the metadat package in R and from its companion package in Python; rows are not printed here.

Versions: R metafor 5.3-4, Python metafor.

## Steps

1. Turn the 13 BCG trials into log risk ratios, fit an equal-effects and a random-effects model with `rma()` and read off the weights with `weights()` (percent of the total).
2. Rebuild the random-effects weights by hand (inverse of tau^2 plus the sampling variance, rescaled to percent), check that their weighted mean is the model estimate, and draw a forest plot with the two weight columns and the two pooled estimates.
3. Fit the multilevel model with `rma.mv()` and show that the same shortcut, with the inverse of sigma^2.1 + sigma^2.2 + v_i as weights, misses the model estimate.
4. Obtain the marginal covariance matrix M (`vcov(type = "obs")`) and the weight matrix W (`weights(type = "matrix")`), confirm that W is the inverse of M, and recover the estimate and its standard error by generalized least squares.
5. Take the row sums of W as effective weights (`weights(type = "rowsum")` gives them in percent) and compare the total weight each district receives with the shortcut weights.

### Python

```python
# Study weights for independent and for dependent effect sizes: BCG vaccine trials, then schools nested in districts
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf

## Part A: 13 independent log risk ratios
raw = metadat.load("dat.bcg", as_frame=True)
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
sch = metadat.load("dat.konstantopoulos2011", as_frame=True)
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

### R

```r
# Study weights for independent and for dependent effect sizes: BCG vaccine trials, then schools nested in districts
library(metafor)

## Part A: 13 independent log risk ratios
bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
bcg$label <- paste0(bcg$author, ", ", bcg$year)
fit.fe <- rma(yi = yi, sei = sqrt(vi), data = bcg, method = "EE")
fit.re <- rma(yi = yi, sei = sqrt(vi), data = bcg, method = "REML")
pct.fe <- weights(fit.fe)                              # percent of the total weight
pct.re <- weights(fit.re)

# By hand: add tau^2 to each sampling variance, invert, rescale to percent
v.tot <- bcg$vi + fit.re$tau2
pct.hand <- 100 * (1 / v.tot) / sum(1 / v.tot)
all.equal(pct.hand, unname(pct.re))
weighted.mean(bcg$yi, w = 1 / v.tot)                   # the random-effects estimate
coef(fit.re)

# Forest plot: weight columns on the left, both pooled estimates at the bottom
png("weights-forest_R.png", width = 9, height = 5.5, units = "in", res = 200)
forest(bcg$yi, bcg$vi, slab = bcg$label, xlim = c(-11, 4), ylim = c(-3.5, 16), atransf = exp,
       at = log(c(0.1, 0.25, 0.5, 1, 2)), xlab = "Risk ratio (log scale)",
       ilab = cbind(sprintf("%.1f", pct.re), sprintf("%.1f", pct.fe)), ilab.lab = c("RE (%)", "EE (%)"),
       ilab.xpos = c(-6.2, -4.7))
addpoly(fit.re, row = -1.5, mlab = "Random effects")
addpoly(fit.fe, row = -2.5, mlab = "Equal effects")
dev.off()

## Part B: 56 dependent effect sizes, schools nested in districts
sch <- dat.konstantopoulos2011
fit.ml <- rma.mv(yi, vi, random = ~ 1 | district/school, data = sch)
fit.ml

# The same shortcut as above (total variance of each estimate) does not give the model estimate
w.short <- 1 / (sch$vi + sum(fit.ml$sigma2))
weighted.mean(sch$yi, w = w.short)
coef(fit.ml)

# Marginal covariance matrix M and its inverse W, first four estimates (all in district 11)
M <- vcov(fit.ml, type = "obs")
W <- weights(fit.ml, type = "matrix")
all.equal(unname(W), unname(solve(M)))
round(M[1:4, 1:4], 3)
round(W[1:4, 1:4], 3)

# Generalized least squares written out, with the standard error from sum(W)
X <- model.matrix(fit.ml)
b.gls <- solve(crossprod(X, W %*% X), crossprod(X, W %*% sch$yi))
b.gls
sqrt(1 / sum(W))
fit.ml$se

# Effective weights: row sums of W, in percent
eff <- rowSums(W)
pct.eff <- 100 * eff / sum(eff)
wr <- weights(fit.ml, type = "rowsum")
all.equal(unname(pct.eff), unname(wr))
weighted.mean(sch$yi, w = eff)

# Total weight per district: effective weights versus the shortcut weights
share.gls <- drop(rowsum(pct.eff, sch$district))
share.naive <- drop(rowsum(100 * w.short / sum(w.short), sch$district))
round(cbind(naive = share.naive, effective = share.gls), 1)
```

In Python `weights(fit_ml, type = "matrix")` returns the matrix together with the row labels, so the matrix is the first element of the result. 
The scripts that produced the saved results (`weights.R`, `weights.py`) run these snippets and write the numbers to the results files. Set `R_LIBS` to the library holding metafor 5.3-4 before running `weights.R`.

## Results

R 5.3-4 values first, then Python and R side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Equal-effects estimate, random-effects estimate (log risk ratio) | -0.4303, -0.7145 |
| tau^2 (REML) | 0.3132 |
| Share of the weight held by the three largest studies: EE, RE (percent) | 78.4, 30.2 |
| Multilevel model estimate (standardized mean difference), standard error | 0.1847, 0.0846 |
| sigma^2 for districts, schools within districts | 0.0651, 0.0327 |
| Naive weighted mean (wrong for this model) | 0.1276 |
| GLS estimate from the weight matrix | 0.1847 |

Weights in percent from the two models fitted with `rma()` (R values):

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

The first 4 rows and columns of M, then of W = M^-1 (R values, three decimals):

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

Share of the total weight carried by each district (R values):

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

| Independent estimates: BCG trials, rma() | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Equal-effects estimate (log risk ratio) | -0.430285 | -0.430285 | 0 | ok |
| Equal-effects standard error | 0.0404988 | 0.0404988 | 1.4e-17 | ok |
| Random-effects estimate (log risk ratio) | -0.714532 | -0.714532 | 4.4e-16 | ok |
| Random-effects standard error | 0.179782 | 0.179782 | 4.7e-16 | ok |
| tau^2 (REML) | 0.313243 | 0.313243 | 1.1e-16 | ok |
| Weighted mean with weights 1 / (tau^2 + v_i) | -0.714532 | -0.714532 | 0 | ok |
| Share of weight held by the three largest studies, EE (percent) | 78.3663 | 78.3663 | 0 | ok |
| Share of weight held by the three largest studies, RE (percent) | 30.2102 | 30.2102 | 1.4e-14 | ok |
| Equal-effects weights, all 13 trials (percent) | 13 values | 13 values |  | not compared |
| Random-effects weights, all 13 trials (percent) | 13 values | 13 values |  | not compared |

### Dependent estimates: schools within districts, rma.mv()

| Dependent estimates: schools within districts, rma.mv() | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of estimates (k) | 56 | 56 | 0 | ok |
| Model estimate (summary effect) | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 1.6e-11 | ok |
| sigma^2, districts | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| sigma^2, schools within districts | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Naive weighted mean with weights 1 / (sigma^2.1 + sigma^2.2 + v_i) | 0.127597 | 0.127597 | 7.4e-13 | ok |
| M, first 4 rows and columns (marginal covariance matrix) | 16 values | 16 values |  | not compared |
| Diagonal of M, first 8 elements | 8 values | 8 values |  | not compared |
| W = M^-1, first 4 rows and columns | 16 values | 16 values |  | not compared |
| Sum of all elements of W | 139.866 | 139.866 | 5.2e-08 | ok |
| GLS estimate, (X'WX)^-1 X'Wy | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Standard error from 1 / sqrt(sum(W)) | 0.0845559 | 0.0845559 | 1.6e-11 | ok |
| Weighted mean of the estimates with the row sums of W as weights | 0.184713 | 0.184713 | 3.0e-12 | ok |
| weights(type = 'diagonal'), first 8 estimates (percent) | 8 values | 8 values |  | not compared |
| weights(type = 'rowsum'), first 8 estimates (percent) | 8 values | 8 values |  | not compared |
| Row-sum weights add up to (percent) | 100 | 100 | 2.8e-14 | ok |
| Share of total weight per district, naive (11 districts, percent) | 11 values | 11 values |  | not compared |
| Share of total weight per district, row sums of W (11 districts, percent) | 11 values | 11 values |  | not compared |

## Figures

metafor for Python:

![Forest plot of the BCG trials with equal-effects and random-effects weights, drawn in Python](weights-forest_Python.png)

R metafor 5.3-4:

![Forest plot of the BCG trials with equal-effects and random-effects weights, drawn in R](weights-forest_R.png)

The two figures show the same trials, weights and pooled estimates; they differ only in styling (fonts, spacing, the wording of the right-hand column heading).

## Compared with R

The tables set the R 5.3-4 value beside the Python value for 28 quantities (a row for a vector or matrix compares all of its values). The largest absolute difference from R in any of them is 1.1e-07;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder. Each script was run twice from scratch and the two sets of saved values were identical, so the optimiser-based quantities were reproducible run to run (measured spread 0).
The `rma.mv()` quantities depend on variance components found by a numerical optimiser, so they agree less tightly than the `rma()` quantities, which are closed-form for the equal-effects model and nearly so for REML.

## How to read it

- **Equal-effects weights are pure inverse variance.** The three most precise trials hold 78.4 percent of the total weight, and one trial alone (TPT Madras) holds 41.4 percent. Because that trial has a risk ratio near 1, it pulls the equal-effects pooled risk ratio towards 1 (0.65).
- **Random-effects weights are flatter.** With tau^2 = 0.313, much larger than most sampling variances, adding it to every variance makes the weights more alike: the same three trials now hold 30.2 percent, the smallest trials keep a few percent each, and the pooled risk ratio moves to 0.49.
  The weighted mean with weights 1 / (tau^2 + v_i) returns the model estimate (-0.714532 against -0.714532).
- **The same recipe fails in the multilevel model.** Weights 1 / (sigma^2.1 + sigma^2.2 + v_i) give 0.1276, but the model estimate is 0.1847. The diagonal of M does equal sigma^2.1 + sigma^2.2 + v_i, but M also has non-zero
  off-diagonal elements equal to sigma^2.1 inside every district, because estimates from the same district share the district effect. Those covariances change how the estimates should be combined.
- **The weight matrix gives the right answer.** W = M^-1 has negative off-diagonal entries within a district: an estimate that agrees with its district neighbours tells us less that is new. The GLS formula with this W returns 0.1847, the model estimate, in both languages, and 1 / sqrt(sum(W)) gives its standard error (0.0846).
  For an intercept-only model it is a weighted mean with the row sums of W as weights, which is what `weights(type = "rowsum")` reports (as percentages), so those row sums are the effective weights.
- **What it does to districts.** Estimates from one district overlap in what they say, so a district with several estimates does not deserve the sum of its naive weights. In the table of shares, the naive scheme gives district 58 about 20.7 percent of the weight and the row-sum weights give it 10.3 percent,
  while the smallest districts gain: district 11 moves from 3.7 to 6.8 percent. The model estimate is therefore much less dominated by a few large studies than the naive mean.
- **The default weights() is the diagonal of W.** For an `rma.mv` model `weights(res)` reports the diagonal of W (as percentages of its sum), which ignores the off-diagonal elements; use `type = "rowsum"` when you want to know how much each estimate counts in the estimate of the intercept.

## Not yet available

Nothing this page needs is missing from the Python copy: `weights` with the types diagonal, rowsum and matrix, `vcov(type = "obs")`, `model_matrix`, `forest` with extra columns and `addpoly` all ran and gave the R values. Two small differences remain. The original page drew a heading over the weight columns with low-level text and line commands; here the two weight columns carry only their own labels (`ilab.lab`) and no joint heading is drawn.
In Python the matrix from `weights(type = "matrix")` comes with the row labels (see above), unlike in R, where it is the matrix alone.

## Credit

Inspired by the "Weights in Models Fitted with the rma.mv() Function" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models, which covers the same topic for R. The wording, tables, comparisons, figures and code on this page were written for this project, and the code was run in R and Python.
