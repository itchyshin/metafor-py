# GOSH plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / GOSH plot</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:gosh_plot).

Checked against R <code>metafor</code> 5.3-4: 50 values, largest difference 1.4e-12. [Details](../r-check/plots/gosh-plot.md)

*Related page on the same subject:* [gosh](gosh.md), the short page with the Python and R figures side by side.


## Description

A single pooled estimate can hide how much it depends on which studies are included. The GOSH plot (graphical display of study heterogeneity) shows this directly: it fits the
same model to every possible subset of the studies and plots each subset's heterogeneity statistic against its pooled estimate. If the studies are homogeneous the points form
one compact cloud. If a few influential or outlying studies drive the result, the cloud splits into clusters, one for each combination of those studies being in or out.

This page uses the 16 trials of the `dat.egger2001` data set of the metadat package (events and group sizes in a treatment and a control arm), computes log odds ratios, fits an equal-effects model, and runs `gosh` on all 2^16 - 1 = 65535 non-empty subsets. The plot shows I^2 against the pooled log odds ratio, with a histogram and a density curve on each margin. The data are read with `load_dataset`, which reads the copy of the data set that ships with <code>metafor</code> for Python; no rows are printed here.

## Code

1. Load `dat.egger2001` (16 trials).
2. Compute log odds ratios and sampling variances with `escalc`.
3. Fit an equal-effects model (method `EE`) to all trials.
4. Run `gosh` to fit the model to all 65535 subsets.
5. Draw the GOSH plot of I^2 against the pooled estimate.
7. Fit a meta-regression on latitude to the BCG trials and run `gosh` on all its subsets.

```python
# GOSH plot: the model fitted to every possible subset of the studies
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(mf.load_dataset("dat.egger2001"))   # 16 trials, events and group sizes in a treatment and a control arm

# Log odds ratios and an equal-effects model for all trials
dat = mf.escalc(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
res = mf.rma(dat["yi"], dat["vi"], method="EE")
print(res)

# Fit the model to all 2^16 - 1 = 65535 subsets of the trials (every subset is used, so no random numbers are involved)
sav = mf.gosh(res, progbar=False)

# Scatter plot of I^2 against the pooled estimate, with marginal histograms and density curves
r = mf.plot_gosh(sav, breaks=40, draw=False)
fig, ax = render(r["trace"], figsize=(8, 8)); fig.set_size_inches(8, 8)
fig.savefig("gosh_Python.png", dpi=200); plt.close(fig)


# Part 2: a model with a moderator (BCG vaccine trials, absolute latitude), where gosh results have several columns
dat2 = pd.DataFrame(mf.load_dataset("dat.bcg"))
dat2 = mf.escalc(measure="RR", ai=dat2["tpos"], bi=dat2["tneg"], ci=dat2["cpos"], di=dat2["cneg"], data=dat2)
res2 = mf.rma("yi", "vi", mods="~ablat", data=dat2, method="EE")

# Subsets too small to estimate the intercept and slope cannot be fitted; gosh counts them
sav2 = mf.gosh(res2, progbar=False)
print(sav2)

# With a moderator the plot is a scatter-plot matrix of I^2 and the coefficients
r2 = mf.plot_gosh(sav2, breaks=30, draw=True)
r2["fig"].set_size_inches(7, 7); r2["fig"].savefig("gosh_mods_Python.png", dpi=150); plt.close(r2["fig"])

# trim = 0.01 leaves out the subsets in the outer 1% tails of I^2 or of any coefficient
r3 = mf.plot_gosh(sav2, breaks=30, trim=0.01, draw=True)
r3["fig"].set_size_inches(7, 7); r3["fig"].savefig("gosh_mods_trim_Python.png", dpi=150); plt.close(r3["fig"])
```

These snippets run on their own from a clone of the repository (see Getting started).

## Figures

![GOSH plot of the 16 trials, drawn in Python](gosh-plot_files/gosh_Python.png)

Both come from each package's `plot` method for `gosh` results. With 65535 overlapping points, the density of the cloud is what to read, not single points.

![Scatter-plot matrix of I^2, intercept and slope, Python](gosh-plot_files/gosh_mods_Python.png)

![Trimmed scatter-plot matrix, Python](gosh-plot_files/gosh_mods_trim_Python.png)

Both matrices come from each package's `plot` method. Without trimming, a few subsets of two trials give intercepts
and slopes so extreme that the axes stretch to fit them and the bulk of the points is squeezed into a narrow band; trimming removes that.

## Results

### Equal-effects model for all 16 trials

| Equal-effects model for all 16 trials | Python |
|---|---|
| Pooled log odds ratio | 0.0147545 |
| Standard error | 0.0305129 |
| I^2 (percent) | 68.1254 |
| Q statistic (15 df) | 47.0593 |

### All 65535 subsets: distribution of the pooled estimate

| All 65535 subsets: distribution of the pooled estimate | Python |
|---|---|
| Number of subsets fitted | 65535 |
| Mean | -0.342439 |
| Minimum | -2.40752 |
| First quartile | -0.553456 |
| Median | 0.0147545 |
| Third quartile | 0.0353985 |
| Maximum | 0.223144 |

### All 65535 subsets: distribution of I^2 (percent)

| All 65535 subsets: distribution of I^2 (percent) | Python |
|---|---|
| Mean | 45.1552 |
| Minimum | 0 |
| First quartile | 24.8066 |
| Median | 52.5244 |
| Third quartile | 68.6902 |
| Maximum | 87.535 |

### Subsets with and without the most precise trial

| Subsets with and without the most precise trial | Python |
|---|---|
| Position of the most precise trial in the data | 16 |
| Subsets that contain it | 32768 |
| Subsets that do not contain it | 32767 |
| Median estimate, with it | 0.0353929 |
| Median estimate, without it | -0.55346 |
| Mean estimate, with it | 0.035581 |
| Mean estimate, without it | -0.72047 |
| Smallest estimate, with it | 0.0139405 |
| Largest estimate, with it | 0.0582771 |
| Smallest estimate, without it | -2.40752 |
| Largest estimate, without it | 0.223144 |
| Median I^2, with it | 68.6623 |
| Median I^2, without it | 25.5779 |

### Meta-regression on latitude (BCG trials)

Across the fitted subsets the median slope is -0.0294 log risk ratio per degree of latitude (quartiles -0.0349 and -0.0247), and the median I^2 is 62.2%. The extreme intercepts (-13.66 and 22.73) come from subsets of two trials, where the slope is hardly identified. With `trim = 0.01` the matrix holds 7902 of the 8178 subsets: 276 are left out because one of the three plotted variables lies in its outer 1% on either side.

| Meta-regression on latitude: subsets, and I^2 over the fitted subsets | Python |
|---|---|
| Subsets attempted | 8178 |
| Subsets fitted successfully | 8174 |
| Subsets in the scatter-plot matrix | 8178 |
| Subsets in the matrix with trim = 0.01 | 7902 |
| I^2 mean | 53.8294 |
| I^2 first quartile | 46.2798 |
| I^2 median | 62.2399 |
| I^2 third quartile | 70.8521 |
| I^2 maximum | 93.7074 |

| Meta-regression on latitude: intercept and slope over the fitted subsets | Python |
|---|---|
| Intercept, mean | 0.305943 |
| Intercept, minimum | -13.6612 |
| Intercept, first quartile | 0.166502 |
| Intercept, median | 0.326251 |
| Intercept, third quartile | 0.437381 |
| Intercept, maximum | 22.7284 |
| Slope, mean | -0.0292701 |
| Slope, minimum | -1.28154 |
| Slope, first quartile | -0.0348736 |
| Slope, median | -0.0294149 |
| Slope, third quartile | -0.0246842 |
| Slope, maximum | 0.292615 |

## How to read this

With all 16 trials the equal-effects estimate is 0.015 (SE 0.031) with I^2 = 68%: close to no effect, but with strong heterogeneity. The cloud is not one blob. Most of the points sit on a narrow vertical band at an estimate near 0.04; other clusters lie around -0.5 and between -1.5 and -0.7. The narrow band consists of the subsets that contain the most precise trial (trial 16 in the data). Its weight under an equal-effects model is so large that it pins the estimate near 0.035 whatever else is in the subset (the 32768 subsets that contain it have estimates between 0.01 and 0.06). Without it (32767 subsets) the median estimate is -0.553, and the estimates spread from -2.41 to 0.22 depending on which of the smaller trials are included.

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:gosh_plot).

## What each language provides

Both options of R's `plot` method for `gosh` objects that go beyond the basic plot were run in both languages on this page, and work: `trim` (leaves out the extreme subsets before drawing) and the scatter-plot matrix drawn when the model has moderators. In Python, `plot_gosh(..., trim=...)` and the matrix are drawn by the package.

Here 65535 and 8191 are below that limit.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```