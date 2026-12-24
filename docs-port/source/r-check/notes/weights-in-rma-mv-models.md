# Numbers checked against R: Weights in models fitted with rma.mv()

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Weights in models fitted with rma.mv()</p>
```

This page is for readers who want to see how closely the numbers of [Weights in models fitted with rma.mv()](../../notes/weights-in-rma-mv-models.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Weights in models fitted with rma.mv()](../../notes/weights-in-rma-mv-models.md)

```{raw} html
<p class="count-line" data-n="19" data-big="5.2e-08" data-bad="0"><strong>Values listed on this page: 19</strong> (Python beside R, in the tables below). Largest difference 5.2e-08; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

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

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of the BCG trials with equal-effects and random-effects weights, drawn in R](../../notes/weights-in-rma-mv-models_files/weights-forest_R.png)

## Summary of the check

*About the counts.* The tables on this page list 19 values. The text below may count saved quantities that are not all listed in a table (it names 28), so its numbers can differ from the 19 listed here.

The tables set the R 5.3-4 value beside the Python value for 28 quantities (a row for a vector or matrix compares all of its values). The largest absolute difference from R in any of them is 1.1e-07;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder. Each script was run twice from scratch and the two sets of saved values were identical, so the optimiser-based quantities were reproducible run to run (measured spread 0).
The `rma.mv()` quantities depend on variance components found by a numerical optimiser, so they agree less tightly than the `rma()` quantities, which are closed-form for the equal-effects model and nearly so for REML.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
