# Forest plot in the style of a journal figure

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot in the style of a journal figure</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_bmj).

Checked against R <code>metafor</code> 5.3-4: 29 values, largest difference 4.6e-14. [Details](../r-check/plots/forest-plot-bmj.md)

## Description

Journals ask for different things in a forest plot: counts of events for each arm, the effect size with its confidence interval, the weight of each trial, a label for each side
of the no-effect line, and a line with heterogeneity statistics under the pooled estimate. `forest()` draws the basic layout, and the rest can be added with `text()`
and the other low-level drawing calls. This page builds such a figure step by step on a small set of invented data, so that the layout can be reused for real data.

The invented data are eight small two-arm trials of a made-up treatment, with the number of events and the group size in each arm. The effect size is the risk difference (events per person in the treatment arm minus events per person in the control arm), pooled with a DerSimonian-Laird random-effects model. A negative risk difference means fewer events with treatment. The data are typed into each script, so nothing needs to be downloaded.

## Code

1. Type in the counts and compute the risk difference and its sampling variance for each trial with `escalc`.
2. Fit the DerSimonian-Laird random-effects model with `rma`.
3. Draw the forest plot with `forest`: study labels, two count columns (`ilab`), the risk difference with its interval, and the weights (`showweights`). Set the axis range (`alim`) wide enough that no interval ends in an arrow.
4. Add the text that `forest` does not draw: direction hints under the axis and two lines of statistics (between-trial variation, pooled effect), with p values formatted by `fmtp`.
5. Draw a second figure in which the prediction interval is shown as a distribution, using a predictive distribution that we supply (`preddist`) and a drawing range (`predlim`), and check whether the `fonts` argument is accepted.

```python
# Forest plot laid out like a journal figure: count columns, risk difference with 95% CI, weights, direction hints, statistics lines
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render
from textstyle import restyle   # small helper: bold headers and tick-label size, which the renderer leaves out

# Invented data: eight small trials of a made-up treatment (events and group sizes in each arm)
dat = pd.DataFrame({
    "trial": ["Trial " + c for c in "ABCDEFGH"],
    "year": [2011, 2013, 2014, 2015, 2016, 2018, 2019, 2020],
    "ai":  [12, 8, 30, 9, 18, 22, 6, 14], "n1i": [120, 60, 310, 45, 150, 260, 80, 200],
    "ci":  [21, 11, 41, 4, 29, 24, 21, 15], "n2i": [118, 62, 305, 44, 152, 255, 79, 198]})
slab = [f"{t}, {y}" for t, y in zip(dat["trial"], dat["year"])]

# Risk difference (treatment minus control) and its sampling variance, one per trial
dat = mf.escalc(measure="RD", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)

# DerSimonian-Laird random-effects model
res = mf.rma(dat["yi"], dat["vi"], method="DL", slab=slab)

k = len(dat)
r = mf.forest(res, xlim=(-1.4, 1.0), alim=(-0.4, 0.3), at=[-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], ylim=(-4.5, k + 3),
              ilab=np.column_stack([[f"{a}/{n}" for a, n in zip(dat["ai"], dat["n1i"])],
                                    [f"{c}/{n}" for c, n in zip(dat["ci"], dat["n2i"])]]),
              ilab_xpos=[-1.02, -0.77], ilab_lab=["Treated", "Control"], header=["Trial", "Risk difference [95% CI]"],
              showweights=True, mlab="Pooled (DL)", xlab="", cex=0.85, pch=15, refline=0, digits=(2, 1), draw=False)
tr = r["trace"]
# Direction hints under the axis: negative values mean fewer events with treatment
tr.text([-0.05, 0.05], [-3.4, -3.4], ["fewer events with treatment", "fewer events with control"], pos=[2, 4], cex=0.8)
# Two short lines of statistics, written in one call; p values go through fmtp()
stat_lines = [
    f"Between-trial variation: Q({res.k - 1}) = {res.QE:.2f}, p = {mf.fmtp(res.QEp, digits=3)[0]}, I2 = {res.I2:.0f}%, tau2 = {res.tau2:.4f}",
    f"Pooled effect: z = {float(res.zval[0]):.2f}, p = {mf.fmtp(float(res.pval[0]), digits=3)[0]}"]
tr.text([-1.4, -1.4], [-1.9, -2.5], stat_lines, pos=4, cex=0.8)
fig, ax = render(tr, figsize=(9, 5.5))
fig.set_size_inches(9, 5.5)
restyle(ax, tr, cex=0.85)
fig.savefig("forest_bmj_Python.png", dpi=150)
plt.close(fig)
```

**Second figure**

```python
# Second figure: the prediction interval drawn as a distribution, from a custom predictive distribution; uses dat and res from above
# Custom predictive distribution: evenly spaced quantiles of a logistic distribution whose
# mean and standard deviation match the model's prediction distribution (tau2 + se^2)
p = (np.arange(1, 2001) - 0.5) / 2000   # same as R's ppoints(2000)
draws = float(res.beta[0]) + np.sqrt(3) / np.pi * np.sqrt(res.tau2 + res.se[0] ** 2) * np.log(p / (1 - p))
r2 = mf.forest(res, addpred=True, predstyle="dist", preddist=draws, predlim=(-0.3, 0.2),
               xlim=(-0.7, 0.5), alim=(-0.4, 0.3), at=[-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], header=True, mlab="Pooled (DL)",
               xlab="Risk difference", cex=0.85, digits=2, draw=False)
fig, ax = render(r2["trace"], figsize=(9, 5.5))
fig.set_size_inches(9, 5.5)
restyle(ax, r2["trace"], cex=0.85)
fig.savefig("forest_bmj_dist_Python.png", dpi=150)
plt.close(fig)
pr = mf.predict(res)
# Does forest() take the fonts argument? Compare the drawing instructions with and without it.
try:
    same = mf.forest(res, fonts="serif", draw=False)["trace"].to_json() == mf.forest(res, draw=False)["trace"].to_json()
    fonts_status = "accepted, drawing unchanged" if same else "accepted, drawing changed"
except Exception as e:
    fonts_status = "error: " + str(e)
print("fonts:", fonts_status)
```

The first three snippets run on their own from a clone of the repository (see Getting started); the second-figure snippets continue from them. In Python, `textstyle.py` (in this folder) is a small helper that makes the headers bold and sets the size of the tick labels; the renderer does not do that by itself.

## Results

### The figures

![Forest plot in journal style, drawn in Python](forest-plot-bmj_files/forest_bmj_Python.png)

The second figure, with the prediction interval drawn as a distribution (from `preddist`, limited to -0.3 to 0.2 by `predlim`):

![Prediction interval as a distribution, drawn in Python](forest-plot-bmj_files/forest_bmj_dist_Python.png)

### Numbers behind the figure

| Effect sizes (risk difference) | Python |
|---|---|
| Number of trials | 8 |
| Sum of the risk differences | -0.327485 |
| Sum of the sampling variances | 0.0187356 |
| Trial A: risk difference | -0.0779661 |
| Trial A: sampling variance | 0.00198978 |
| Trial H: risk difference | -0.00575758 |
| Trial H: sampling variance | 0.000679128 |

| Random-effects model (DerSimonian-Laird) | Python |
|---|---|
| Pooled risk difference | -0.0400059 |
| Standard error | 0.0201836 |
| z value | -1.9821 |
| p value | 0.0474676 |
| CI lower | -0.079565 |
| CI upper | -0.000446861 |
| tau^2 | 0.00156319 |
| I^2 (percent) | 53.4941 |
| H^2 | 2.15026 |
| Q statistic (7 df) | 15.0518 |
| p value of the Q test | 0.0353405 |
| Weight of Trial A (percent) | 11.4658 |
| Weight of Trial B (percent) | 6.97202 |
| Weight of Trial C (percent) | 18.2955 |
| Weight of Trial D (percent) | 5.82213 |
| Weight of Trial E (percent) | 12.409 |
| Weight of Trial F (percent) | 18.5555 |
| Weight of Trial G (percent) | 8.31249 |
| Weight of Trial H (percent) | 18.1676 |
| Sum of the weights | 100 |
| Prediction interval lower limit | -0.127011 |
| Prediction interval upper limit | 0.046999 |

## How to read this

The pooled risk difference is -0.040 (95% interval -0.080 to -0.000), about 4 fewer events per 100 people with treatment; the interval only just excludes zero (p = 0.047), so this is a weak result. Q = 15.05 on 7 degrees of freedom (p = 0.035) and I^2 = 53 percent. Trial D leans the other way and Trial G is far to the left, which is why the random-effects interval is wider than a fixed-effect one would be. With only eight small trials, the estimate of tau^2 (0.0016) is itself uncertain. With random effects the weights are closer to equal than the sample sizes are. The three heaviest trials are Trial C (18.3 percent), Trial F (18.6 percent), Trial H (18.2 percent), each with a bit under a fifth of the total; the lightest, Trial D, has 5.8 percent.

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_bmj).

## Not yet available

- **Fonts.** What we measured: in R, `forest(res, fonts = c("serif", "sans"))` is accepted. In Python, `forest(..., fonts="serif")` is accepted, drawing unchanged (no error, but the argument has no effect). So only R can set fonts for parts of the plot. The Python figure above uses a small helper for bold headers.

## Credit

Inspired by the "Forest Plot in BMJ Style" page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/plots:forest_plot_bmj); see the original for the R version.
That page recreates a forest plot from a journal article using real published data; this page uses invented data of our own and our own layout.
The code, text, data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```