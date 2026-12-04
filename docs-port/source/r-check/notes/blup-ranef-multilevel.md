# Numbers checked against R: Study-level predictions from multilevel models: ranef(), blup() and predict()

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Study-level predictions from multilevel models: ranef(), blup() and predict()</p>
```

This page is for readers who want to see how closely the numbers of [Study-level predictions from multilevel models: ranef(), blup() and predict()](../../notes/blup-ranef-multilevel.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Study-level predictions from multilevel models: ranef(), blup() and predict()](../../notes/blup-ranef-multilevel.md)

```{raw} html
<p class="count-line" data-n="46" data-big="2.8e-10" data-bad="0"><strong>Values listed on this page: 46</strong> (Python beside R, in the tables below). Largest difference 2.8e-10; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Study-level predictions from multilevel models: schools nested in districts, then a bivariate model
library(metafor)

sch <- dat.konstantopoulos2011
res <- rma.mv(yi, vi, random = ~ 1 | district/school, data = sch)

## Predicted random effects (BLUPs): a list with one data frame per random-effects term
re <- ranef(res)
dis <- re[["district"]]                  # 11 districts: intrcpt, se, pi.lb, pi.ub
scl <- re[["district/school"]]           # 56 schools within districts
re90 <- ranef(res, level = 90)           # 90% prediction intervals instead of 95%
re_v <- ranef(res, vcov = TRUE)           # BLUPs and their covariance matrices, in $pred and $vcov

## There is no blup() method for rma.mv objects (see the text). Build the predicted true effect
## of every school yourself: pooled estimate + district BLUP + school BLUP. expand = TRUE repeats
## the district BLUP on every row of the data, so the pieces line up with yi.
rx <- ranef(res, expand = TRUE)
blup_true <- coef(res) + rx[["district"]]$intrcpt + rx[["district/school"]]$intrcpt
pr <- predict(res)                       # the pooled estimate with a prediction interval for a new school
c(observed = var(sch$yi), predicted = var(blup_true))    # BLUPs are shrunken towards the pooled estimate

## A general covariance structure (struct = "GEN"): ranef() returns a matrix, one row per trial
dat <- dat.berkey1998
dat$al <- as.numeric(dat$outcome == "AL"); dat$pd <- as.numeric(dat$outcome == "PD")
V <- vcalc(vi, cluster = trial, rvars = c(v1i, v2i), data = dat)
bv <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ 0 + al + pd | trial, struct = "GEN", data = dat)
bre <- ranef(bv)

## Figure: district BLUPs with prediction intervals, and observed versus predicted effects
png("blup-districts_R.png", width = 9, height = 4.5, units = "in", res = 200)
par(mfrow = c(1, 2), mar = c(4.5, 4.5, 2, 1))
o <- order(dis$intrcpt); y <- seq_along(o)
plot(dis$intrcpt[o], y, xlim = range(dis[, c("pi.lb", "pi.ub")]), ylim = c(0.5, 11.5), yaxt = "n", pch = 19,
     xlab = "District BLUP (deviation from the pooled estimate)", ylab = "", main = "District-level BLUPs")
segments(dis$pi.lb[o], y, dis$pi.ub[o], y); axis(2, at = y, labels = rownames(dis)[o], las = 1, cex.axis = 0.8)
abline(v = 0, lty = 2)
plot(sch$yi, blup_true, pch = 19, col = "#4C78A8", xlab = "Observed effect", ylab = "Predicted true effect",
     main = "Shrinkage of the 56 effects")
abline(0, 1, lty = 2); abline(h = coef(res), col = "grey50")
dev.off()
```

## Python beside R

### Multilevel model and pooled prediction (REML)

| Multilevel model and pooled prediction (REML) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Pooled estimate | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 1.6e-11 | ok |
| sigma^2.1 (between districts) | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| sigma^2.2 (between schools within districts) | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Pooled prediction: estimate | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Pooled prediction: prediction interval lower | -0.450231 | -0.450231 | 7.0e-11 | ok |
| Pooled prediction: prediction interval upper | 0.819657 | 0.819657 | 7.6e-11 | ok |

### District BLUPs from ranef() (11 districts)

| District BLUPs from ranef() (11 districts) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| District 11: BLUP | -0.189986 | -0.189986 | 4.2e-11 | ok |
| District 11: standard error | 0.16654 | 0.16654 | 1.7e-11 | ok |
| District 11: interval lower | -0.516398 | -0.516398 | 7.6e-11 | ok |
| District 11: interval upper | 0.136426 | 0.136426 | 7.3e-12 | ok |
| District 27: BLUP | 0.240648 | 0.240648 | 2.4e-11 | ok |
| District 27: standard error | 0.118859 | 0.118859 | 7.3e-12 | ok |
| District 27: interval lower | 0.00768887 | 0.00768886 | 1.0e-11 | ok |
| District 27: interval upper | 0.473607 | 0.473607 | 3.9e-11 | ok |
| District 71: BLUP | 0.534278 | 0.534278 | 7.0e-11 | ok |
| District 71: standard error | 0.129789 | 0.129789 | 7.4e-12 | ok |
| District 71: interval lower | 0.279896 | 0.279896 | 5.6e-11 | ok |
| District 71: interval upper | 0.78866 | 0.78866 | 8.5e-11 | ok |
| District 644: BLUP | -0.0121568 | -0.0121568 | 5.0e-12 | ok |
| District 644: standard error | 0.150422 | 0.150422 | 1.3e-11 | ok |
| District 644: interval lower | -0.306979 | -0.306979 | 3.1e-11 | ok |
| District 644: interval upper | 0.282665 | 0.282665 | 2.1e-11 | ok |
| District 11: interval lower with level = 90 | -0.463919 | -0.463919 | 7.0e-11 | ok |
| District 11: interval upper with level = 90 | 0.0839474 | 0.0839474 | 1.3e-11 | ok |
| Covariance of the BLUPs of districts 11 and 12 (vcov = TRUE) | 0.00370032 | 0.00370032 | 2.6e-12 | ok |
| Variance of the BLUP of district 11 (vcov = TRUE) | 0.0277355 | 0.0277355 | 5.8e-12 | ok |

### School BLUPs and predicted true effects (56 schools)

| School BLUPs and predicted true effects (56 schools) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| School 1 in the data: school BLUP | -0.0379467 | -0.0379467 | 1.7e-11 | ok |
| School 1 in the data: standard error of the BLUP | 0.163882 | 0.163882 | 2.0e-11 | ok |
| School 1 in the data: predicted true effect | -0.0432195 | -0.0432195 | 2.1e-11 | ok |
| School 2 in the data: school BLUP | -0.0466338 | -0.0466338 | 1.9e-11 | ok |
| School 2 in the data: standard error of the BLUP | 0.163882 | 0.163882 | 2.0e-11 | ok |
| School 2 in the data: predicted true effect | -0.0519066 | -0.0519066 | 1.9e-11 | ok |
| School 56 in the data: school BLUP | -0.0730497 | -0.0730497 | 1.5e-11 | ok |
| School 56 in the data: standard error of the BLUP | 0.155274 | 0.155274 | 1.7e-11 | ok |
| School 56 in the data: predicted true effect | 0.0995067 | 0.0995067 | 1.3e-11 | ok |
| Covariance of the BLUPs of schools 1 and 2 (vcov = TRUE) | 0.0012304 | 0.0012304 | 4.2e-13 | ok |
| Variance of the observed effects | 0.106178 | 0.106178 | 1.8e-16 | ok |
| Variance of the predicted true effects | 0.0694747 | 0.0694747 | 1.4e-12 | ok |

### A general covariance structure: Berkey et al. (1998), struct = GEN

| A general covariance structure: Berkey et al. (1998), struct = GEN | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| tau^2, attachment loss | 0.0299986 | 0.0299986 | 2.3e-11 | ok |
| tau^2, probing depth | 0.0218118 | 0.0218118 | 5.5e-11 | ok |
| Correlation of the random effects | 0.400749 | 0.400749 | 2.8e-10 | ok |
| BLUP, trial 1, attachment loss | 0.0273562 | 0.0273562 | 4.0e-14 | ok |
| BLUP, trial 1, probing depth | 0.0920758 | 0.0920758 | 2.7e-13 | ok |
| BLUP, trial 2, attachment loss | -0.252564 | -0.252564 | 2.1e-13 | ok |
| BLUP, trial 5, probing depth | 0.180747 | 0.180747 | 3.6e-12 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![District BLUPs and shrinkage, R](../../notes/blup-ranef-multilevel_files/blup-districts_R.png)

## Summary of the check

*About the counts.* The tables on this page list 46 values. The text below may count saved quantities that are not all listed in a table (it names 0, 46), so its numbers can differ from the 46 listed here.

The tables set the R 5.3-4 value beside the Python value for 46 quantities. The check column uses the scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6. The largest scaled difference is 2.8e-10 and 0 quantities exceed the tolerance, so the predicted random effects, their standard errors, prediction intervals, covariance matrices and the combined study predictions agree between R and Python to optimiser accuracy.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
