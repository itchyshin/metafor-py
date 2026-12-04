# Study-level predictions from multilevel models: ranef(), blup() and predict()

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Study-level predictions from multilevel models: ranef(), blup() and predict()</p>
```

R functions used here: [`blup`](https://wviechtb.github.io/metafor/reference/blup.html), [`ranef`](https://wviechtb.github.io/metafor/reference/ranef.html) (R has no separate tip on this).

Checked against R <code>metafor</code> 5.3-4: 46 values, largest difference 2.8e-10. [Details](../r-check/notes/blup-ranef-multilevel.md)

## Description

For a plain random-effects model, `blup()` returns the best linear unbiased prediction (BLUP) of each study's true effect: the estimate for that study, pulled towards the pooled estimate by an amount that depends on how precise the study is. What exists is `ranef()`, which returns the predicted random effects of each term, level by level, with their standard errors and prediction intervals. Adding the pieces up gives the study-level prediction.

This page shows the idiom on `dat.konstantopoulos2011` (56 standardised mean differences from schools nested in 11 districts, random effects `~ 1 | district/school`) and a second model with a general covariance structure (`dat.berkey1998`, two outcomes per trial).

## Code

1. Fit the three-level model with `rma.mv()` and check the pooled estimate and the two variance components.
2. Call `ranef()`. It returns one table per random-effects term (districts, schools within districts) with the predicted effect (`intrcpt`), its standard error and a prediction interval; `level` changes the coverage and `vcov = TRUE` adds the covariance matrix of the predictions.
3. Call `ranef(expand = TRUE)` to repeat each district prediction on every row of the data, then add pooled estimate, district prediction and school prediction: the predicted true effect of each school.
4. Compare the spread of the predicted true effects with the spread of the observed effects (the shrinkage), and `predict()` for a new school drawn from the same population.
5. Fit a bivariate model with `struct = "GEN"` and see that `ranef()` returns a matrix with one row per trial.
6. Draw the district predictions with their intervals and the observed against the predicted effects.

```python
# Study-level predictions from multilevel models: schools nested in districts, then a bivariate model
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

sch = mf.load_dataset("dat.konstantopoulos2011")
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
dat = mf.load_dataset("dat.berkey1998")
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

## Output

What the code above prints:

```text
0.10617818181818182 0.06947468704377097
```

## Results

The pooled estimate is 0.1847. The variance between districts is 0.0651 and the variance between schools within a district is 0.0327. A new school from a new district would have a true effect with a 95% prediction interval from -0.450 to 0.820; that is wide because it carries both variance components and the uncertainty of the pooled estimate.

The district predictions run from -0.237 (district 58) to 0.534 (district 71), measured as deviations from the pooled estimate. Their intervals, on average 0.49 wide, exclude zero for 4 of the 11 districts (27, 58, 71, 86). The observed effects have a variance of 0.1062; the predicted true effects have a variance of 0.0695, about 65% of that: the model pulls every study towards what its district and the whole data set say.

### Multilevel model and pooled prediction (REML)

| Multilevel model and pooled prediction (REML) | Python |
|---|---|
| Pooled estimate | 0.184713 |
| Standard error | 0.0845559 |
| sigma^2.1 (between districts) | 0.0650619 |
| sigma^2.2 (between schools within districts) | 0.0327365 |
| Pooled prediction: estimate | 0.184713 |
| Pooled prediction: prediction interval lower | -0.450231 |
| Pooled prediction: prediction interval upper | 0.819657 |

### District BLUPs from ranef() (11 districts)

| District BLUPs from ranef() (11 districts) | Python |
|---|---|
| District 11: BLUP | -0.189986 |
| District 11: standard error | 0.16654 |
| District 11: interval lower | -0.516398 |
| District 11: interval upper | 0.136426 |
| District 27: BLUP | 0.240648 |
| District 27: standard error | 0.118859 |
| District 27: interval lower | 0.00768887 |
| District 27: interval upper | 0.473607 |
| District 71: BLUP | 0.534278 |
| District 71: standard error | 0.129789 |
| District 71: interval lower | 0.279896 |
| District 71: interval upper | 0.78866 |
| District 644: BLUP | -0.0121568 |
| District 644: standard error | 0.150422 |
| District 644: interval lower | -0.306979 |
| District 644: interval upper | 0.282665 |
| District 11: interval lower with level = 90 | -0.463919 |
| District 11: interval upper with level = 90 | 0.0839474 |
| Covariance of the BLUPs of districts 11 and 12 (vcov = TRUE) | 0.00370032 |
| Variance of the BLUP of district 11 (vcov = TRUE) | 0.0277355 |

### School BLUPs and predicted true effects (56 schools)

| School BLUPs and predicted true effects (56 schools) | Python |
|---|---|
| School 1 in the data: school BLUP | -0.0379467 |
| School 1 in the data: standard error of the BLUP | 0.163882 |
| School 1 in the data: predicted true effect | -0.0432195 |
| School 2 in the data: school BLUP | -0.0466338 |
| School 2 in the data: standard error of the BLUP | 0.163882 |
| School 2 in the data: predicted true effect | -0.0519066 |
| School 56 in the data: school BLUP | -0.0730497 |
| School 56 in the data: standard error of the BLUP | 0.155274 |
| School 56 in the data: predicted true effect | 0.0995067 |
| Covariance of the BLUPs of schools 1 and 2 (vcov = TRUE) | 0.0012304 |
| Variance of the observed effects | 0.106178 |
| Variance of the predicted true effects | 0.0694747 |

### Figure: District BLUPs and shrinkage

![District BLUPs and shrinkage, Python](blup-ranef-multilevel_files/blup-districts_Python.png)

The left panel of the figure shows the district predictions, sorted, with their 95% intervals; the right panel plots the predicted true effect of each school against its observed effect. Points above the dashed line moved up, points below moved down; the grey line is the pooled estimate.

### A general covariance structure: Berkey et al. (1998), struct = GEN

| A general covariance structure: Berkey et al. (1998), struct = GEN | Python |
|---|---|
| tau^2, attachment loss | 0.0299986 |
| tau^2, probing depth | 0.0218118 |
| Correlation of the random effects | 0.400749 |
| BLUP, trial 1, attachment loss | 0.0273562 |
| BLUP, trial 1, probing depth | 0.0920758 |
| BLUP, trial 2, attachment loss | -0.252564 |
| BLUP, trial 5, probing depth | 0.180747 |

With a general structure, `ranef()` returns a matrix of predictions: one row per trial and one column per variable in the random-effects formula.

## How to read this

The predicted random effect for a level (a district or a school) is the expected value of that random effect given the data and the estimated variance components. It is a predictor, not an estimate of a fixed parameter: that is why it is shrunken, and why its interval is a prediction interval. The predicted true effect of a school is the pooled estimate plus its district's prediction plus its own school prediction. The standard errors of the school predictions run from 0.069 to 0.166; schools in the same district share the district part of their prediction. `ranef(vcov = TRUE)` returns the covariance matrix within each term, not the covariance between terms, so you cannot get the standard error of the summed prediction from it alone. If you need one, use the marginal covariance matrix of the model (as on the weights page) or a parametric bootstrap.

Wolfgang Viechtbauer's reference pages for the functions used here: [`blup`](https://wviechtb.github.io/metafor/reference/blup.html), [`ranef`](https://wviechtb.github.io/metafor/reference/ranef.html).

## Credit

Inspired by the documentation of `ranef()`, `blup()` and `predict()` in the <code>metafor</code> project (https://www.metafor-project.org/doku.php/metafor, function manual at https://wviechtb.github.io/metafor/); see the original for the R version. The data come from Konstantopoulos (2011, Research Synthesis Methods, 2, 61-76) and Berkey et al. (1998, Statistics in Medicine, 17, 2537-2550).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
