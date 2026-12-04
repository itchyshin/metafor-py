# Confidence intervals for R2 in a meta-regression

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Confidence intervals for R2 in a meta-regression</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:ci_for_r2).

Checked against R <code>metafor</code> 5.3-4: 23 values, largest difference 4.8e-13. [Details](../r-check/notes/ci-for-r2.md)

## Description

In a mixed-effects meta-regression, `rma` reports R2: the percentage by which the moderators reduce the among-study variance (tau^2) compared with the model without moderators. It is a point estimate only, and no standard error or confidence interval is given. R2 is hard to give an interval for. It is truncated at zero, it is a ratio of two estimated variances, and with a few dozen studies the variances are imprecise, so the usual normal-theory interval is not appropriate. A common remedy is the bootstrap: resample whole studies with replacement, refit both models, recompute R2, and read an interval off the distribution of the resampled values.

The data are the studies in `dat.bangertdrowns2004` (writing-to-learn interventions, standardised mean differences) from the metadat collection, restricted to the 44 studies with complete
values for the two moderators used: `length` (number of weeks of the intervention) and `meta` (whether the intervention included metacognitive prompts). The data rows are not printed here.

## Code

1. Keep the studies with complete data and fit the random-effects model with and without the two moderators; R2 comes from the fit with moderators.
2. Read the 2000 sets of resample indices and recompute R2 for each (study-level case bootstrap).
3. Compute the percentile, basic and BCa intervals; the BCa acceleration comes from a leave-one-out jackknife of R2.
4. Draw the distribution of the bootstrap R2 with the estimate and the intervals marked.

```python
# Bootstrap confidence intervals for R2 in a meta-regression (study-level case resampling)
import numpy as np
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

d = mf.load_dataset("dat.bangertdrowns2004")
cols = {c: np.asarray(d[c], dtype=float) for c in ("yi", "vi", "length", "meta")}
ok = np.all([~np.isnan(v) for v in cols.values()], axis=0)           # 44 studies with all variables
yi, vi = cols["yi"][ok], cols["vi"][ok]
X = np.column_stack([cols["length"][ok], cols["meta"][ok]])
k = len(yi)

# Full-data fit: R2 is the percent reduction in tau^2 relative to the model without moderators
fit0 = mf.rma_uni(yi, vi, method="REML")
fit1 = mf.rma_uni(yi, vi, mods=X, method="REML")
print(fit0.tau2, fit1.tau2, fit1.R2)

# R2 of the same model for any set of rows (NaN if the fit fails)
def r2_of(rows):
    try:
        return float(mf.rma_uni(yi[rows], vi[rows], mods=X[rows], method="REML").R2)
    except Exception:
        return np.nan

# Case bootstrap: whole studies are resampled; the indices are read from a shared file so every language uses the same resamples
idx = np.loadtxt("boot-indices.csv", delimiter=",", dtype=int) - 1     # file is 1-based
boot = np.array([r2_of(row) for row in idx])
est = float(fit1.R2)
boot_ok = boot[~np.isnan(boot)]

# Percentile, basic and BCa intervals (95%)
alpha = np.array([0.025, 0.975])
ci_pct = np.quantile(boot_ok, alpha)                                   # linear interpolation = R type 7
ci_basic = 2 * est - ci_pct[::-1]
# BCa: bias correction from the share of resamples below the estimate, acceleration from a leave-one-out jackknife
z0 = norm.ppf(np.mean(boot_ok < est))
jack = np.array([r2_of(np.delete(np.arange(k), i)) for i in range(k)])
L = (k - 1) * (est - jack)
acc = np.sum(L**3) / (6 * np.sum(L**2) ** 1.5)
zq = norm.ppf(alpha)
adj = norm.cdf(z0 + (z0 + zq) / (1 - acc * (z0 + zq)))
ci_bca = np.quantile(boot_ok, adj)
print(ci_pct, ci_basic, ci_bca)
print(boot_ok.mean(), boot_ok.std(ddof=1), np.mean(boot_ok == 0), np.isnan(boot).sum())

# Figure: distribution of the bootstrap R2 with the three intervals marked
fig, ax = plt.subplots(figsize=(8, 5.5), dpi=200)
ax.hist(boot_ok, bins=np.arange(0, np.ceil(boot_ok.max() / 5) * 5 + 0.1, 2.5), color="0.85", edgecolor="white")
ax.axvline(est, color="black", lw=2, label="Estimate")
for v in ci_pct:
    ax.axvline(v, color="firebrick", ls="--", lw=2, label="Percentile 95%" if v == ci_pct[0] else None)
for v in ci_bca:
    ax.axvline(v, color="steelblue", ls=":", lw=2, label="BCa 95%" if v == ci_bca[0] else None)
ax.set(title="Bootstrap distribution of R2", xlabel="R2 (percent)", ylabel="Number of resamples")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("ci-for-r2-Python.png")
```

These snippets run on their own from a clone of the repository (see Getting started) and the file `boot-indices.csv` is in the working directory.

## Output

What the code above prints:

```text
0.04667542578881408 0.041323354306984285 11.466572380176206
[ 0.         69.56526545] [-46.63212068  22.93314476] [ 0.       52.676381]
21.056742014818106 20.144663111462783 0.216 0
```

## Results

With the two moderators the estimated R2 is 11.5 percent (tau^2 falls from 0.0467 to 0.0413). The interval is very wide: the percentile interval runs from 0.0 to 69.6 percent,
and the BCa interval from 0.0 to 52.7 percent. About 22 percent of the resamples give R2 = 0, because in those resamples the moderators do not reduce the variance at all.
The mean of the bootstrap R2 (21.1) is far above the estimate (11.5), a sign of upward bias from the truncation at zero.

### Full-data fit (44 studies)

| Full-data fit (44 studies) | Python |
|---|---|
| Among-study variance, no moderators | 0.0466754 |
| Residual among-study variance, with moderators | 0.0413234 |
| R2 (percent) | 11.4666 |
| Omnibus test QM (2 df) | 7.26412 |
| p value of QM | 0.0264616 |
| Coefficient: Intercept | 0.0274432 |
| Standard error: Intercept | 0.0835807 |
| Coefficient: length | 0.0111547 |
| Standard error: length | 0.00742564 |
| Coefficient: meta | 0.16849 |
| Standard error: meta | 0.0963624 |

### 95% intervals for R2 (percent)

| 95% intervals for R2 (percent) | Python |
|---|---|
| Percentile: lower | 0 |
| Percentile: upper | 69.5653 |
| Basic: lower | -46.6321 |
| Basic: upper | 22.9331 |
| BCa: lower | 0 |
| BCa: upper | 52.6764 |
| BCa bias correction z0 | -0.243007 |
| BCa acceleration | -0.0144823 |

### Figure

The figure shows the bootstrap distribution, drawn with matplotlib. The solid line is the estimate, dashed lines are the percentile limits and dotted lines the BCa limits.

![Bootstrap distribution of R2, drawn in Python](ci-for-r2_files/ci-for-r2-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:ci_for_r2).

## How to read this

The moderators explain 11.5 percent of the heterogeneity (tau squared falls from 0.0467 to 0.0413), but 44 studies cannot pin that down. The percentile interval runs from 0 to 69.6 percent and the BCa interval from 0 to 52.7 percent. About 22 percent of the resamples give an R squared of exactly 0, because the estimate is cut off there, so the bootstrap mean (21.1) lies above the estimate. The basic interval starts at -46.6 percent, which is impossible, so report the percentile or BCa interval.


## Not yet available

Nothing needed here is missing in Python. The R `boot` package itself has no counterpart used on this page; the resampling and interval formulas are written out in the code.

## Source

Inspired by the page "Confidence intervals for R2 in meta-regression models" on the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/tips:ci_for_r2); see the original for the R version. This page is written independently, with its own text, code, model and figures.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
