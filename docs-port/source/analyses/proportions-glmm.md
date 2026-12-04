# Pooling single proportions: transformations against a binomial model

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Pooling single proportions: transformations against a binomial model</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:stijnen2010).

Checked against R <code>metafor</code> 5.3-4: 120 values, 4 of them above the tolerance of the check (largest difference 2.9e-02). The recorded reason is on the [details page](../r-check/analyses/proportions-glmm.md).

## Description

Many meta-analyses pool one proportion per study: a response rate, a prevalence, a complication rate. The classical route
has two steps. Each study is first reduced to an effect size and a sampling variance on some scale, and the effect sizes
are then pooled as if they were normally distributed with known variances. The scale is a choice, and there are four common ones:

| Measure | Scale | Sampling variance | Weak point |
|---|---|---|---|
| `"PR"` | the proportion itself | p(1 - p)/n | intervals can leave the range 0 to 1; the variance is zero when p is 0 or 1 |
| `"PLO"` | logit, log(p/(1 - p)) | 1/x + 1/(n - x) | undefined when x is 0 or n, so a correction is added |
| `"PAS"` | arcsine of the square root of p | 1/(4n) | the pooled value is harder to interpret; back-transformation is approximate |
| `"PFT"` | Freeman-Tukey double arcsine | 1/(4n + 2) | the back-transformation needs a sample size, and the choice matters |

## Code

1. Load the data.
2. Compute the effect sizes on the four scales with `escalc`, and fit a random-effects model (REML) to each.
3. Back-transform the pooled value, its confidence interval and its prediction interval to proportions with `predict`.
4. For the logit, compare three corrections for the studies with 100%.
5. Fit the binomial model with `rma.glmm`, and the normal model by maximum likelihood for a like-for-like comparison.
6. Vary the binomial model: Laplace approximation in place of adaptive quadrature, and no heterogeneity.

```python
# Pooling single proportions: four transformations under a normal model, and a binomial model
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.pritz1997"))   # 14 studies: xi patients improved out of ni treated
counts = dict(xi=dat["xi"], ni=dat["ni"])

# Step 1: one effect size and sampling variance per study, on four scales
# (PR raw proportion, PLO logit, PAS arcsine square root, PFT Freeman-Tukey double arcsine)
es = {m: mf.escalc(m, **counts) for m in ("PR", "PLO", "PAS", "PFT")}

# Step 2: random-effects model with a normal within-study model (REML)
fit_pr, fit_plo, fit_pas, fit_pft = (mf.rma(e["yi"], e["vi"]) for e in es.values())

# Back to proportions; the Freeman-Tukey back-transformation needs a sample size (here the harmonic mean)
print(mf.predict(fit_pr))
print(mf.predict(fit_plo, transf=mf.transf_ilogit))
print(mf.predict(fit_pas, transf=mf.transf_iarcsin))
print(mf.predict(fit_pft, transf=mf.transf_ipft_hm, targs=dict(ni=dat["ni"].to_numpy())))

# The logit needs a correction for studies in which every patient improved: three choices
es_all, es_small = mf.escalc("PLO", to="all", **counts), mf.escalc("PLO", add=0.1, **counts)
plo_all   = mf.rma(es_all["yi"], es_all["vi"])       # 1/2 in every study
plo_small = mf.rma(es_small["yi"], es_small["vi"])   # 0.1 where needed

# Binomial within-study model: no transformation of the single studies, no correction
fit_ml   = mf.rma(es["PLO"]["yi"], es["PLO"]["vi"], method="ML")   # normal model, ML, for comparison
fit_glmm = mf.rma_glmm(measure="PLO", **counts)                    # logistic model with a random intercept
print(fit_glmm)
print(mf.predict(fit_glmm, transf=mf.transf_ilogit))

# Two variations: Laplace approximation in place of 7 quadrature points, and a model without heterogeneity
glmm_laplace = mf.rma_glmm(measure="PLO", nAGQ=1, **counts)
glmm_ee      = mf.rma_glmm(measure="PLO", method="EE", **counts)
```

These snippets run on their own from a clone of the repository (see Getting started).

The R snippet keeps one data frame per scale, as `escalc` returns the data with `yi` and `vi` added. The Python snippet
holds the four results in a dictionary built by a comprehension and unpacks the four fits from a generator; the counts
travel as keyword arguments (`**counts`).

## Output

What the code above prints:

```text
   pred     se  ci.lb  ci.ub  pi.lb  pi.ub 
 0.7968 0.0423 0.7138 0.8797 0.5306 1.0629 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.7575 0.6605 0.8337 0.4661 0.9179 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.8130 0.7040 0.9016 0.4145 0.9995 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.8029 0.7022 0.8893 0.4646 0.9989 


Random-Effects Model (k = 14; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.5893
tau (square root of estimated tau^2 value):      0.7677
I^2 (total heterogeneity / total variability):   67.79%
H^2 (total variability / sampling variability):  3.10

Tests for Heterogeneity:
Wld(df = 13) = 25.0979, p-val = 0.0224
LRT(df = 13) = 42.2324, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  1.3766  0.2884  4.7735  <.0001  0.8114  1.9418  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.7984 0.6924 0.8746 0.4426 0.9518 
```

## Results

### The data in one line

| Quantity | Python |
|---|---|
| Studies | 14 |
| Patients | 326 |
| Patients improved | 246 |
| Proportion from the summed counts | 0.754601 |
| Studies in which every patient improved | 2 |
| Harmonic mean of the sample sizes | 12.5875 |

Adding up all patients gives 246 of 326, or 0.755. This ignores differences between studies and serves only as a reference.

### Four scales, one normal model

Estimates, standard errors and tau^2 are on the scale of the measure and cannot be compared between measures. The rows
"proportion", "CI" and "prediction interval" are back-transformed and can.

| Scale | Pooled proportion (95% CI) | 95% prediction interval |
|---|---|---|
| Raw proportion | 0.797 (0.714 to 0.880) | 0.531 to 1.063 |
| Logit | 0.757 (0.661 to 0.834) | 0.466 to 0.918 |
| Arcsine | 0.813 (0.704 to 0.902) | 0.414 to 0.999 |
| Freeman-Tukey | 0.803 (0.702 to 0.889) | 0.465 to 0.999 |

The pooled proportion runs from 0.76 (logit) to 0.81 (arcsine). The raw scale gives a prediction interval that ends above 1,
which is not a possible proportion. The two arcsine scales stay inside the range but their prediction intervals end almost at 1.

### The correction for the logit

The logit of 10 out of 10 is infinite. By default `escalc` adds 1/2 to the events and to the non-events of the studies
that need it (`add = 1/2`, `to = "only0"`). Two other choices:

| Quantity | Python |
|---|---|
| 1/2 where needed (default): estimate | 1.13891 |
| 1/2 where needed (default): standard error | 0.241478 |
| 1/2 where needed (default): tau^2 | 0.364588 |
| 1/2 where needed (default): I^2 | 56.5596 |
| 1/2 where needed (default): proportion | 0.757479 |
| 1/2 where needed (default): CI lower | 0.660522 |
| 1/2 where needed (default): CI upper | 0.833716 |
| 1/2 where needed (default): prediction interval lower | 0.466135 |
| 1/2 where needed (default): prediction interval upper | 0.91785 |
| 1/2 in every study: estimate | 1.0694 |
| 1/2 in every study: standard error | 0.222013 |
| 1/2 in every study: tau^2 | 0.305247 |
| 1/2 in every study: I^2 | 54.1452 |
| 1/2 in every study: proportion | 0.744482 |
| 1/2 in every study: CI lower | 0.653455 |
| 1/2 in every study: CI upper | 0.81825 |
| 1/2 in every study: prediction interval lower | 0.475613 |
| 1/2 in every study: prediction interval upper | 0.903473 |
| 0.1 where needed: estimate | 1.07004 |
| 0.1 where needed: standard error | 0.237171 |
| 0.1 where needed: tau^2 | 0.32175 |
| 0.1 where needed: I^2 | 52.9992 |
| 0.1 where needed: proportion | 0.744605 |
| 0.1 where needed: CI lower | 0.646844 |
| 0.1 where needed: CI upper | 0.822721 |
| 0.1 where needed: prediction interval lower | 0.466307 |
| 0.1 where needed: prediction interval upper | 0.906791 |

The pooled proportion is 0.757 with the default, 0.744 when 1/2 is added in every study and 0.745 when 0.1 is added where needed.
The differences are modest here, but none of the three numbers has a better claim than the others: the correction is a convention, not an estimate.

### Normal against binomial model

Both models below are fitted by maximum likelihood on the logit scale, so they differ only in the within-study model.

- The binomial model gives a pooled proportion of 0.798 (0.692 to 0.875); the normal model on the logit scale gives 0.754 (0.661 to 0.827).
- The binomial model sees about twice the heterogeneity: tau^2 is 0.59 against 0.30. Its prediction interval is wider at both ends (0.44 to 0.95 against 0.49 to 0.91).
- `rma.glmm` reports two heterogeneity tests. The Wald-type test gives 25.1 (p = 0.022) and the likelihood ratio test 42.2 (p = 0.00006). With sparse studies the two can be far apart, as here.
- The default uses adaptive Gauss-Hermite quadrature with 7 points. The Laplace approximation (`nAGQ = 1`) gives almost the same proportion (0.7981 against 0.7984) and a slightly smaller tau^2 (0.573 against 0.589).
- Without heterogeneity (`method = "EE"`) the binomial model returns 0.7546, which is the proportion from the summed counts. This is a useful check that the model does what it says.

### All methods in one figure

R:

```r
# Pooled proportion by method: point estimate, 95% confidence interval (thick) and 95% prediction interval (thin).
# Writes fig_compare_r.png.
library(metafor)

dat <- dat.pritz1997
fit <- function(m) rma(yi, vi, data = escalc(measure = m, xi = xi, ni = ni, data = dat))
row <- function(p) c(pred = p$pred, ci.lb = p$ci.lb, ci.ub = p$ci.ub, pi.lb = p$pi.lb, pi.ub = p$pi.ub)
res <- as.data.frame(rbind(
   "Raw proportion"            = row(predict(fit("PR"))),
   "Logit"                     = row(predict(fit("PLO"), transf = transf.ilogit)),
   "Arcsine"                   = row(predict(fit("PAS"), transf = transf.iarcsin)),
   "Freeman-Tukey"             = row(predict(fit("PFT"), transf = transf.ipft.hm, targs = list(ni = dat$ni))),
   "Binomial model (rma.glmm)" = row(predict(rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat), transf = transf.ilogit))))
rows <- rev(seq_len(nrow(res)))

png("fig_compare_r.png", width = 8, height = 4.5, units = "in", res = 150)
par(mar = c(4.5, 13, 1, 1))
plot(res$pred, rows, xlim = c(0.35, 1.1), ylim = c(-0.8, 5.5), pch = 15, yaxt = "n", ylab = "", xlab = "Pooled proportion improved", bty = "l")
segments(res$pi.lb, rows, res$pi.ub, rows, lwd = 1)
segments(res$ci.lb, rows, res$ci.ub, rows, lwd = 4)
abline(v = 1, lty = "dotted")
axis(2, at = rows, labels = rownames(res), las = 1, tick = FALSE)
legend("bottomleft", lwd = c(4, 1), legend = c("95% confidence interval", "95% prediction interval"), bty = "n")
dev.off()
```

Python:

```python
# Pooled proportion by method: point estimate, 95% confidence interval (thick) and 95% prediction interval (thin).
# Writes fig_compare_py.png.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.pritz1997"))
counts = dict(xi=dat["xi"], ni=dat["ni"])

def fit(m):
    es = mf.escalc(m, **counts)
    return mf.rma(es["yi"], es["vi"])

preds = {
    "Raw proportion": mf.predict(fit("PR")),
    "Logit": mf.predict(fit("PLO"), transf=mf.transf_ilogit),
    "Arcsine": mf.predict(fit("PAS"), transf=mf.transf_iarcsin),
    "Freeman-Tukey": mf.predict(fit("PFT"), transf=mf.transf_ipft_hm, targs=dict(ni=dat["ni"].to_numpy())),
    "Binomial model (rma_glmm)": mf.predict(mf.rma_glmm(measure="PLO", **counts), transf=mf.transf_ilogit),
}
res = pd.DataFrame({name: {c: float(getattr(p, c)[0]) for c in ("pred", "ci_lb", "ci_ub", "pi_lb", "pi_ub")}
                    for name, p in preds.items()}).T
rows = range(len(res), 0, -1)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hlines(rows, res["pi_lb"], res["pi_ub"], color="black", linewidth=1, label="95% prediction interval")
ax.hlines(rows, res["ci_lb"], res["ci_ub"], color="black", linewidth=4, label="95% confidence interval")
ax.plot(res["pred"], rows, "s", color="black")
ax.axvline(1, color="black", linestyle=":")
ax.set_yticks(list(rows), res.index)
ax.set_xlim(0.35, 1.1)
ax.set_ylim(-0.8, len(res) + 0.5)
ax.set_xlabel("Pooled proportion improved")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower left", frameon=False)
fig.tight_layout()
fig.savefig("fig_compare_py.png", dpi=150)
```

![Python: pooled proportion by method](proportions-glmm_files/fig_compare_py.png)

The figure is drawn with matplotlib from the numbers that `predict` returns.

### One call in place of two steps

`rma` also accepts the counts directly (`rma(measure = "PLO", xi = xi, ni = ni)`) and computes the effect sizes itself. The table compares
that call with the two-step route used above.

| Quantity | Python |
|---|---|
| PR: estimate from rma(measure = ...) | 0.796752 |
| PR: tau^2 from rma(measure = ...) | 0.0166498 |
| PR: estimate from escalc() then rma() | 0.796752 |
| PLO: estimate from rma(measure = ...) | 1.13891 |
| PLO: tau^2 from rma(measure = ...) | 0.364588 |
| PLO: estimate from escalc() then rma() | 1.13891 |
| PAS: estimate from rma(measure = ...) | 1.09444 |
| PAS: tau^2 from rma(measure = ...) | 0.0247495 |
| PAS: estimate from escalc() then rma() | 1.12363 |
| PFT: estimate from rma(measure = ...) | 1.06842 |
| PFT: tau^2 from rma(measure = ...) | 0.0183172 |
| PFT: estimate from escalc() then rma() | 1.08468 |

For `"PAS"` and `"PFT"` the Python one-step call gives a different value; see "Compared with R".

## How to read this

On the logit scale a study's estimate and its variance are tied together: the closer a study is to 0% or 100%, the larger its variance, so studies at 100% get a corrected value below 100% and the largest sampling variances of all, are pulled down and then down-weighted, and the pooled value is biased toward 50%. Measures such as the Freeman-Tukey transformation have variances that depend only on the sample size, which removes that tie. The price is the back-transformation, which needs a sample size: using the harmonic mean (12.6 here) is a convention that can misbehave when the sample sizes differ a lot. With proportions near 1 the intervals leave the range.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:stijnen2010).

## Not yet available

Each point below was tried in Python and R for this page.

- **`rma` called with counts for `"PAS"` or `"PFT"`.** The call runs but applies the 1/2 correction where R does not (see above). Use `escalc` and then `rma`, or pass `add=0`. R is not affected.
- **The engine behind `rma.glmm`.** lme4 is not used; the Python package has its own fitting code. How close the results of the model on this page are to R's, including the Laplace variant, is given by the badge at the top of the page and the R check page it links to. Models with two arms can differ more; see the page on rare events.

Everything else on this page (`escalc` and `rma` with `"PR"`, `"PLO"`, `"PAS"`, `"PFT"`, `add` and `to`, `predict` with `transf.ilogit`, `transf.iarcsin` and `transf.ipft.hm` with `targs`, `rma.glmm` with `nAGQ` and `method = "EE"`) runs in R and in Python.

## Credit

Inspired by the Miller (1978) page (https://www.metafor-project.org/doku.php/analyses:miller1978) and the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) of the <code>metafor</code> project wiki; see the originals for the R version. The code, the figures and the text on this page were written for this project. The data are those in `dat.pritz1997` of the metadat package.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
