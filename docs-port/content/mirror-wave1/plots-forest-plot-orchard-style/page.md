# Forest plot in orchard style

## Description

A forest plot with one row per effect size becomes unreadable when a meta-analysis has hundreds or thousands of them. A common alternative shows only the pooled estimate for each level of a
categorical moderator. The orchard plot (Nakagawa et al., 2021) keeps the individual effect sizes visible as well: they are drawn as scattered points, without their own intervals, and the pooled estimate with its
confidence interval and prediction interval is laid on top of them. The picture then shows, for each group, both the typical effect and how widely the individual results scatter around it.

This page builds such a plot from `forest()` and a few low-level drawing calls. The data are correlations between the body size of mating partners (`dat.moura2021`, a data set that is a list in R; the table of
correlations is the component `dat`). The full table has 1828 correlations from 457 studies. To keep the example quick we use five subphyla, each limited to its first 100 correlations (Teleostei has only 69), which gives
469 correlations from 115 studies. The correlations are transformed with Fisher's z, and a multilevel model with a separate variance for every subphylum, both between studies and within studies, is fitted with `rma.mv` using `struct = "DIAG"`.
The pooled estimate, confidence interval and prediction interval of each subphylum then come from `predict()` with the matching variance levels (`tau2.levels` and `gamma2.levels`) and are converted back to correlations.
The page runs in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor. Data: the metadat package for R, metadat for Python, Metadat.jl for Julia.

## Steps

1. Load the table of correlations and compute Fisher's z and its sampling variance with `escalc(measure = "ZCOR")`.
2. Keep five subphyla and the first 100 correlations of each.
3. Fit the multilevel model with no intercept and subphylum as the moderator, so each coefficient is a group mean, and with `~ subphylum | study` and `~ subphylum | esid` as random terms, each with a diagonal structure (one variance per group).
4. Predict the group means with their own variance levels, back-transformed with `tanh` (R: `transf.ztor`).
5. Draw the points with `forest()`: one vertical position per point (its group row plus a fixed offset), no labels, and intervals made invisible by giving `colci` a fully transparent colour (an 8-digit hex colour whose last two digits are `00`); the points themselves get a semi-transparent colour in the same way (`8C`, about 55% opaque). Then add the group labels, the separating lines, the prediction interval (thin), the confidence interval (thick) and the pooled estimate (circle) with `text`, `abline`, `segments` and `points`.
6. Compare all numbers across the three languages.

### R

```r
# Orchard-style forest plot: every correlation as a point, pooled estimate with CI and prediction interval for each group
library(metafor)

# Correlations between body size of mating partners, many per study (list data set: the table is the component 'dat')
dat <- dat.moura2021$dat
dat <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat)       # Fisher z transformation and sampling variance
names(dat)[names(dat) == "study.id"] <- "study"
names(dat)[names(dat) == "effect.size.id"] <- "esid"

# To keep the example quick, use five subphyla and the first 100 correlations of each (ordered by effect size id; a smaller group keeps all it has)
lv  <- c("Amphibia", "Aves", "Insecta", "Mammalia", "Teleostei")
dat <- dat[order(dat$subphylum, dat$esid), ]
dat <- do.call(rbind, lapply(lv, function(l) head(dat[dat$subphylum == l, ], 100)))
dat$subphylum <- factor(dat$subphylum, levels = lv)
p <- length(lv)

# Multilevel model with a separate variance for each subphylum at both levels (between and within studies)
fit <- rma.mv(yi, vi, mods = ~ 0 + subphylum, random = list(~ subphylum | study, ~ subphylum | esid),
              struct = "DIAG", data = dat)

# One pooled estimate per subphylum, with its own variances, back-transformed to correlations
pred <- predict(fit, newmods = diag(p), tau2.levels = lv, gamma2.levels = lv, transf = transf.ztor)

# Vertical position of each point: its group row (the first subphylum at the top) plus a fixed offset (no random numbers, so all languages agree)
row0 <- p + 1 - as.numeric(dat$subphylum)
jit  <- ((seq_len(nrow(dat)) * 0.7548777) %% 1 - 0.5) * 0.7
dat$rowj <- row0 + jit
cols <- c("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00")
rws  <- p:1                                  # row of each group, in the order of lv

# Points are drawn with forest() but their intervals are made fully transparent (8-digit hex colours: red, green, blue, alpha)
png("forest_orchard_R.png", width = 8, height = 5.5, units = "in", res = 150)
sav <- forest(dat$yi, dat$vi, rows = dat$rowj, slab = NA, annotate = FALSE, header = "Subphylum",
              xlim = c(-1.5, 1.2), ylim = c(0.4, p + 2.5), cex = 1, pch = 19,
              col = paste0(cols, "8C")[p + 1 - row0], colci = "#FFFFFF00",
              transf = transf.ztor, digits = 1, xlab = "Correlation")
text(sav$xlim[1], rws, lv, pos = 4)
abline(h = 0:p + 0.5, col = "gray70", lwd = 0.5)
segments(pred$pi.lb, rws, pred$pi.ub, rws, lwd = 1)
segments(pred$ci.lb, rws, pred$ci.ub, rws, lwd = 3)
points(pred$pred, rws, pch = 21, bg = cols, cex = 1.5)
text(sav$xlim[2], p + 1.5, "k", pos = 2, font = 2)
text(sav$xlim[2], rws, as.integer(table(dat$subphylum)), pos = 2, cex = 0.8)
dev.off()
```

### Python

```python
# Orchard-style forest plot: every correlation as a point, pooled estimate with CI and prediction interval for each group
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render
from textstyle import restyle   # small helper: bold headers and tick-label size, which the renderer leaves out

# Correlations between body size of mating partners, many per study (list data set: the table is the element "dat")
dat = metadat.load("dat.moura2021", "dat", as_frame=True)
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

### Julia

```julia
# Orchard-style forest plot: every correlation as a point, pooled estimate with CI and prediction interval for each group
using Metafor, Metadat
using DataFrames: DataFrame, rename!, sort, first
using LinearAlgebra: I
using Metafor: render_trace, forest_default_trace, text!, segments!, points!, abline!

# Correlations between body size of mating partners, many per study (list data set: the table is the element `dat`)
d = DataFrame(Metadat.dat_moura2021().dat)
rename!(d, "study.id" => :study, "effect.size.id" => :esid)
es = escalc("ZCOR"; ri = d.ri, ni = d.ni, data = d)                  # Fisher z transformation and sampling variance
d.yi = Float64.(es.yi); d.vi = Float64.(es.vi)

# To keep the example quick, use five subphyla and the first 100 correlations of each (ordered by effect size id; a smaller group keeps all it has)
lv  = ["Amphibia", "Aves", "Insecta", "Mammalia", "Teleostei"]
parts = [first(sort(d[d.subphylum .== l, :], :esid), 100) for l in lv]
dat = reduce(vcat, parts)
p = length(lv)

# Multilevel model with a separate variance for each subphylum at both levels (between and within studies)
fit = rma_mv(dat.yi, dat.vi; mods = "~ 0 + subphylum", random = ["~ subphylum | study", "~ subphylum | esid"],
             struct_ = "DIAG", data = dat)   # struct_ because `struct` is a Julia keyword

# One pooled estimate per subphylum, with its own variances, back-transformed to correlations
pred = predict(fit; newmods = Matrix{Float64}(I(p)), tau2_levels = lv, gamma2_levels = lv, transf = tanh)

# Vertical position of each point: its group row (the first subphylum at the top) plus a fixed offset (no random numbers, so all languages agree)
row0 = [p + 1 - findfirst(==(s), lv) for s in dat.subphylum]
jit  = [((i * 0.7548777) % 1 - 0.5) * 0.7 for i in 1:length(dat.yi)]
dat.rowj = row0 .+ jit
cols = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]
rws  = collect(Float64, p:-1:1)              # row of each group, in the order of lv

# Points are drawn with forest() but their intervals are made fully transparent (8-digit hex colours: red, green, blue, alpha)
r = forest_default_trace(dat.yi; vi = dat.vi, rows = dat.rowj, slab = [NaN], annotate = false, header = "Subphylum",
                         xlim = [-1.5, 1.2], ylim = [0.4, p + 2.5], cex = 1, pch = 19,
                         col = cols[p + 1 .- row0] .* "8C", colci = "#FFFFFF00",
                         transf = tanh, digits = 1, xlab = "Correlation")
rec = r.rec   # the recorder that holds the forest plot; later calls add to it
text!(rec, fill(-1.5, p), rws, lv; pos = 4)
abline!(rec; h = collect(0:p) .+ 0.5, col = "gray70", lwd = 0.5)
segments!(rec, pred.pi_lb, rws, pred.pi_ub, rws; lwd = 1)
segments!(rec, pred.ci_lb, rws, pred.ci_ub, rws; lwd = 3)
points!(rec, pred.pred, rws; pch = 21, bg = cols, cex = 1.5)
text!(rec, [1.2], [p + 1.5], ["k"]; pos = 2, font = 2)
text!(rec, fill(1.2, p), rws, [string(count(==(l), dat.subphylum)) for l in lv]; pos = 2, cex = 0.8)
render_trace(rec.calls; file = "forest_orchard_Julia.png", size = (800, 550))   # Makie writes 2 px per unit
```

These snippets run on their own once the packages are installed. In Python, `textstyle.py` (in this folder) is a small helper that makes the headers bold and sets the size of the tick labels; the renderer does not do that by itself. The Python snippet also sets the x axis title (`Correlation`) with one extra line, because the renderer does not draw it.
The first subphylum is drawn at the top. Julia spells the `struct` argument `struct_`, because `struct` is a reserved word in Julia. The vertical offsets use a fixed sequence rather than random numbers so that all three languages draw the same positions.
The scripts that produced the saved results (`orchard.R`, `orchard.py`, `orchard.jl`) run these snippets and additionally write the numbers to a results file.

## Results

### The three figures

R:

![Orchard-style forest plot drawn in R](forest_orchard_R.png)

Python:

![Orchard-style forest plot drawn in Python](forest_orchard_Python.png)

Julia:

![Orchard-style forest plot drawn in Julia](forest_orchard_Julia.png)

### Numbers behind the figure

| Data after the Fisher z transformation | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of correlations | 469 | 469 | 469 | 0 | ok |
| Number of model coefficients | 5 | 5 | 5 | 0 | ok |
| Number of studies | 115 | 115 | 115 | 0 | ok |
| Sum of the z values | 119.958 | 119.958 | 119.958 | 5.7e-13 | ok |
| Sum of the sampling variances | 32.1758 | 32.1758 | 32.1758 | 7.8e-14 | ok |
| Sum of the vertical plot positions | 1468.54 | 1468.54 | 1468.54 | 1.1e-12 | ok |

| Pooled Fisher z by subphylum | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Amphibia: estimate | 0.300773 | 0.300773 | 0.300773 | 8.0e-12 | ok |
| Aves: estimate | 0.136514 | 0.136514 | 0.136514 | 5.3e-12 | ok |
| Insecta: estimate | 0.233003 | 0.233003 | 0.233003 | 1.4e-10 | ok |
| Mammalia: estimate | 0.200723 | 0.200723 | 0.200723 | 7.5e-11 | ok |
| Teleostei: estimate | 0.616803 | 0.616803 | 0.616803 | 2.2e-11 | ok |
| Amphibia: standard error | 0.0439267 | 0.0439267 | 0.0439267 | 8.6e-12 | ok |
| Aves: standard error | 0.031844 | 0.031844 | 0.031844 | 4.7e-13 | ok |
| Insecta: standard error | 0.0489856 | 0.0489856 | 0.0489856 | 9.1e-11 | ok |
| Mammalia: standard error | 0.0187137 | 0.0187137 | 0.0187137 | 4.6e-11 | ok |
| Teleostei: standard error | 0.06045 | 0.06045 | 0.06045 | 7.5e-11 | ok |

| Variance components (Fisher z scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Amphibia: variance between studies | 0.017918 | 0.017918 | 0.017918 | 1.0e-11 | ok |
| Aves: variance between studies | 0.00425273 | 0.00425273 | 0.00425273 | 1.0e-12 | ok |
| Insecta: variance between studies | 0.0196434 | 0.0196434 | 0.0196434 | 1.1e-10 | ok |
| Mammalia: variance between studies | 0.00540453 | 0.00540453 | 0.00540453 | 6.6e-11 | ok |
| Teleostei: variance between studies | 0.0610685 | 0.0610685 | 0.0610685 | 1.7e-10 | ok |
| Amphibia: variance within studies | 0.00953402 | 0.00953402 | 0.00953402 | 9.0e-12 | ok |
| Aves: variance within studies | 0.0126899 | 0.0126899 | 0.0126899 | 7.1e-12 | ok |
| Insecta: variance within studies | 0.00382272 | 0.00382272 | 0.00382272 | 5.2e-11 | ok |
| Mammalia: variance within studies | 0.00594589 | 0.00594589 | 0.00594589 | 3.9e-11 | ok |
| Teleostei: variance within studies | 0.0631523 | 0.0631523 | 0.0631523 | 2.1e-10 | ok |
| Restricted log-likelihood | -5.8329 | -5.8329 | -5.8329 | 3.7e-13 | ok |

| Pooled correlation with intervals (back-transformed) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Amphibia: estimate | 0.292019 | 0.292019 | 0.292019 | 7.3e-12 | ok |
| Amphibia: CI lower | 0.21144 | 0.21144 | 0.21144 | 8.6e-12 | ok |
| Amphibia: CI upper | 0.368657 | 0.368657 | 0.368657 | 2.1e-11 | ok |
| Amphibia: PI lower | -0.0351717 | -0.0351717 | -0.0351717 | 9.9e-11 | ok |
| Amphibia: PI upper | 0.56267 | 0.56267 | 0.56267 | 7.9e-11 | ok |
| Aves: estimate | 0.135672 | 0.135672 | 0.135672 | 5.2e-12 | ok |
| Aves: CI lower | 0.0739657 | 0.0739657 | 0.0739657 | 6.1e-12 | ok |
| Aves: CI upper | 0.196344 | 0.196344 | 0.196344 | 5.7e-12 | ok |
| Aves: PI lower | -0.125461 | -0.125461 | -0.125461 | 5.1e-11 | ok |
| Aves: PI upper | 0.379225 | 0.379225 | 0.379225 | 3.6e-11 | ok |
| Insecta: estimate | 0.228876 | 0.228876 | 0.228876 | 1.3e-10 | ok |
| Insecta: CI lower | 0.136143 | 0.136143 | 0.136143 | 4.2e-11 | ok |
| Insecta: CI upper | 0.317634 | 0.317634 | 0.317634 | 2.8e-10 | ok |
| Insecta: PI lower | -0.0820294 | -0.0820294 | -0.0820294 | 2.9e-10 | ok |
| Insecta: PI upper | 0.499185 | 0.499185 | 0.499185 | 4.2e-10 | ok |
| Mammalia: estimate | 0.19807 | 0.19807 | 0.19807 | 7.2e-11 | ok |
| Mammalia: CI lower | 0.162589 | 0.162589 | 0.162589 | 1.5e-11 | ok |
| Mammalia: CI upper | 0.23304 | 0.23304 | 0.23304 | 1.6e-10 | ok |
| Mammalia: PI lower | -0.0112845 | -0.0112845 | -0.0112845 | 1.9e-10 | ok |
| Mammalia: PI upper | 0.390789 | 0.390789 | 0.390789 | 2.9e-10 | ok |
| Teleostei: estimate | 0.548898 | 0.548898 | 0.548898 | 1.5e-11 | ok |
| Teleostei: CI lower | 0.460798 | 0.460798 | 0.460798 | 1.3e-10 | ok |
| Teleostei: CI upper | 0.626287 | 0.626287 | 0.626287 | 7.7e-11 | ok |
| Teleostei: PI lower | -0.0838747 | -0.0838747 | -0.0838747 | 1.1e-09 | ok |
| Teleostei: PI upper | 0.866206 | 0.866206 | 0.866206 | 2.6e-10 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 52 quantities. The largest absolute difference from R in any of them is 1.1e-09;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder
and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The variance components come from a numerical optimiser; the largest difference from R in any of the ten is 2.1e-10.
The figures were compared by eye: the point positions, the pooled estimates and the intervals agree. All three languages accept 8-digit hex colours (red, green, blue, alpha), so the points are semi-transparent in every figure; we viewed each of the three figures. Two small differences remain: R prints the axis ticks as -1.0, -0.5, 0.0 and so on (it follows `digits = 1`), while Python and Julia print -1, -0.5, 0, 0.5, 1; and the x axis title in Python is added by hand, as described above. The jitter is deterministic, so the figures can be reproduced exactly.

## How to read it

- **Reading one row.** Each coloured dot is one correlation. The circle is the pooled correlation of the group, the thick line its 95% confidence interval, and the thin line the 95% prediction interval, which also contains the between-study
  and within-study variance of that group, so it says where a new correlation from that group would be expected to fall.
- **Which group differs.** Teleostei has the highest pooled correlation (0.55) and Aves the lowest (0.14). The confidence interval of Aves runs from 0.07 to 0.20.
- **Why the prediction intervals differ in width.** The model lets the variances differ by group. The prediction interval is widest for Teleostei (0.95 wide) and narrowest for Mammalia (0.40). With one common variance for all groups, the prediction intervals would differ only through the standard errors of the group means.
- **Between and within studies.** The variance between studies ranges from 0.004 to 0.061 across the groups and the variance within studies from 0.004 to 0.063 (Fisher z scale). The within-study variance of Teleostei is the largest.
  With only 115 studies in the subset, treat these as rough numbers.
- **Not a result about the full data.** This is a subset chosen for speed, not a sample: it keeps the first correlations of each group in id order. Do not read the group means as findings about assortative mating.
- **The vertical jitter** carries no information; it only spreads points that share a row. Here it is a fixed pattern. `forest()` still draws each symbol with a size that grows with the precision of the correlation, so imprecise correlations appear smaller.

## Not yet available

- **Full data set.** The model on all 1828 correlations (11 subphyla, 457 studies, 22 variance components) was not used for the figure. We did run it once in each language on this machine, with `sparse = TRUE` and one run per language (single timings, so only a rough guide): R took 92 seconds, Python 267 seconds and Julia 437 seconds (the Julia time includes compiling). R without `sparse` took 361 seconds. All three gave the same 22 variance components to four decimals. Julia and Python accept `sparse` but we did not check whether they use it internally, so do not read the timings as a comparison of sparse algebra. The subset above keeps every call quick. The phylogenetic tree that comes with the data set is not used on this page.
- **Transparent colours.** These work in all three languages: 8-digit hex colours such as `#0072B28C` produced semi-transparent points in R, Python and Julia (we ran each one). R's `adjustcolor()` is not needed.
- **Fonts and axis title.** Bold text in Python needs the helper mentioned above, and so does the axis title (a one-line addition); in Julia bold headers and the axis title work directly.
- **The orchaRd package.** R's `orchaRd` package draws orchard plots directly; there is no counterpart in Python or Julia here, so the plot is assembled by hand in all three languages.

## Credit

Inspired by the "Forest Plot in Orchard Style" page of the metafor project wiki (https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style); see the original for the R version.
The orchard plot is from Nakagawa, Lagisz, O'Dea, Rutkowska, Yang, Noble and Senior (2021), Research Synthesis Methods, 12(1), 4-12, doi 10.1002/jrsm.1424. The data are from the meta-analysis of
Rios Moura, Oliveira Gonzaga, Silva Pinto, Vasconcellos-Neto and Requena (2021), Ecology Letters, 24(5), 1089-1102, doi 10.1111/ele.13690. The code, text and figures on this page were written for this project.
