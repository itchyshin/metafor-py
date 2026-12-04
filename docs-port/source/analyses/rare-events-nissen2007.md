# Rare events: Mantel-Haenszel, Peto and exact models compared

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Rare events: Mantel-Haenszel, Peto and exact models compared</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:comp_mh_different_software).

Checked against R <code>metafor</code> 5.3-4: 153 values, 9 of them above the tolerance of the check (largest difference 1.0e+00). The recorded reason is on the [details page](../r-check/analyses/rare-events-nissen2007.md).

## Description

When the outcome is rare, many trials in a meta-analysis have no event in one arm, and some have none in either arm. The
usual two-step analysis, which computes a log odds ratio and a variance per trial and then takes a weighted average, cannot
handle such trials as they are: the log odds ratio of a table with a zero cell is infinite. The standard repair is a
continuity correction, a small number added to the cells. The correction is arbitrary, and with sparse data the result depends on it.

Other methods avoid the per-trial log odds ratio altogether:

## Code

1. Load the data and build the 2x2 counts for myocardial infarction. Count the trials with zero cells.
2. Compute log odds ratios with `escalc` under four treatments of the zero cells (`add`, `to`, `drop00`) and pool each set with an inverse-variance model.
3. Fit the Mantel-Haenszel and Peto models from the counts. Fit the Mantel-Haenszel risk difference as well.
4. Fit four exact likelihood models with `rma.glmm`.
5. Repeat four of the methods for cardiovascular death.

```python
# Rare events: inverse-variance pooling with corrections, Mantel-Haenszel, Peto and exact models
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.nissen2007"))   # 42 trials of rosiglitazone against a comparator
mi = dat.rename(columns={"treat.infarction": "ai", "treat.total": "n1i",          # infarctions and patients, rosiglitazone
                         "cont.infarction": "ci", "cont.total": "n2i"})[["ai", "n1i", "ci", "n2i"]]
tabs = {name: mi[name] for name in mi.columns}   # the four count columns as keyword arguments

# How sparse are the tables?
both_zero = (mi["ai"] == 0) & (mi["ci"] == 0)
one_zero = (mi["ai"] == 0) ^ (mi["ci"] == 0)
print(dict(trials=len(mi), both_zero=int(both_zero.sum()), one_zero=int(one_zero.sum()), events=int((mi["ai"] + mi["ci"]).sum())))

# 1. Inverse-variance pooling of log odds ratios: the answer depends on the continuity correction
es_none    = mf.escalc("OR", add=0, **tabs)          # no correction
es_default = mf.escalc("OR", **tabs)                 # 1/2 where a cell is zero
es_drop00  = mf.escalc("OR", drop00=True, **tabs)    # and no-event trials set aside
es_all     = mf.escalc("OR", to="all", **tabs)       # 1/2 in every trial
iv_none    = mf.rma(es_none["yi"], es_none["vi"], method="EE")
iv_default = mf.rma(es_default["yi"], es_default["vi"], method="EE")
iv_drop00  = mf.rma(es_drop00["yi"], es_drop00["vi"], method="EE")
iv_all     = mf.rma(es_all["yi"], es_all["vi"], method="EE")
iv_re      = mf.rma(es_drop00["yi"], es_drop00["vi"], method="REML")   # random-effects version

# 2. Methods that work from the counts and need no correction for the pooled odds ratio
mh    = mf.rma_mh(**tabs)                  # Mantel-Haenszel odds ratio
peto  = mf.rma_peto(**tabs)                # Peto's one-step odds ratio
mh_rd = mf.rma_mh(measure="RD", **tabs)    # risk difference: no-event trials count

# 3. Exact within-trial likelihoods
um_fs = mf.rma_glmm(measure="OR", model="UM.FS", **tabs)                # fixed trial intercepts
um_rs = mf.rma_glmm(measure="OR", model="UM.RS", **tabs)                # random trial intercepts
cm_al = mf.rma_glmm(measure="OR", model="CM.AL", **tabs)                # conditional, approximate
cm_el = mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **tabs)   # conditional, exact, without heterogeneity

fits = dict(iv_none=iv_none, iv_default=iv_default, iv_drop00=iv_drop00, iv_all=iv_all, iv_re=iv_re,
            mh=mh, peto=peto, um_fs=um_fs, um_rs=um_rs, cm_al=cm_al, cm_el=cm_el)
first = lambda v: float(np.ravel(v)[0])
tab = pd.DataFrame({name: dict(k=f.k, odds_ratio=np.exp(first(f.beta)), lb=np.exp(first(f.ci_lb)), ub=np.exp(first(f.ci_ub)),
                               pval=first(f.pval)) for name, f in fits.items()}).T
print(tab.astype({"k": int}).round(3))

# 4. The second outcome, death from cardiovascular causes, with four of the methods
cv = dict(ai=dat["treat.death"], n1i=dat["treat.total"], ci=dat["cont.death"], n2i=dat["cont.total"])
cv_iv   = mf.rma(measure="OR", method="EE", drop00=True, **cv)
cv_mh   = mf.rma_mh(**cv)
cv_peto = mf.rma_peto(**cv)
cv_el   = mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **cv)
print(mf.predict(cv_peto, transf=np.exp))
```

These snippets run on their own from a clone of the repository (see Getting started).

Two remarks on the code.

- The data set has column names with a dot (`treat.infarction`). R reads them with `$`. Python renames them in one `rename` call and passes the four columns as keyword arguments.
- In R, `CM.EL` for odds ratios takes the noncentral hypergeometric density from the BiasedUrn package by default. That package was not installed here, and without it the call stops with a request to install it. The R snippet therefore asks for the density that <code>metafor</code> computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model. Python needs no such setting.

## Output

What the code above prints:

```text
{'trials': 42, 'both_zero': 4, 'one_zero': 26, 'events': 158}
             k  odds_ratio     lb     ub   pval
iv_none     12       1.286  0.895  1.848  0.174
iv_default  42       1.261  0.925  1.718  0.142
iv_drop00   38       1.286  0.940  1.759  0.116
iv_all      42       1.222  0.907  1.647  0.186
iv_re       38       1.286  0.940  1.759  0.116
mh          42       1.427  1.029  1.978  0.033
peto        42       1.428  1.031  1.979  0.032
um_fs       38       1.427  1.030  1.977  0.033
um_rs       38       1.345  0.967  1.870  0.079
cm_al       38       1.421  1.027  1.964  0.034
cm_el       38       1.426  1.029  1.975  0.033

   pred  ci.lb  ci.ub 
 1.6400 0.9801 2.7443 
```

## Results

### Inverse-variance pooling: four corrections, four answers

All fits are equal-effects models unless marked. "Trials used" shows what each choice does to the data.

- With no correction (`add = 0`), only the 12 trials with events in both arms can be used. The rest of the evidence is thrown away.
- The default adds 1/2 to all four cells of every trial with a zero cell. That includes the 4 trials with no infarction at all, which then enter with an "odds ratio" that reflects only the sizes of their arms. Setting them aside (`drop00 = TRUE`) moves the pooled odds ratio from 1.261 to 1.286.
- Adding 1/2 in every trial (`to = "all"`) gives 1.222.
- The random-effects model estimates tau^2 as 0 and so repeats the equal-effects result.

Across the corrections the odds ratio lies between 1.22 and 1.29, and no interval excludes 1 (p between 0.12 and 0.19).

### Mantel-Haenszel and Peto

| Quantity | Python |
|---|---|
| Mantel-Haenszel: trials used | 42 |
| Mantel-Haenszel: log odds ratio | 0.355517 |
| Mantel-Haenszel: standard error | 0.166621 |
| Mantel-Haenszel: odds ratio | 1.42692 |
| Mantel-Haenszel: CI lower | 1.02937 |
| Mantel-Haenszel: CI upper | 1.978 |
| Mantel-Haenszel: p value | 0.0328683 |
| Peto: trials used | 42 |
| Peto: log odds ratio | 0.356489 |
| Peto: standard error | 0.16634 |
| Peto: odds ratio | 1.42831 |
| Peto: CI lower | 1.03094 |
| Peto: CI upper | 1.97884 |
| Peto: p value | 0.032102 |
| Mantel-Haenszel: Cochran-Mantel-Haenszel statistic | 4.24347 |
| Mantel-Haenszel: its p value | 0.0394015 |
| Mantel-Haenszel: Tarone heterogeneity statistic | 32.2588 |
| Mantel-Haenszel: its p value (Tarone) | 0.690819 |
| Peto: heterogeneity statistic | 29.3607 |
| Peto: heterogeneity p value | 0.810237 |
| Risk difference (Mantel-Haenszel): trials used | 42 |
| Risk difference (Mantel-Haenszel): estimate | 0.00204422 |
| Risk difference (Mantel-Haenszel): standard error | 0.000951828 |
| Risk difference (Mantel-Haenszel): CI lower | 0.000178672 |
| Risk difference (Mantel-Haenszel): CI upper | 0.00390977 |
| Risk difference (Mantel-Haenszel): p value | 0.0317393 |

The Mantel-Haenszel odds ratio is 1.43 (1.03 to 1.98) and the Peto odds ratio is 1.43 (1.03 to 1.98, p = 0.03). The Peto
result is the one reported in the original article. Both functions list 42 trials, but the trials without events add nothing to either sum: they are counted, not used.

For the risk difference this is different. A trial with no events in 500 patients per arm is good evidence that the difference in risk is small, and the
Mantel-Haenszel risk difference uses it. The pooled difference is 0.0020 (0.0002 to 0.0039), about two additional infarctions per 1000 patients.

### Exact likelihood models

`UM.FS`, `CM.AL` and `CM.EL` give odds ratios of 1.43, 1.42 and 1.43, next to the Mantel-Haenszel and Peto values. All of them
estimate tau^2 as zero. `UM.RS` gives a lower value, 1.34 (0.97 to 1.87). It is the only one of the four that does not remove the
baseline risk of each trial (by a separate intercept or by conditioning) but models the baseline risks as draws from a normal distribution, which lets comparisons between
trials enter the estimate. The log-likelihoods of different model types have different constants and cannot be compared with each other.

The `CM.EL` model is fitted here without heterogeneity (`method = "EE"`). The version with heterogeneity is discussed under "Compared with R", because the three
languages behave differently for it and because the estimate of tau^2 is zero in any case.

### All methods in one figure

Grey: inverse-variance pooling, which needs a continuity correction. Black: methods that work from the counts.

R:

```r
# Pooled odds ratio of myocardial infarction by method, with 95% confidence intervals. Writes fig_methods_r.png.
library(metafor)

dat <- dat.nissen2007
mi <- data.frame(ai = dat$treat.infarction, n1i = dat$treat.total, ci = dat$cont.infarction, n2i = dat$cont.total)
iv <- function(...) rma(yi, vi, data = escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, ...), method = "EE")
glmm <- function(model, ...) rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = model, ...)
fits <- list(
   "Inverse variance, no correction"         = iv(add = 0),
   "Inverse variance, 1/2 where zero"        = iv(),
   "Inverse variance, 1/2 where zero, drop00" = iv(drop00 = TRUE),
   "Inverse variance, 1/2 in every trial"    = iv(to = "all"),
   "Mantel-Haenszel"                         = rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi),
   "Peto"                                    = rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi),
   "UM.FS"                                   = glmm("UM.FS"),
   "UM.RS"                                   = glmm("UM.RS"),
   "CM.AL"                                   = glmm("CM.AL"),
   "CM.EL"                                   = glmm("CM.EL", method = "EE", control = list(dnchgcalc = "dnoncenhypergeom")))
or <- sapply(fits, function(f) exp(coef(f))); lb <- sapply(fits, function(f) exp(f$ci.lb)); ub <- sapply(fits, function(f) exp(f$ci.ub))
rows <- rev(seq_along(fits))
shade <- ifelse(seq_along(fits) <= 4, "grey50", "black")   # grey: needs a continuity correction

png("fig_methods_r.png", width = 8, height = 5, units = "in", res = 150)
par(mar = c(4.5, 17, 1, 1))
plot(or, rows, log = "x", xlim = c(0.8, 2.1), pch = 15, col = shade, yaxt = "n", ylab = "", bty = "l",
     xlab = "Odds ratio of myocardial infarction (log scale)")
segments(lb, rows, ub, rows, lwd = 2, col = shade)
abline(v = 1, lty = "dotted")
axis(2, at = rows, labels = names(fits), las = 1, tick = FALSE)
dev.off()
```

Python:

```python
# Pooled odds ratio of myocardial infarction by method, with 95% confidence intervals. Writes fig_methods_py.png.
import warnings
warnings.simplefilter("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.nissen2007"))
tabs = dict(ai=dat["treat.infarction"], n1i=dat["treat.total"], ci=dat["cont.infarction"], n2i=dat["cont.total"])

def iv(**kw):
    es = mf.escalc("OR", **kw, **tabs)
    return mf.rma(es["yi"], es["vi"], method="EE")

fits = {
    "Inverse variance, no correction": iv(add=0),
    "Inverse variance, 1/2 where zero": iv(),
    "Inverse variance, 1/2 where zero, drop00": iv(drop00=True),
    "Inverse variance, 1/2 in every trial": iv(to="all"),
    "Mantel-Haenszel": mf.rma_mh(**tabs),
    "Peto": mf.rma_peto(**tabs),
    "UM.FS": mf.rma_glmm(measure="OR", model="UM.FS", **tabs),
    "UM.RS": mf.rma_glmm(measure="OR", model="UM.RS", **tabs),
    "CM.AL": mf.rma_glmm(measure="OR", model="CM.AL", **tabs),
    "CM.EL": mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **tabs),
}
first = lambda v: float(np.ravel(v)[0])
res = pd.DataFrame({name: dict(odds_ratio=np.exp(first(f.beta)), lb=np.exp(first(f.ci_lb)), ub=np.exp(first(f.ci_ub)))
                    for name, f in fits.items()}).T
rows = np.arange(len(res), 0, -1)
shade = ["0.5"] * 4 + ["black"] * (len(res) - 4)   # grey: needs a continuity correction

fig, ax = plt.subplots(figsize=(8, 5))
ax.hlines(rows, res["lb"], res["ub"], color=shade, linewidth=2)
ax.scatter(res["odds_ratio"], rows, marker="s", color=shade, zorder=3)
ax.axvline(1, color="black", linestyle=":")
ax.set_xscale("log")
ax.set_xticks([0.8, 1, 1.25, 1.5, 2], ["0.8", "1", "1.25", "1.5", "2"])
ax.minorticks_off()
ax.set_xlim(0.8, 2.1)
ax.set_yticks(rows, res.index)
ax.set_xlabel("Odds ratio of myocardial infarction (log scale)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("fig_methods_py.png", dpi=150)
```

![Python: pooled odds ratio by method](rare-events-nissen2007_files/fig_methods_py.png)

The figure is drawn with matplotlib from the fitted models.

### The second outcome: cardiovascular death

Deaths are rarer still: 39 against 22, and 19 of the 42 trials have none in either arm.

| Quantity | Python |
|---|---|
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: trials used | 23 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: log odds ratio | 0.268648 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: standard error | 0.247796 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: odds ratio | 1.30819 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI lower | 0.804911 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI upper | 2.12616 |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: p value | 0.278299 |
| Mantel-Haenszel: trials used | 42 |
| Mantel-Haenszel: log odds ratio | 0.529404 |
| Mantel-Haenszel: standard error | 0.278358 |
| Mantel-Haenszel: odds ratio | 1.69792 |
| Mantel-Haenszel: CI lower | 0.983963 |
| Mantel-Haenszel: CI upper | 2.92992 |
| Mantel-Haenszel: p value | 0.0571865 |
| Peto: trials used | 42 |
| Peto: log odds ratio | 0.494705 |
| Peto: standard error | 0.262667 |
| Peto: odds ratio | 1.64001 |
| Peto: CI lower | 0.980088 |
| Peto: CI upper | 2.74429 |
| Peto: p value | 0.0596471 |
| CM.EL, no heterogeneity: trials used | 23 |
| CM.EL, no heterogeneity: log odds ratio | 0.508467 |
| CM.EL, no heterogeneity: standard error | 0.272547 |
| CM.EL, no heterogeneity: odds ratio | 1.66274 |
| CM.EL, no heterogeneity: CI lower | 0.974612 |
| CM.EL, no heterogeneity: CI upper | 2.83672 |
| CM.EL, no heterogeneity: p value | 0.0620959 |
| CM.EL, no heterogeneity: tau^2 | 0 |
| CM.EL, no heterogeneity: log-likelihood | -14.7348 |

The gap between the approaches is wider here: 1.31 for inverse-variance pooling with the default correction, against 1.70 (Mantel-Haenszel),
1.64 (Peto; 0.98 to 2.74, as in the original article) and 1.66 (`CM.EL`).

## How to read this

Every method that works from the counts except `UM.RS` puts the odds ratio for infarction near 1.4 with an interval that just excludes 1; `UM.RS` gives 1.34 with an interval that includes 1 (see the exact likelihood section). Every inverse-variance analysis with a continuity correction puts it near 1.25 with an interval that includes 1. The data are the same. Adding 1/2 to a trial with 0 against 2 events turns an unbounded odds ratio into a moderate one, and the many trials with a zero cell are exactly the ones that get changed. Many of these trials also have arms of unequal size, in which case a fixed correction is known to distort the per-trial odds ratio further. They carry no information about an odds ratio and are ignored by the Mantel-Haenszel, Peto and likelihood methods.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:comp_mh_different_software).

## Not yet available

Each point below was tried in Python and R for this page.

- **`CM.EL` with heterogeneity for these data.** The fit runs in Python, but the `optimizer` and `optmethod` settings have no visible effect and the reported log-likelihood does not match R (see above). The estimate and its standard error are sound (they equal the analytic values of the model without heterogeneity).
- **R, standard error of `CM.EL`.** Differs from the analytic value by 2e-5 (R, with the non-default density setting); the cause was not tested, and a numerical Hessian is one candidate. Python is accurate to machine precision for the model without heterogeneity.
- **R, `CM.EL` for odds ratios without BiasedUrn.** Needs `control = list(dnchgcalc = "dnoncenhypergeom")`; the default call stops and asks for the package. Not an issue in Python.
- **Python, the engine behind `rma.glmm`.** lme4 is not used. For these data this made no difference to `UM.FS` and `UM.RS` at the 1e-6 level; for other data it can (see the page on Stijnen et al., 2010).

Everything else on this page (`escalc` with `add`, `to`, `drop00`; `rma`; `rma.mh` for odds ratios and risk differences; `rma.peto`; `rma.glmm` with `UM.FS`, `UM.RS`, `CM.AL` and `CM.EL` without heterogeneity; `predict` with a back-transformation) runs in R and in Python.

## Credit

Inspired by the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) and the Yusuf et al. (1985) page (https://www.metafor-project.org/doku.php/analyses:yusuf1985) of the <code>metafor</code> project wiki; see the originals for the R version. This page has no direct counterpart there. The code, the figures and the text were written for this project. The data are those of Nissen and Wolski (2007), as provided in `dat.nissen2007` of the metadat package.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
