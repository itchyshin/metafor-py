# Figures checked against R: Forest plot in a RevMan-like layout

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot in a RevMan-like layout</p>
```

[Back to the lesson: Forest plot in a RevMan-like layout](../../plots/forest-plot-revman.md)

```{raw} html
<p class="count-line" data-n="35" data-big="4.3e-14" data-bad="0"><strong>Values listed on this page: 35</strong> (Python beside R, in the tables below). Largest difference 4.3e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_revman).

## Description

Systematic reviews written with the Cochrane software RevMan usually show each trial on one row: the number of events and
participants in each arm, a square sized by the trial's weight, the odds ratio with its confidence interval, and a diamond for the
pooled result. This page builds that kind of figure with `forest` in R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python, from one small
made-up data set: eight trials of a binary outcome (events out of group size, treatment and control arm). The data are invented for this page, describe no
real trial, and are stored in `trials.csv` (written by `make_data.R`). Trial E has no events in either arm; such a trial carries no information about an
odds ratio, so `escalc(..., drop00 = TRUE)` sets its effect size to missing and the model is fitted to the other seven.

The pooled result is a random-effects model with the DerSimonian-Laird estimator of the between-trial variance, as in many RevMan reviews.
The layout uses only options of `forest`: count columns through `ilab`, weights through `showweights`, a log-scaled axis labelled in odds ratios through `atransf` and `at`,
and column headings through `header`.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Steps

1. Read the eight trials (columns `trial`, `ai`, `n1i`, `ci`, `n2i`).
2. Compute log odds ratios and their sampling variances with `escalc`, dropping the double-zero trial (`drop00`).
3. Fit the random-effects model with the DerSimonian-Laird estimator.
4. Draw the forest plot with count columns (`ilab`), weights, odds-ratio axis labels and a summary diamond.
5. Compare the numbers behind the plot with R.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-forest-plot-revman-1" id="tabs-plots-forest-plot-revman-1-py" checked><label for="tabs-plots-forest-plot-revman-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-forest-plot-revman-1" id="tabs-plots-forest-plot-revman-1-r"><label for="tabs-plots-forest-plot-revman-1-r">R</label><div class="tabpanel p-py"><pre><code># Forest plot in a RevMan-like layout: counts, weights and odds ratios beside the squares
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.read_csv(&quot;trials.csv&quot;)   # columns: trial, ai, n1i, ci, n2i (invented data)

# Log odds ratios; a trial with no events in both arms carries no information and is dropped
dat = mf.escalc(measure=&quot;OR&quot;, ai=dat[&quot;ai&quot;], n1i=dat[&quot;n1i&quot;], ci=dat[&quot;ci&quot;], n2i=dat[&quot;n2i&quot;], data=dat, drop00=True)
slab = list(dat[&quot;trial&quot;])

# Random-effects model, DerSimonian-Laird estimator
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;DL&quot;, slab=slab)
print(res)

# Weights in percent (trial E, dropped, has none)
wt = mf.weights(res)

cnt = lambda e, n: [f&quot;{int(a)}/{int(b)}&quot; for a, b in zip(e, n)]
ilab = np.column_stack([cnt(dat[&quot;ai&quot;], dat[&quot;n1i&quot;]), cnt(dat[&quot;ci&quot;], dat[&quot;n2i&quot;])])   # one row per trial, trial E included
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-9, 6), ylim=(-4.5, 10), alim=np.log([0.03, 6]),
              ilab=ilab, ilab_xpos=[-6.2, -4.4], ilab_lab=[&quot;Treatment&quot;, &quot;Control&quot;],
              header=[&quot;Trial&quot;, &quot;Odds ratio [95% CI]&quot;], mlab=&quot;Total (random effects)&quot;,
              xlab=&quot;Odds ratio (log scale)&quot;, showweights=True, cex=0.85, draw=False)

# Heterogeneity line for the foot of the figure, built from the fitted model, plus direction labels beside the null value
het = f&quot;Heterogeneity: Q = {res.QE:.2f}, df = {int(res.k) - 1}, p = {res.QEp:.3f}; I2 = {res.I2:.0f}%; tau2 = {res.tau2:.2f}&quot;
tr = r[&quot;trace&quot;]
tr.text([-0.2, 0.2], -3.7, [&quot;Favours treatment&quot;, &quot;Favours control&quot;], pos=[2, 4], cex=0.85, font=3)
tr.text(-9, -2, het, pos=4, cex=0.8)
fig, ax = render(tr, figsize=(9, 5)); fig.set_size_inches(9, 5)
# The renderer draws every label in regular weight and small tick labels; set the headings bold and the ticks to the size used by R
for t in ax.texts:
    if t.get_text() in (&quot;Trial&quot;, &quot;Treatment&quot;, &quot;Control&quot;, &quot;Odds ratio [95% CI]&quot;):
        t.set_fontweight(&quot;bold&quot;)
ax.tick_params(axis=&quot;x&quot;, labelsize=8.5)
fig.savefig(&quot;forest_Python.png&quot;, dpi=200); plt.close(fig)</code></pre></div><div class="tabpanel p-r"><pre><code># Forest plot in a RevMan-like layout: counts, weights and odds ratios beside the squares
library(metafor)

dat &lt;- read.csv(&quot;trials.csv&quot;)   # columns: trial, ai, n1i, ci, n2i (invented data)

# Log odds ratios; a trial with no events in both arms carries no information and is dropped
dat &lt;- escalc(measure = &quot;OR&quot;, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat,
              drop00 = TRUE, slab = trial)

# Random-effects model, DerSimonian-Laird estimator
res &lt;- rma(yi, vi, data = dat, method = &quot;DL&quot;)
res

# Weights in percent (trial E, dropped, has none)
wt &lt;- weights(res)

# Heterogeneity line for the foot of the figure, built from the fitted model
het &lt;- sprintf(&quot;Heterogeneity: Q = %.2f, df = %d, p = %.3f; I2 = %.0f%%; tau2 = %.2f&quot;,
               res$QE, res$k - 1, res$QEp, res$I2, res$tau2)

png(&quot;forest_R.png&quot;, width = 9, height = 5, units = &quot;in&quot;, res = 200)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 4)), xlim = c(-9, 6), ylim = c(-4.5, 10), alim = log(c(0.03, 6)),
       ilab = cbind(paste0(dat$ai, &quot;/&quot;, dat$n1i), paste0(dat$ci, &quot;/&quot;, dat$n2i)),
       ilab.xpos = c(-6.2, -4.4), ilab.lab = c(&quot;Treatment&quot;, &quot;Control&quot;),
       header = c(&quot;Trial&quot;, &quot;Odds ratio [95% CI]&quot;), mlab = &quot;Total (random effects)&quot;,
       xlab = &quot;Odds ratio (log scale)&quot;, showweights = TRUE, cex = 0.85)
# Extra text below the axis: direction labels on either side of the null value and the heterogeneity line
text(c(-0.2, 0.2), -3.7, c(&quot;Favours treatment&quot;, &quot;Favours control&quot;), pos = c(2, 4), cex = 0.85, font = 3)
text(-9, -2, het, pos = 4, cex = 0.8)
dev.off()</code></pre></div></div>
```

These snippets run on their own from a clone of the repository (see Getting started) and `trials.csv` is in the working directory. The scripts that produced the saved results
(`plots-forest-plot-revman.R`, `plots-forest-plot-revman.py`) run these snippets and additionally write the numbers to a results file.

## Figures

<code>metafor</code> for Python:

![Forest plot of seven trials drawn in Python](../../plots/forest-plot-revman_files/forest_Python.png)

R <code>metafor</code> 5.3-4:

![Forest plot of seven trials drawn in R](../../plots/forest-plot-revman_files/forest_R.png)

The two figures show the same seven trials, the same count columns, the same weights, the same diamond, and the same two added items: the "Favours treatment" and "Favours control" labels
below the axis and a line of heterogeneity statistics under the diamond. The differences are in styling only, and they come from each language's drawing code: R uses bold column headings,
while the Python figure needed a small fix to make them bold (the renderer draws every label in regular weight); the favours labels are italic in R but regular in Python, whose renderer
does not apply the italic setting; and the axis labels are in different sizes (the Python tick labels are set by hand to the R size).
The x range is wider than the confidence limits need (`xlim` up to 6 on the log scale) so that the weight column does not touch the long interval of Trial D and Trial F.

## Results

The summary shows the R 5.3-4 values. The tables after it set R and Python side by side.

| Quantity | R <code>metafor</code> 5.3-4 |
|---|---|
| Trials analysed | 7 of 8 (one trial has no events in either arm) |
| Pooled odds ratio [95% CI] | 0.64 [0.38, 1.10] |
| z value, p value | -1.615, 0.1062 |
| tau^2, I^2 | 0.297, 62.7% |
| Q test | Q(6) = 16.08, p = 0.0133 |

### Random-effects model (DL)

| Random-effects model (DL) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.440689 | -0.440689 | 1.1e-16 | ok |
| Standard error | 0.272816 | 0.272816 | 2.2e-16 | ok |
| z value | -1.61533 | -1.61533 | 4.2e-15 | ok |
| p value | 0.106238 | 0.106238 | 3.3e-16 | ok |
| CI lower (log scale) | -0.975399 | -0.975399 | 7.8e-16 | ok |
| CI upper (log scale) | 0.0940204 | 0.0940204 | 1.4e-16 | ok |
| Pooled odds ratio | 0.643593 | 0.643593 | 0 | ok |
| Odds ratio, CI lower | 0.377042 | 0.377042 | 5.6e-16 | ok |
| Odds ratio, CI upper | 1.09858 | 1.09858 | 1.3e-15 | ok |
| tau^2 | 0.296872 | 0.296872 | 4.4e-16 | ok |
| I^2 (percent) | 62.6946 | 62.6946 | 2.1e-14 | ok |
| H^2 | 2.68058 | 2.68058 | 4.4e-16 | ok |
| Q statistic (6 df) | 16.0835 | 16.0835 | 3.9e-14 | ok |
| p value of the Q test | 0.0133128 | 0.0133128 | 1.9e-17 | ok |

### Trial-level quantities (seven trials)

| Trial-level quantities (seven trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trial A: log odds ratio | -0.74444 | -0.74444 | 0 | ok |
| Trial A: sampling variance | 0.180482 | 0.180482 | 1.1e-16 | ok |
| Trial A: weight (percent) | 15.5919 | 15.5919 | 3.0e-14 | ok |
| Trial B: log odds ratio | -2.02815 | -2.02815 | 4.9e-15 | ok |
| Trial B: sampling variance | 0.642982 | 0.642982 | 1.1e-16 | ok |
| Trial B: weight (percent) | 7.91916 | 7.91916 | 4.4e-15 | ok |
| Trial C: log odds ratio | -0.427038 | -0.427038 | 1.7e-16 | ok |
| Trial C: sampling variance | 0.0754027 | 0.0754027 | 4.2e-17 | ok |
| Trial C: weight (percent) | 19.9929 | 19.9929 | 4.3e-14 | ok |
| Trial D: log odds ratio | 0.0870114 | 0.0870114 | 4.2e-17 | ok |
| Trial D: sampling variance | 0.753788 | 0.753788 | 2.2e-16 | ok |
| Trial D: weight (percent) | 7.08399 | 7.08399 | 0 | ok |
| Trial F: log odds ratio | 0.834226 | 0.834226 | 2.2e-16 | ok |
| Trial F: sampling variance | 0.153309 | 0.153309 | 2.2e-16 | ok |
| Trial F: weight (percent) | 16.533 | 16.533 | 3.2e-14 | ok |
| Trial G: log odds ratio | -0.741087 | -0.741087 | 3.3e-16 | ok |
| Trial G: sampling variance | 0.236753 | 0.236753 | 3.3e-16 | ok |
| Trial G: weight (percent) | 13.9477 | 13.9477 | 4.3e-14 | ok |
| Trial H: log odds ratio | -0.630432 | -0.630432 | 3.3e-16 | ok |
| Trial H: sampling variance | 0.0962782 | 0.0962782 | 1.4e-17 | ok |
| Trial H: weight (percent) | 18.9313 | 18.9313 | 2.5e-14 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python value for 35 quantities. The largest absolute difference from R in any of them is 4.3e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The DerSimonian-Laird estimate of tau^2 is a closed-form calculation, so all quantities agree to rounding error
(the weights, in percent, to within 4.3e-14). Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Not yet available

The extra items on this page (direction labels, a heterogeneity line) are drawn in both languages. In R they are `text` calls after `forest`; in Python they are calls of the `text` method of the trace that `forest(..., draw=False)` returns,
before it is rendered. What the two do not share is the full set of R's graphics options: the Python renderer ignores the italic font setting (`font = 3`),
so the favours labels are regular there, and it ignores the bold setting for the column headings (set by hand in the snippet). Subtotals by group and the RevMan risk-of-bias columns are not reproduced.
Options of `forest` that are not yet complete in the Python package (for example `preddist` and `predlim` for a drawn prediction distribution) are not used here.

## How to read it

- **Rows.** Each square marks a trial's odds ratio; its size grows with the weight, and the line is the 95% confidence interval. An arrowhead means the interval runs beyond the axis range
  (here Trial B, whose lower confidence limit lies just below the left end of the axis at 0.03). Trial E is absent because it was dropped.
- **Diamond.** The centre is the pooled odds ratio, 0.64, and the tips are the 95% confidence limits, 0.38 and 1.10. The interval includes 1, so the pooled effect is not
  distinguishable from no effect at the 5% level (p = 0.106).
- **Heterogeneity.** The trials disagree more than chance explains (Q(6) = 16.08, p = 0.013, I^2 = 63%). Trial F points the other way from the rest, and trial B is much lower; this is why the
  random-effects weights are flatter than inverse-variance weights from a fixed-effect model.
- **Weights.** In a random-effects model the weight of trial i is proportional to 1 / (v_i + tau^2), so the large trials lose some of their dominance. The percentages next to the intervals sum to 100.
- **Scale.** The axis is drawn on the log scale and labelled in odds ratios (`atransf = exp`), so that equal ratios (0.5 and 2) lie at equal distances from 1.
- **Data.** Because the data are invented, the pooled result has no scientific meaning; only the layout and the numerical agreement are the point.

Inspired by the page "Forest Plot in RevMan Style" on the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/plots:forest_plot_revman); see the original for the R version. The code, data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

