# Forest plot in a RevMan-like layout

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot in a RevMan-like layout</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_revman).

Checked against R <code>metafor</code> 5.3-4: 35 values, largest difference 4.3e-14. [Details](../r-check/plots/forest-plot-revman.md)

## Description

Systematic reviews written with the Cochrane software RevMan usually show each trial on one row: the number of events and participants in each arm, a square sized by the trial's weight, the odds ratio with its confidence interval, and a diamond for the pooled result. The data are invented for this page, describe no real trial, and are stored in `trials.csv` (written by `make_data.R`). Trial E has no events in either arm; such a trial carries no information about an odds ratio, so `escalc(..., drop00 = TRUE)` sets its effect size to missing and the model is fitted to the other seven.

The pooled result is a random-effects model with the DerSimonian-Laird estimator of the between-trial variance, as in many RevMan reviews.
The layout uses only options of `forest`: count columns through `ilab`, weights through `showweights`, a log-scaled axis labelled in odds ratios through `atransf` and `at`,
and column headings through `header`.

## Code

1. Read the eight trials (columns `trial`, `ai`, `n1i`, `ci`, `n2i`).
2. Compute log odds ratios and their sampling variances with `escalc`, dropping the double-zero trial (`drop00`).
3. Fit the random-effects model with the DerSimonian-Laird estimator.
4. Draw the forest plot with count columns (`ilab`), weights, odds-ratio axis labels and a summary diamond.

```python
# Forest plot in a RevMan-like layout: counts, weights and odds ratios beside the squares
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.read_csv("trials.csv")   # columns: trial, ai, n1i, ci, n2i (invented data)

# Log odds ratios; a trial with no events in both arms carries no information and is dropped
dat = mf.escalc(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat, drop00=True)
slab = list(dat["trial"])

# Random-effects model, DerSimonian-Laird estimator
res = mf.rma(dat["yi"], dat["vi"], method="DL", slab=slab)
print(res)

# Weights in percent (trial E, dropped, has none)
wt = mf.weights(res)

cnt = lambda e, n: [f"{int(a)}/{int(b)}" for a, b in zip(e, n)]
ilab = np.column_stack([cnt(dat["ai"], dat["n1i"]), cnt(dat["ci"], dat["n2i"])])   # one row per trial, trial E included
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-9, 6), ylim=(-4.5, 10), alim=np.log([0.03, 6]),
              ilab=ilab, ilab_xpos=[-6.2, -4.4], ilab_lab=["Treatment", "Control"],
              header=["Trial", "Odds ratio [95% CI]"], mlab="Total (random effects)",
              xlab="Odds ratio (log scale)", showweights=True, cex=0.85, draw=False)

# Heterogeneity line for the foot of the figure, built from the fitted model, plus direction labels beside the null value
het = f"Heterogeneity: Q = {res.QE:.2f}, df = {int(res.k) - 1}, p = {res.QEp:.3f}; I2 = {res.I2:.0f}%; tau2 = {res.tau2:.2f}"
tr = r["trace"]
tr.text([-0.2, 0.2], -3.7, ["Favours treatment", "Favours control"], pos=[2, 4], cex=0.85, font=3)
tr.text(-9, -2, het, pos=4, cex=0.8)
fig, ax = render(tr, figsize=(9, 5)); fig.set_size_inches(9, 5)
# The renderer draws every label in regular weight and small tick labels; set the headings bold and the ticks to the size used by R
for t in ax.texts:
    if t.get_text() in ("Trial", "Treatment", "Control", "Odds ratio [95% CI]"):
        t.set_fontweight("bold")
ax.tick_params(axis="x", labelsize=8.5)
fig.savefig("forest_Python.png", dpi=200); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started) and `trials.csv` is in the working directory.

## Figures

![Forest plot of seven trials drawn in Python](forest-plot-revman_files/forest_Python.png)

The x range is wider than the confidence limits need (`xlim` up to 6 on the log scale) so that the weight column does not touch the long interval of Trial D and Trial F.

## Results

### Random-effects model (DL)

| Random-effects model (DL) | Python |
|---|---|
| Pooled log odds ratio | -0.440689 |
| Standard error | 0.272816 |
| z value | -1.61533 |
| p value | 0.106238 |
| CI lower (log scale) | -0.975399 |
| CI upper (log scale) | 0.0940204 |
| Pooled odds ratio | 0.643593 |
| Odds ratio, CI lower | 0.377042 |
| Odds ratio, CI upper | 1.09858 |
| tau^2 | 0.296872 |
| I^2 (percent) | 62.6946 |
| H^2 | 2.68058 |
| Q statistic (6 df) | 16.0835 |
| p value of the Q test | 0.0133128 |

### Trial-level quantities (seven trials)

| Trial-level quantities (seven trials) | Python |
|---|---|
| Trial A: log odds ratio | -0.74444 |
| Trial A: sampling variance | 0.180482 |
| Trial A: weight (percent) | 15.5919 |
| Trial B: log odds ratio | -2.02815 |
| Trial B: sampling variance | 0.642982 |
| Trial B: weight (percent) | 7.91916 |
| Trial C: log odds ratio | -0.427038 |
| Trial C: sampling variance | 0.0754027 |
| Trial C: weight (percent) | 19.9929 |
| Trial D: log odds ratio | 0.0870114 |
| Trial D: sampling variance | 0.753788 |
| Trial D: weight (percent) | 7.08399 |
| Trial F: log odds ratio | 0.834226 |
| Trial F: sampling variance | 0.153309 |
| Trial F: weight (percent) | 16.533 |
| Trial G: log odds ratio | -0.741087 |
| Trial G: sampling variance | 0.236753 |
| Trial G: weight (percent) | 13.9477 |
| Trial H: log odds ratio | -0.630432 |
| Trial H: sampling variance | 0.0962782 |
| Trial H: weight (percent) | 18.9313 |

## How to read this

Each square marks a trial's odds ratio; its size grows with the weight, and the line is the 95% confidence interval. An arrowhead means the interval runs beyond the axis range (here Trial B, whose lower confidence limit lies just below the left end of the axis at 0.03). Trial E is absent because it was dropped. The centre is the pooled odds ratio, 0.64, and the tips are the 95% confidence limits, 0.38 and 1.10. The interval includes 1, so the pooled effect is not distinguishable from no effect at the 5% level (p = 0.106). The trials disagree more than chance explains (Q(6) = 16.08, p = 0.013, I^2 = 63%).

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_revman).

## Not yet available

The extra items on this page (direction labels, a heterogeneity line) are drawn in both languages. In R they are `text` calls after `forest`; in Python they are calls of the `text` method of the trace that `forest(..., draw=False)` returns,
before it is rendered. What the two do not share is the full set of R's graphics options: the Python renderer ignores the italic font setting (`font = 3`),
so the favours labels are regular there, and it ignores the bold setting for the column headings (set by hand in the snippet). Subtotals by group and the RevMan risk-of-bias columns are not reproduced.
Options of `forest` that are not yet complete in the Python package (for example `preddist` and `predlim` for a drawn prediction distribution) are not used here.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```