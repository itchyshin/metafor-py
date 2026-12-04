# Study-level predictions from multilevel models: ranef(), blup() and predict()

## Description

For a plain random-effects model, `blup()` returns the best linear unbiased prediction (BLUP) of each study's true effect: the estimate for that study, pulled towards the pooled estimate by an amount that depends on how precise the study is. For a multilevel model fitted with `rma.mv()` there is no `blup()` method, in R or in either of our copies, because a study has no single random effect: its true effect is the pooled estimate plus a deviation at each level of the model. What exists is `ranef()`, which returns the predicted random effects of each term, level by level, with their standard errors and prediction intervals. Adding the pieces up gives the study-level prediction.

This page shows the idiom on `dat.konstantopoulos2011` (56 standardised mean differences from schools nested in 11 districts, random effects `~ 1 | district/school`) and a second model with a general covariance structure (`dat.berkey1998`, two outcomes per trial). It runs in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the three-level model with `rma.mv()` and check the pooled estimate and the two variance components.
2. Call `ranef()`. It returns one table per random-effects term (districts, schools within districts) with the predicted effect (`intrcpt`), its standard error and a prediction interval; `level` changes the coverage and `vcov = TRUE` adds the covariance matrix of the predictions.
3. Call `ranef(expand = TRUE)` to repeat each district prediction on every row of the data, then add pooled estimate, district prediction and school prediction: the predicted true effect of each school.
4. Compare the spread of the predicted true effects with the spread of the observed effects (the shrinkage), and `predict()` for a new school drawn from the same population.
5. Fit a bivariate model with `struct = "GEN"` and see that `ranef()` returns a matrix with one row per trial.
6. Draw the district predictions with their intervals and the observed against the predicted effects.

### R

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

### Python

```python
# Study-level predictions from multilevel models: schools nested in districts, then a bivariate model
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf

sch = metadat.load("dat.konstantopoulos2011", as_frame=True)
res = mf.rma_mv(sch["yi"], sch["vi"], random=["~ 1 | district/school"], data=sch)

## Predicted random effects (BLUPs): a dict with one entry per random-effects term
re = mf.ranef(res)
dis = re["district"]                     # 11 districts: intrcpt, se, pi_lb, pi_ub, rownames
scl = re["district/school"]              # 56 schools within districts
re90 = mf.ranef(res, level=90)           # 90% prediction intervals instead of 95%
re_v = mf.ranef(res, vcov=True)          # BLUPs and their covariance matrices, in .pred and .vcov

## There is no blup() method for rma_mv fits (see the text). Build the predicted true effect
## of every school yourself: pooled estimate + district BLUP + school BLUP. expand=True repeats
## the district BLUP on every row of the data, so the pieces line up with yi.
rx = mf.ranef(res, expand=True)
blup_true = float(res.beta[0]) + np.asarray(rx["district"].intrcpt) + np.asarray(rx["district/school"].intrcpt)
pr = mf.predict(res)                     # the pooled estimate with a prediction interval for a new school
print(np.var(sch["yi"], ddof=1), np.var(blup_true, ddof=1))   # BLUPs are shrunken towards the pooled estimate

## A general covariance structure (struct="GEN"): ranef() returns a matrix, one row per trial
dat = metadat.load("dat.berkey1998", as_frame=True)
dat["al"] = (dat["outcome"] == "AL").astype(float); dat["pd"] = (dat["outcome"] == "PD").astype(float)
V = mf.vcalc("vi", cluster="trial", rvars=["v1i", "v2i"], data=dat)
bv = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome", random=["~ 0 + al + pd | trial"], struct="GEN", data=dat)
bre = mf.ranef(bv)

## Figure: district BLUPs with prediction intervals, and observed versus predicted effects
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 4.5))
o = np.argsort(dis.intrcpt); y = np.arange(1, len(o) + 1)
a1.hlines(y, np.asarray(dis.pi_lb)[o], np.asarray(dis.pi_ub)[o], color="k", lw=1)
a1.plot(np.asarray(dis.intrcpt)[o], y, "ko"); a1.axvline(0, ls="--", color="k", lw=1)
a1.set_yticks(y, [dis.rownames[i] for i in o]); a1.set(xlabel="District BLUP (deviation from the pooled estimate)", title="District-level BLUPs")
a2.scatter(sch["yi"], blup_true, color="#4C78A8", s=18)
lim = [min(sch["yi"].min(), blup_true.min()), max(sch["yi"].max(), blup_true.max())]
a2.plot(lim, lim, "k--", lw=1); a2.axhline(res.beta[0], color="grey")
a2.set(xlabel="Observed effect", ylabel="Predicted true effect", title="Shrinkage of the 56 effects")
fig.tight_layout(); fig.savefig("blup-districts_Python.png", dpi=200); plt.close(fig)
```

### Julia

```julia
# Study-level predictions from multilevel models: schools nested in districts, then a bivariate model
using Metafor, Metadat, DataFrames, Statistics
import CairoMakie as CM

sch = Metadat.dat_konstantopoulos2011()
res = rma_mv(Float64.(sch.yi), Float64.(sch.vi); random = ["~ 1 | district/school"], data = sch)

## Predicted random effects (BLUPs): a list with one named tuple per random-effects term
re = ranef(res)
dis = re[:district]                      # 11 districts: intrcpt, se, pi_lb, pi_ub, rownames
scl = re[Symbol("district/school")]      # 56 schools within districts
re90 = ranef(res; level = 90)            # 90% prediction intervals instead of 95%
re_v = ranef(res; vcov = true)           # BLUPs and their covariance matrices, in .pred and .vcov

## There is no blup() method for rma_mv fits (see the text). Build the predicted true effect
## of every school yourself: pooled estimate + district BLUP + school BLUP. expand = true repeats
## the district BLUP on every row of the data, so the pieces line up with yi.
rx = ranef(res; expand = true)
blup_true = res.beta[1] .+ rx[:district].intrcpt .+ rx[Symbol("district/school")].intrcpt
pr = predict(res)                        # the pooled estimate with a prediction interval for a new school
println((observed = var(sch.yi), predicted = var(blup_true)))   # BLUPs are shrunken towards the pooled estimate

## A general covariance structure (struct_ = "GEN"): ranef() returns a matrix, one row per trial
dat = DataFrame(Metadat.dat_berkey1998())
dat.al = Float64.(dat.outcome .== "AL"); dat.pd = Float64.(dat.outcome .== "PD")
V = vcalc("vi"; cluster = "trial", rvars = ["v1i", "v2i"], data = dat)
bv = rma_mv(Float64.(dat.yi), V; mods = "~ 0 + outcome", random = ["~ 0 + al + pd | trial"], struct_ = "GEN", data = dat)
bre = ranef(bv)

## Figure: district BLUPs with prediction intervals, and observed versus predicted effects
fig = CM.Figure(size = (900, 450))
a1 = CM.Axis(fig[1, 1]; xlabel = "District BLUP (deviation from the pooled estimate)", title = "District-level BLUPs",
             yticks = (1:length(dis.intrcpt), dis.rownames[sortperm(dis.intrcpt)]), xgridvisible = false, ygridvisible = false)
o = sortperm(dis.intrcpt); y = 1:length(o)
CM.rangebars!(a1, collect(y), dis.pi_lb[o], dis.pi_ub[o]; direction = :x, color = :black)
CM.scatter!(a1, dis.intrcpt[o], collect(y); color = :black)
CM.vlines!(a1, [0.0]; linestyle = :dash, color = :black)
a2 = CM.Axis(fig[1, 2]; xlabel = "Observed effect", ylabel = "Predicted true effect", title = "Shrinkage of the 56 effects",
             xgridvisible = false, ygridvisible = false)
CM.scatter!(a2, Float64.(sch.yi), blup_true; color = :steelblue, markersize = 7)
CM.ablines!(a2, 0.0, 1.0; linestyle = :dash, color = :black); CM.hlines!(a2, [res.beta[1]]; color = :gray)
CM.save("blup-districts_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`blup.R`, `blup.py`, `blup.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`. The results of `ranef()` are a named list of data frames in R, a dictionary of objects with fields `intrcpt`, `se`, `pi_lb`, `pi_ub` and `rownames` in Python, and a list of named tuples in Julia (the key for the school term is `Symbol("district/school")`). In Julia the argument `struct` is written `struct_` because `struct` is a Julia keyword.

## Results

The pooled estimate is 0.1847. The variance between districts is 0.0651 and the variance between schools within a district is 0.0327. A new school from a new district would have a true effect with a 95% prediction interval from -0.450 to 0.820; that is wide because it carries both variance components and the uncertainty of the pooled estimate.

The district predictions run from -0.237 (district 58) to 0.534 (district 71), measured as deviations from the pooled estimate. Their intervals, on average 0.49 wide, exclude zero for 4 of the 11 districts (27, 58, 71, 86). The observed effects have a variance of 0.1062; the predicted true effects have a variance of 0.0695, about 65% of that: the model pulls every study towards what its district and the whole data set say.

### Multilevel model and pooled prediction (REML)

| Multilevel model and pooled prediction (REML) | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | 0.184713 | 0.184713 | 0.184713 | 4.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 0.0845559 | 3.2e-11 | ok |
| sigma^2.1 (between districts) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| sigma^2.2 (between schools within districts) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Pooled prediction: estimate | 0.184713 | 0.184713 | 0.184713 | 4.0e-12 | ok |
| Pooled prediction: prediction interval lower | -0.450231 | -0.450231 | -0.450231 | 1.7e-10 | ok |
| Pooled prediction: prediction interval upper | 0.819657 | 0.819657 | 0.819657 | 1.7e-10 | ok |

### District BLUPs from ranef() (11 districts)

| District BLUPs from ranef() (11 districts) | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| District 11: BLUP | -0.189986 | -0.189986 | -0.189986 | 7.7e-11 | ok |
| District 11: standard error | 0.16654 | 0.16654 | 0.16654 | 3.7e-11 | ok |
| District 11: interval lower | -0.516398 | -0.516398 | -0.516398 | 1.5e-10 | ok |
| District 11: interval upper | 0.136426 | 0.136426 | 0.136426 | 7.3e-12 | ok |
| District 27: BLUP | 0.240648 | 0.240648 | 0.240648 | 4.0e-11 | ok |
| District 27: standard error | 0.118859 | 0.118859 | 0.118859 | 2.1e-11 | ok |
| District 27: interval lower | 0.00768886 | 0.00768887 | 0.00768886 | 1.0e-11 | ok |
| District 27: interval upper | 0.473607 | 0.473607 | 0.473607 | 8.0e-11 | ok |
| District 71: BLUP | 0.534278 | 0.534278 | 0.534278 | 1.2e-10 | ok |
| District 71: standard error | 0.129789 | 0.129789 | 0.129789 | 2.1e-11 | ok |
| District 71: interval lower | 0.279896 | 0.279896 | 0.279896 | 7.7e-11 | ok |
| District 71: interval upper | 0.78866 | 0.78866 | 0.78866 | 1.6e-10 | ok |
| District 644: BLUP | -0.0121568 | -0.0121568 | -0.0121568 | 7.4e-12 | ok |
| District 644: standard error | 0.150422 | 0.150422 | 0.150422 | 2.9e-11 | ok |
| District 644: interval lower | -0.306979 | -0.306979 | -0.306979 | 6.5e-11 | ok |
| District 644: interval upper | 0.282665 | 0.282665 | 0.282665 | 5.0e-11 | ok |
| District 11: interval lower with level = 90 | -0.463919 | -0.463919 | -0.463919 | 1.4e-10 | ok |
| District 11: interval upper with level = 90 | 0.0839474 | 0.0839474 | 0.0839474 | 1.6e-11 | ok |
| Covariance of the BLUPs of districts 11 and 12 (vcov = TRUE) | 0.00370032 | 0.00370032 | 0.00370032 | 5.0e-12 | ok |
| Variance of the BLUP of district 11 (vcov = TRUE) | 0.0277355 | 0.0277355 | 0.0277355 | 1.2e-11 | ok |

### School BLUPs and predicted true effects (56 schools)

| School BLUPs and predicted true effects (56 schools) | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| School 1 in the data: school BLUP | -0.0379467 | -0.0379467 | -0.0379467 | 2.6e-11 | ok |
| School 1 in the data: standard error of the BLUP | 0.163882 | 0.163882 | 0.163882 | 2.1e-11 | ok |
| School 1 in the data: predicted true effect | -0.0432195 | -0.0432195 | -0.0432195 | 4.7e-11 | ok |
| School 2 in the data: school BLUP | -0.0466338 | -0.0466338 | -0.0466338 | 2.8e-11 | ok |
| School 2 in the data: standard error of the BLUP | 0.163882 | 0.163882 | 0.163882 | 2.1e-11 | ok |
| School 2 in the data: predicted true effect | -0.0519066 | -0.0519066 | -0.0519066 | 4.5e-11 | ok |
| School 56 in the data: school BLUP | -0.0730497 | -0.0730497 | -0.0730497 | 1.7e-11 | ok |
| School 56 in the data: standard error of the BLUP | 0.155274 | 0.155274 | 0.155274 | 1.7e-11 | ok |
| School 56 in the data: predicted true effect | 0.0995067 | 0.0995067 | 0.0995067 | 1.4e-11 | ok |
| Covariance of the BLUPs of schools 1 and 2 (vcov = TRUE) | 0.0012304 | 0.0012304 | 0.0012304 | 4.2e-13 | ok |
| Variance of the observed effects | 0.106178 | 0.106178 | 0.106178 | 1.9e-16 | ok |
| Variance of the predicted true effects | 0.0694747 | 0.0694747 | 0.0694747 | 1.4e-12 | ok |

![District BLUPs and shrinkage, R](blup-districts_R.png)

![District BLUPs and shrinkage, Python](blup-districts_Python.png)

![District BLUPs and shrinkage, Julia](blup-districts_Julia.png)

The left panel of each figure shows the district predictions, sorted, with their 95% intervals; the right panel plots the predicted true effect of each school against its observed effect. Points above the dashed line moved up, points below moved down; the grey line is the pooled estimate.

### A general covariance structure: Berkey et al. (1998), struct = GEN

| A general covariance structure: Berkey et al. (1998), struct = GEN | R | Python | Julia | Largest scaled difference | Check |
|---|---|---|---|---|---|
| tau^2, attachment loss | 0.0299986 | 0.0299986 | 0.0299986 | 2.3e-11 | ok |
| tau^2, probing depth | 0.0218118 | 0.0218118 | 0.0218118 | 5.5e-11 | ok |
| Correlation of the random effects | 0.400749 | 0.400749 | 0.400749 | 2.8e-10 | ok |
| BLUP, trial 1, attachment loss | 0.0273562 | 0.0273562 | 0.0273562 | 5.0e-14 | ok |
| BLUP, trial 1, probing depth | 0.0920758 | 0.0920758 | 0.0920758 | 2.7e-13 | ok |
| BLUP, trial 2, attachment loss | -0.252564 | -0.252564 | -0.252564 | 2.1e-13 | ok |
| BLUP, trial 5, probing depth | 0.180747 | 0.180747 | 0.180747 | 3.6e-12 | ok |

With a general structure, `ranef()` returns a matrix of predictions: one row per trial and one column per variable in the random-effects formula. It carries no standard errors, as in R.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 46 quantities. The check column uses the scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6. The largest scaled difference is 2.8e-10 and 0 quantities exceed the tolerance, so the predicted random effects, their standard errors, prediction intervals, covariance matrices and the combined study predictions agree between the three languages to optimiser accuracy.

## How to read it

- **What a BLUP is.** The predicted random effect for a level (a district or a school) is the expected value of that random effect given the data and the estimated variance components. It is a predictor, not an estimate of a fixed parameter: that is why it is shrunken, and why its interval is a prediction interval.
- **School and district pieces add up.** The predicted true effect of a school is the pooled estimate plus its district's prediction plus its own school prediction. The standard errors of the school predictions run from 0.069 to 0.166; schools in the same district share the district part of their prediction.
- **No SE for the sum.** `ranef(vcov = TRUE)` returns the covariance matrix within each term, not the covariance between terms, so you cannot get the standard error of the summed prediction from it alone. If you need one, use the marginal covariance matrix of the model (as on the weights page) or a parametric bootstrap.
- **Prediction for a new unit.** `predict()` gives the pooled estimate with a prediction interval for a school in a new district: it uses the variance components but none of the predicted random effects.
- **Ordering and labels.** `ranef()` labels the school rows `district/school`, as in `11/1`; with `expand = TRUE` the district rows are labelled `11.1`, `11.2` and so on, with the district followed by the position within it. The rows follow the order of the data, so the pieces line up with the observed effects.
- **Model-fit caveat.** With 11 districts the district variance is imprecise, and so is everything derived from it. Do not read individual district predictions as league tables.

## Not yet available

- **`blup()` for `rma.mv()` fits** does not exist in R either. In Python the call raises the same message as R ("no applicable method for 'blup'"). In Julia it fails with an internal field error (the model has no `weights` field) instead of a clear message. Use `ranef()` as shown. Tested in all three languages on the model above.
- Nothing else needed for this page is missing. In particular, `ranef()` for `struct = "GEN"` works in Python and Julia (tested above, same values as R), although the source of the Julia copy suggested otherwise.

## Credit

Inspired by the documentation of `ranef()`, `blup()` and `predict()` in the metafor project (https://www.metafor-project.org/doku.php/metafor, function manual at https://wviechtb.github.io/metafor/); see the original for the R version. The data come from Konstantopoulos (2011, Research Synthesis Methods, 2, 61-76) and Berkey et al. (1998, Statistics in Medicine, 17, 2537-2550).
