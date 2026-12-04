# Forest plot in orchard style

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot in orchard style</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style).

Checked against R <code>metafor</code> 5.3-4: 52 values, largest difference 4.2e-10. [Details](../r-check/plots/forest-plot-orchard-style.md)

*Related page on the same subject:* [orchard](orchard.md), the short page with the Python and R figures side by side.


## Description

A forest plot with one row per effect size becomes unreadable when a meta-analysis has hundreds or thousands of them. A common alternative shows only the pooled estimate for each level of a
categorical moderator. The orchard plot (Nakagawa et al., 2021) keeps the individual effect sizes visible as well: they are drawn as scattered points, without their own intervals, and the pooled estimate with its
confidence interval and prediction interval is laid on top of them. The picture then shows, for each group, both the typical effect and how widely the individual results scatter around it.

This page builds such a plot from `forest()` and a few low-level drawing calls. The full table has 1828 correlations from 457 studies. To keep the example quick we use five subphyla, each limited to its first 100 correlations (Teleostei has only 69), which gives 469 correlations from 115 studies. The correlations are transformed with Fisher's z, and a multilevel model with a separate variance for every subphylum, both between studies and within studies, is fitted with `rma.mv` using `struct = "DIAG"`. The pooled estimate, confidence interval and prediction interval of each subphylum then come from `predict()` with the matching variance levels (`tau2.levels` and `gamma2.levels`) and are converted back to correlations.

## Code

1. Load the table of correlations and compute Fisher's z and its sampling variance with `escalc(measure = "ZCOR")`.
2. Keep five subphyla and the first 100 correlations of each.
3. Fit the multilevel model with no intercept and subphylum as the moderator, so each coefficient is a group mean, and with `~ subphylum | study` and `~ subphylum | esid` as random terms, each with a diagonal structure (one variance per group).
4. Predict the group means with their own variance levels, back-transformed with `tanh` (R: `transf.ztor`).
5. Draw the points with `forest()`: one vertical position per point (its group row plus a fixed offset), no labels, and intervals made invisible by giving `colci` a fully transparent colour (an 8-digit hex colour whose last two digits are `00`); the points themselves get a semi-transparent colour in the same way (`8C`, about 55% opaque). Then add the group labels, the separating lines, the prediction interval (thin), the confidence interval (thick) and the pooled estimate (circle) with `text`, `abline`, `segments` and `points`.

```python
# Orchard-style forest plot: every correlation as a point, pooled estimate with CI and prediction interval for each group
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render
from textstyle import restyle   # small helper: bold headers and tick-label size, which the renderer leaves out

# Correlations between body size of mating partners, many per study (list data set: the table is the element "dat")
dat = mf.load_dataset("dat.moura2021")["dat"]
dat = dat.rename(columns={"study.id": "study", "effect.size.id": "esid"})
dat = pd.DataFrame(mf.escalc(measure="ZCOR", ri=dat["ri"], ni=dat["ni"], data=dat).to_dict())   # Fisher z transformation and sampling variance

# To keep the example quick, use five subphyla and the first 100 correlations of each (ordered by effect size id; a smaller group keeps all it has)
lv = ["Amphibia", "Aves", "Insecta", "Mammalia", "Teleostei"]
dat = dat[dat["subphylum"].isin(lv)].sort_values(["subphylum", "esid"])
dat = pd.concat([dat[dat["subphylum"] == l].head(100) for l in lv]).reset_index(drop=True)
dat["subphylum"] = pd.Categorical(dat["subphylum"], categories=lv)
p = len(lv)

# Multilevel model with a separate variance for each subphylum at both levels (between and within studies)
fit = mf.rma_mv(dat["yi"], dat["vi"], mods="~ 0 + subphylum", random=["~ subphylum | study", "~ subphylum | esid"],
                struct="DIAG", data=dat)

# One pooled estimate per subphylum, with its own variances, back-transformed to correlations
pred = mf.predict(fit, newmods=np.eye(p), tau2_levels=lv, gamma2_levels=lv, transf=np.tanh)

# Vertical position of each point: its group row (the first subphylum at the top) plus a fixed offset (no random numbers, so all languages agree)
row0 = p - dat["subphylum"].cat.codes.to_numpy()
jit = (((np.arange(len(dat)) + 1) * 0.7548777) % 1 - 0.5) * 0.7
dat["rowj"] = row0 + jit
cols = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]
rws = np.arange(p, 0, -1)                    # row of each group, in the order of lv

# Points are drawn with forest() but their intervals are made fully transparent (8-digit hex colours: red, green, blue, alpha)
r = mf.forest(np.asarray(dat["yi"]), np.asarray(dat["vi"]), rows=np.asarray(dat["rowj"]), slab=np.nan, annotate=False, header="Subphylum",
              xlim=(-1.5, 1.2), ylim=(0.4, p + 2.5), cex=1, pch=19,
              col=[cols[p - i] + "8C" for i in row0], colci="#FFFFFF00",
              transf=np.tanh, digits=1, xlab="Correlation", draw=False)
tr = r["trace"]
x0, x1 = -1.5, 1.2
tr.text(x0, list(rws), lv, pos=4)
tr.abline(h=np.arange(0, p + 1) + 0.5, col="gray70", lwd=0.5)
tr.segments(pred["pi_lb"], rws, pred["pi_ub"], rws, lwd=1)
tr.segments(pred["ci_lb"], rws, pred["ci_ub"], rws, lwd=3)
tr.points(pred["pred"], rws, pch=21, bg=cols, cex=1.5)
tr.text(x1, p + 1.5, "k", pos=2, font=2)
tr.text(x1, list(rws), [str(int((dat["subphylum"] == l).sum())) for l in lv], pos=2, cex=0.8)
fig, ax = render(tr, figsize=(8, 5.5))
fig.set_size_inches(8, 5.5)
restyle(ax, tr, cex=1)
ax.set_xlabel("Correlation")   # the renderer does not draw the x axis title of forest(), so it is added here
fig.savefig("forest_orchard_Python.png", dpi=150)
plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started). In Python, `textstyle.py` (in this folder) is a small helper that makes the headers bold and sets the size of the tick labels; the renderer does not do that by itself. The Python snippet also sets the x axis title (`Correlation`) with one extra line, because the renderer does not draw it. The first subphylum is drawn at the top.

## Results

### The figures

![Orchard-style forest plot drawn in Python](forest-plot-orchard-style_files/forest_orchard_Python.png)

### Numbers behind the figure

| Data after the Fisher z transformation | Python |
|---|---|
| Number of correlations | 469 |
| Number of model coefficients | 5 |
| Number of studies | 115 |
| Sum of the z values | 119.958 |
| Sum of the sampling variances | 32.1758 |
| Sum of the vertical plot positions | 1468.54 |

| Pooled Fisher z by subphylum | Python |
|---|---|
| Amphibia: estimate | 0.300773 |
| Aves: estimate | 0.136514 |
| Insecta: estimate | 0.233003 |
| Mammalia: estimate | 0.200723 |
| Teleostei: estimate | 0.616803 |
| Amphibia: standard error | 0.0439267 |
| Aves: standard error | 0.031844 |
| Insecta: standard error | 0.0489856 |
| Mammalia: standard error | 0.0187137 |
| Teleostei: standard error | 0.06045 |

| Variance components (Fisher z scale) | Python |
|---|---|
| Amphibia: variance between studies | 0.017918 |
| Aves: variance between studies | 0.00425273 |
| Insecta: variance between studies | 0.0196434 |
| Mammalia: variance between studies | 0.00540453 |
| Teleostei: variance between studies | 0.0610685 |
| Amphibia: variance within studies | 0.00953402 |
| Aves: variance within studies | 0.0126899 |
| Insecta: variance within studies | 0.00382272 |
| Mammalia: variance within studies | 0.00594589 |
| Teleostei: variance within studies | 0.0631523 |
| Restricted log-likelihood | -5.8329 |

| Pooled correlation with intervals (back-transformed) | Python |
|---|---|
| Amphibia: estimate | 0.292019 |
| Amphibia: CI lower | 0.21144 |
| Amphibia: CI upper | 0.368657 |
| Amphibia: PI lower | -0.0351717 |
| Amphibia: PI upper | 0.56267 |
| Aves: estimate | 0.135672 |
| Aves: CI lower | 0.0739657 |
| Aves: CI upper | 0.196344 |
| Aves: PI lower | -0.125461 |
| Aves: PI upper | 0.379225 |
| Insecta: estimate | 0.228876 |
| Insecta: CI lower | 0.136143 |
| Insecta: CI upper | 0.317634 |
| Insecta: PI lower | -0.0820294 |
| Insecta: PI upper | 0.499185 |
| Mammalia: estimate | 0.19807 |
| Mammalia: CI lower | 0.162589 |
| Mammalia: CI upper | 0.23304 |
| Mammalia: PI lower | -0.0112845 |
| Mammalia: PI upper | 0.390789 |
| Teleostei: estimate | 0.548898 |
| Teleostei: CI lower | 0.460798 |
| Teleostei: CI upper | 0.626287 |
| Teleostei: PI lower | -0.0838747 |
| Teleostei: PI upper | 0.866206 |

## How to read this

Each coloured dot is one correlation. The circle is the pooled correlation of the group, the thick line its 95% confidence interval, and the thin line the 95% prediction interval, which also contains the between-study and within-study variance of that group, so it says where a new correlation from that group would be expected to fall. Teleostei has the highest pooled correlation (0.55) and Aves the lowest (0.14). The confidence interval of Aves runs from 0.07 to 0.20. The model lets the variances differ by group. The prediction interval is widest for Teleostei (0.95 wide) and narrowest for Mammalia (0.40).

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style).

## Not yet available

- **Fonts and axis title.** Bold text in Python needs the helper mentioned above, and so does the axis title (a one-line addition).
- **The orchaRd package.** R's `orchaRd` package draws orchard plots directly; there is no counterpart in Python here, so the plot is assembled by hand in both languages.

## Credit

Inspired by the "Forest Plot in Orchard Style" page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style); see the original for the R version.
The orchard plot is from Nakagawa, Lagisz, O'Dea, Rutkowska, Yang, Noble and Senior (2021), Research Synthesis Methods, 12(1), 4-12, doi 10.1002/jrsm.1424. The data are from the meta-analysis of
Rios Moura, Oliveira Gonzaga, Silva Pinto, Vasconcellos-Neto and Requena (2021), Ecology Letters, 24(5), 1089-1102, doi 10.1111/ele.13690. The code, text and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```