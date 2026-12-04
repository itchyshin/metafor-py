# GOSH plot

## Description

A single pooled estimate can hide how much it depends on which studies are included. The GOSH plot (graphical display of study heterogeneity) shows this directly: it fits the
same model to every possible subset of the studies and plots each subset's heterogeneity statistic against its pooled estimate. If the studies are homogeneous the points form
one compact cloud. If a few influential or outlying studies drive the result, the cloud splits into clusters, one for each combination of those studies being in or out.

This page uses the 16 trials of the `dat.egger2001` data set of the metadat package (events and group sizes in a treatment and a control arm), computes log odds ratios,
fits an equal-effects model, and runs `gosh` on all 2^16 - 1 = 65535 non-empty subsets. Because every subset is used, no random sampling of subsets and no random numbers are
involved, so the three languages fit exactly the same models. The plot shows I^2 against the pooled log odds ratio, with a histogram and a density curve on each margin. The
same steps run in R metafor 5.3-4, metafor for Python and metafor for Julia. The data are read with the metadat companion packages; no rows are printed here.

A second part uses a model with a moderator, where the plot becomes a scatter-plot matrix, and the `trim` argument that leaves out the extreme subsets. It uses the 13 BCG vaccine trials
(`dat.bcg`), log risk ratios, and absolute latitude as the moderator, again with every subset fitted.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load `dat.egger2001` (16 trials).
2. Compute log odds ratios and sampling variances with `escalc`.
3. Fit an equal-effects model (method `EE`) to all trials.
4. Run `gosh` to fit the model to all 65535 subsets.
5. Draw the GOSH plot of I^2 against the pooled estimate.
6. Summarise the subset results and split them by whether the most precise trial is in the subset; compare across languages.
7. Fit a meta-regression on latitude to the BCG trials and run `gosh` on all its subsets.
8. Draw the scatter-plot matrix of I^2, the intercept and the slope, with and without `trim = 0.01`; compare across languages.

### R

```r
# GOSH plot: the model fitted to every possible subset of the studies
library(metafor)

dat <- dat.egger2001   # 16 trials, events and group sizes in a treatment and a control arm

# Log odds ratios and an equal-effects model for all trials
dat <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)
res <- rma(yi, vi, data = dat, method = "EE")
res

# Fit the model to all 2^16 - 1 = 65535 subsets of the trials (every subset is used, so no random numbers are involved)
sav <- gosh(res, progbar = FALSE)

# Scatter plot of I^2 against the pooled estimate, with marginal histograms and density curves
png("gosh_R.png", width = 8, height = 8, units = "in", res = 200)
plot(sav, breaks = 40)
dev.off()


# Part 2: a model with a moderator (BCG vaccine trials, absolute latitude), where gosh results have several columns
dat2 <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res2 <- rma(yi, vi, mods = ~ ablat, data = dat2, method = "EE")

# Subsets too small to estimate the intercept and slope cannot be fitted; gosh counts them
sav2 <- gosh(res2, progbar = FALSE)
sav2

# With a moderator the plot is a scatter-plot matrix of I^2 and the coefficients
png("gosh_mods_R.png", width = 7, height = 7, units = "in", res = 150)
plot(sav2, breaks = 30)
dev.off()

# trim = 0.01 leaves out the subsets in the outer 1% tails of I^2 or of any coefficient
png("gosh_mods_trim_R.png", width = 7, height = 7, units = "in", res = 150)
plot(sav2, breaks = 30, trim = 0.01)
dev.off()
```

### Python

```python
# GOSH plot: the model fitted to every possible subset of the studies
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(metadat.load("dat.egger2001"))   # 16 trials, events and group sizes in a treatment and a control arm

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
dat2 = pd.DataFrame(metadat.load("dat.bcg"))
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

### Julia

```julia
# GOSH plot: the model fitted to every possible subset of the studies
using Metafor
using Metafor: r_hist, r_density
using Metadat
using CairoMakie

dat = Metadat.dat_egger2001()   # 16 trials, events and group sizes in a treatment and a control arm

# Log odds ratios and an equal-effects model for all trials
dat = escalc("OR"; ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, data = dat)
res = rma(dat.yi, dat.vi; method = "EE")
res

# Fit the model to all 2^16 - 1 = 65535 subsets of the trials (every subset is used, so no random numbers are involved)
sav = gosh(res; progbar = false)

# Scatter plot of I^2 against the pooled estimate, with marginal histograms and density curves.
# Drawn here with Makie from the gosh result: plot_gosh() makes the same figure, but its renderer adds each of
# the 65535 points as a separate object and is far too slow at this size.
x, y = sav.res.estimate, sav.res.I2
hx, hy = r_hist(x; breaks = 40), r_hist(y; breaks = 40)       # histograms with R's break points
dx, dy = r_density(x), r_density(y)                           # kernel densities with R's bandwidth rule
fig = Figure(size = (800, 800))
ax  = Axis(fig[2, 1]; xlabel = "Overall Estimate", ylabel = "I²", xgridvisible = false, ygridvisible = false)
axt = Axis(fig[1, 1]; xgridvisible = false, ygridvisible = false)
axr = Axis(fig[2, 2]; xgridvisible = false, ygridvisible = false)
scatter!(ax, Point2f.(x, y); markersize = 3, color = (:black, 0.1))
barplot!(axt, hx.mids, hx.density; width = diff(hx.breaks), color = (:gray50, 1.0), strokecolor = :gray85, strokewidth = 0.5)
lines!(axt, dx.x, dx.y; color = :black, linewidth = 2)
barplot!(axr, hy.mids, hy.density; width = diff(hy.breaks), direction = :x, color = (:gray50, 1.0), strokecolor = :gray85, strokewidth = 0.5)
lines!(axr, dy.y, dy.x; color = :black, linewidth = 2)
linkxaxes!(ax, axt); linkyaxes!(ax, axr)
hidedecorations!(axt); hidedecorations!(axr); hidespines!(axt, :l, :r, :t); hidespines!(axr, :b, :r, :t)
colsize!(fig.layout, 1, Relative(0.78)); rowsize!(fig.layout, 2, Relative(0.78))
colgap!(fig.layout, 4); rowgap!(fig.layout, 4)
save("gosh_Julia.png", fig; px_per_unit = 2)


# Part 2: a model with a moderator (BCG vaccine trials, absolute latitude), where gosh results have several columns
using Metafor: rtext_gosh
dat2 = Metadat.dat_bcg()
dat2 = escalc("RR"; ai = dat2.tpos, bi = dat2.tneg, ci = dat2.cpos, di = dat2.cneg, data = dat2)
res2 = rma(dat2.yi, dat2.vi; mods = reshape(Float64.(dat2.ablat), :, 1), method = "EE")

# Subsets too small to estimate the intercept and slope cannot be fitted; gosh counts them
sav2 = gosh(res2; progbar = false)
print(rtext_gosh(sav2))            # the text of R's printed summary

# The package records the scatter-plot matrix (trim = 0.01 leaves out the subsets in the outer 1% tails of
# I^2 or of any coefficient); the matrix of plotted values is stored in the last drawing call.
# Turning the recording into a picture with the package's renderer takes far too long, so the matrix is drawn with Makie.
function gosh_matrix(rec, file)
    x = rec.args["x"]; n = length(x) ÷ 3
    M = reshape(Float64.(x), n, 3)
    lab = ["I²", "Intercept", "ablat"]
    fig = Figure(size = (700, 700))
    for i in 1:3, j in 1:3
        ax = Axis(fig[i, j]; xgridvisible = false, ygridvisible = false)
        if i == j
            hist!(ax, M[:, i]; bins = 30, normalization = :pdf, color = (:gray50, 1.0), strokecolor = :gray85, strokewidth = 0.5)
            text!(ax, 0.5, 0.9; text = lab[i], space = :relative, align = (:center, :center))
        else
            scatter!(ax, M[:, j], M[:, i]; markersize = 3, color = (:black, n^-0.2))
        end
    end
    save(file, fig; px_per_unit = 2)
    n
end
gosh_matrix(plot_gosh(sav2; breaks = 30).trace[end], "gosh_mods_Julia.png")
gosh_matrix(plot_gosh(sav2; breaks = 30, trim = 0.01).trace[end], "gosh_mods_trim_Julia.png")
```

These snippets run on their own once the package and its metadat companion are installed. The scripts that produced the saved results (`plots-gosh-plot.R`, `plots-gosh-plot.py`, `plots-gosh-plot.jl`)
run these snippets and additionally write the numbers to a results file.

## Figures

R metafor 5.3-4:

![GOSH plot of the 16 trials, drawn in R](gosh_R.png)

metafor for Python:

![GOSH plot of the 16 trials, drawn in Python](gosh_Python.png)

metafor for Julia:

![GOSH plot of the 16 trials, drawn in Julia](gosh_Julia.png)

The three figures show the same clouds of points and the same marginal distributions. The R and Python figures come from each package's `plot` method for `gosh` results; the Julia figure is drawn with Makie (see What each language provides). They differ in styling: the size of the points, the fonts, the label of the horizontal axis
and the drawing of the marginal histograms come from each language's own drawing code. With 65535 overlapping points, the density of the cloud is what to read, not single points.

The scatter-plot matrix for the meta-regression, all fitted subsets (R, Python, Julia):

![Scatter-plot matrix of I^2, intercept and slope, R](gosh_mods_R.png)

![Scatter-plot matrix of I^2, intercept and slope, Python](gosh_mods_Python.png)

![Scatter-plot matrix of I^2, intercept and slope, Julia](gosh_mods_Julia.png)

The same matrix with `trim = 0.01` (R, Python, Julia):

![Trimmed scatter-plot matrix, R](gosh_mods_trim_R.png)

![Trimmed scatter-plot matrix, Python](gosh_mods_trim_Python.png)

![Trimmed scatter-plot matrix, Julia](gosh_mods_trim_Julia.png)

The R and Python matrices come from each package's `plot` method. The Julia matrices are drawn with Makie from the matrix of plotted values that the package's own `plot_gosh` records
(so the trimming is done by the package); they have histograms but no density curves on the diagonal, and different axis styling. Without trimming, a few subsets of two trials give intercepts
and slopes so extreme that the axes stretch to fit them and the bulk of the points is squeezed into a narrow band; trimming removes that.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Subsets fitted | 65535 (all non-empty subsets of 16 trials) |
| Pooled estimate, all trials (log odds ratio) | 0.0148 (SE 0.0305), I^2 = 68.1% |
| Pooled estimate over the subsets | median 0.0148, quartiles -0.5535 and 0.0354, range -2.408 to 0.223 |
| I^2 over the subsets | median 52.5%, quartiles 24.8% and 68.7%, range 0.0% to 87.5% |
| Subsets containing the most precise trial (trial 16) | 32768: median estimate 0.0354, range 0.014 to 0.058 |
| Subsets without it | 32767: median estimate -0.5535, range -2.408 to 0.223 |

### Equal-effects model for all 16 trials

| Equal-effects model for all 16 trials | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log odds ratio | 0.0147545 | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| Standard error | 0.0305129 | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| I^2 (percent) | 68.1254 | 68.1254 | 68.1254 | 7.8e-13 | ok |
| Q statistic (15 df) | 47.0593 | 47.0593 | 47.0593 | 1.1e-12 | ok |

### All 65535 subsets: distribution of the pooled estimate

| All 65535 subsets: distribution of the pooled estimate | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of subsets fitted | 65535 | 65535 | 65535 | 0 | ok |
| Mean | -0.342439 | -0.342439 | -0.342439 | 1.2e-15 | ok |
| Minimum | -2.40752 | -2.40752 | -2.40752 | 0 | ok |
| First quartile | -0.553456 | -0.553456 | -0.553456 | 4.4e-16 | ok |
| Median | 0.0147545 | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| Third quartile | 0.0353985 | 0.0353985 | 0.0353985 | 4.9e-17 | ok |
| Maximum | 0.223144 | 0.223144 | 0.223144 | 2.8e-16 | ok |

### All 65535 subsets: distribution of I^2 (percent)

| All 65535 subsets: distribution of I^2 (percent) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean | 45.1552 | 45.1552 | 45.1552 | 1.4e-13 | ok |
| Minimum | 0 | 0 | 0 | 0 | ok |
| First quartile | 24.8066 | 24.8066 | 24.8066 | 2.8e-14 | ok |
| Median | 52.5244 | 52.5244 | 52.5244 | 1.4e-14 | ok |
| Third quartile | 68.6902 | 68.6902 | 68.6902 | 0 | ok |
| Maximum | 87.535 | 87.535 | 87.535 | 2.8e-14 | ok |

### Subsets with and without the most precise trial

| Subsets with and without the most precise trial | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Position of the most precise trial in the data | 16 | 16 | 16 | 0 | ok |
| Subsets that contain it | 32768 | 32768 | 32768 | 0 | ok |
| Subsets that do not contain it | 32767 | 32767 | 32767 | 0 | ok |
| Median estimate, with it | 0.0353929 | 0.0353929 | 0.0353929 | 2.1e-17 | ok |
| Median estimate, without it | -0.55346 | -0.55346 | -0.55346 | 3.3e-16 | ok |
| Mean estimate, with it | 0.035581 | 0.035581 | 0.035581 | 2.1e-17 | ok |
| Mean estimate, without it | -0.72047 | -0.72047 | -0.72047 | 6.7e-16 | ok |
| Smallest estimate, with it | 0.0139405 | 0.0139405 | 0.0139405 | 4.3e-17 | ok |
| Largest estimate, with it | 0.0582771 | 0.0582771 | 0.0582771 | 6.9e-18 | ok |
| Smallest estimate, without it | -2.40752 | -2.40752 | -2.40752 | 0 | ok |
| Largest estimate, without it | 0.223144 | 0.223144 | 0.223144 | 2.8e-16 | ok |
| Median I^2, with it | 68.6623 | 68.6623 | 68.6623 | 1.4e-14 | ok |
| Median I^2, without it | 25.5779 | 25.5779 | 25.5779 | 7.1e-14 | ok |

### Meta-regression on latitude (BCG trials)

All 2^13 - 1 = 8191 subsets of the 13 trials are used. 8178 of them are attempted (the difference of 13 equals the number of single-trial subsets, which cannot give an intercept and a slope); in R, Python and Julia
4 of those did not give a fit (all of them subsets of two trials, checked in R), leaving 8174. The printed summary of the result (R `print`, Python `print`, and for Julia
the text returned by `Metafor.rtext_gosh`) has the same numbers to the four decimals shown in all three languages. Across the fitted subsets the median slope is -0.0294 log risk ratio per degree of latitude (quartiles -0.0349 and -0.0247),
and the median I^2 is 62.2%. The extreme intercepts (-13.66 and 22.73) come from subsets of two trials, where the slope is hardly identified.
With `trim = 0.01` the matrix holds 7902 of the 8178 subsets: 276 are left out because one of the three plotted variables lies in its outer 1% on either side.
The number of plotted subsets is read, in R, from the matrix handed to `pairs()` by `plot` (by tracing that call), and in Python and Julia from the matrix recorded by `plot_gosh`.

| Meta-regression on latitude: subsets, and I^2 over the fitted subsets | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Subsets attempted | 8178 | 8178 | 8178 | 0 | ok |
| Subsets fitted successfully | 8174 | 8174 | 8174 | 0 | ok |
| Subsets in the scatter-plot matrix | 8178 | 8178 | 8178 | 0 | ok |
| Subsets in the matrix with trim = 0.01 | 7902 | 7902 | 7902 | 0 | ok |
| I^2 mean | 53.8294 | 53.8294 | 53.8294 | 8.5e-14 | ok |
| I^2 first quartile | 46.2798 | 46.2798 | 46.2798 | 2.1e-13 | ok |
| I^2 median | 62.2399 | 62.2399 | 62.2399 | 1.4e-13 | ok |
| I^2 third quartile | 70.8521 | 70.8521 | 70.8521 | 2.7e-13 | ok |
| I^2 maximum | 93.7074 | 93.7074 | 93.7074 | 4.3e-14 | ok |

| Meta-regression on latitude: intercept and slope over the fitted subsets | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept, mean | 0.305943 | 0.305943 | 0.305943 | 4.4e-16 | ok |
| Intercept, minimum | -13.6612 | -13.6612 | -13.6612 | 2.8e-12 | ok |
| Intercept, first quartile | 0.166502 | 0.166502 | 0.166502 | 1.7e-15 | ok |
| Intercept, median | 0.326251 | 0.326251 | 0.326251 | 7.4e-15 | ok |
| Intercept, third quartile | 0.437381 | 0.437381 | 0.437381 | 1.1e-16 | ok |
| Intercept, maximum | 22.7284 | 22.7284 | 22.7284 | 1.9e-12 | ok |
| Slope, mean | -0.0292701 | -0.0292701 | -0.0292701 | 4.5e-17 | ok |
| Slope, minimum | -1.28154 | -1.28154 | -1.28154 | 1.1e-13 | ok |
| Slope, first quartile | -0.0348736 | -0.0348736 | -0.0348736 | 3.5e-17 | ok |
| Slope, median | -0.0294149 | -0.0294149 | -0.0294149 | 5.2e-17 | ok |
| Slope, third quartile | -0.0246842 | -0.0246842 | -0.0246842 | 1.7e-17 | ok |
| Slope, maximum | 0.292615 | 0.292615 | 0.292615 | 5.5e-14 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 51 quantities. The largest absolute difference from R in any of them is 2.8e-12;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. An equal-effects model has a closed-form estimate, so the 65535 subset fits agree to rounding error, and the summaries
of them (quartiles, medians, means) do too. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## What each language provides

Both options of R's `plot` method for `gosh` objects that go beyond the basic plot were run in all three languages on this page, and work: `trim` (leaves out the extreme subsets before drawing) and the
scatter-plot matrix drawn when the model has moderators. In Python, `plot_gosh(..., trim=...)` and the matrix are drawn by the package. In Julia, `plot_gosh` takes `trim` and records the matrix, and the numbers
of plotted subsets agree with R and Python (tables above).

Limits seen here, all in Julia:

- **Drawing is slow.** `plot_gosh` itself (building the record of what to draw) took 2.2 s for the 65535 subsets of the first model. Turning that record into a picture with the package's renderer did not finish: the run
  was stopped at the 15 minute limit I set. The trimmed matrix for the 8178 meta-regression subsets did not finish drawing within 280 seconds either, when stopped. Both Julia figure types on this page are
  therefore drawn directly with Makie, from the gosh result (first model) or from the matrix recorded by `plot_gosh` (meta-regression), using the package's histogram and density routines for the first model.
  The numbers are unaffected. These were single timed attempts on one machine, not a benchmark.
- **Printing.** `println` of the Julia `gosh` result shows the raw columns. The translation of R's printed summary exists as `Metafor.rtext_gosh`; called on the meta-regression result it gives the same table as R and Python
  (see the Results text above). It is not called automatically when the result is displayed.
- **Styling.** The Julia matrices have no density curves, and the figures differ from R in fonts, point size and axes in all three languages.

Not run on this page: according to the package documentation, when the number of possible subsets is above 10^6 `gosh` fits a random sample of subsets, and that sample would depend on each language's random number generator, so it is not expected to match R draw for draw. Here 65535 and 8191 are below that limit.

## How to read it

- **Whole-data result.** With all 16 trials the equal-effects estimate is 0.015 (SE 0.031) with I^2 = 68%: close to no effect, but with strong heterogeneity.
- **Clusters.** The cloud is not one blob. Most of the points sit on a narrow vertical band at an estimate near 0.04; other clusters lie around -0.5 and between -1.5 and -0.7.
- **What separates the clusters.** The narrow band consists of the subsets that contain the most precise trial (trial 16 in the data). Its weight under an equal-effects model is so large that it pins the estimate near
  0.035 whatever else is in the subset (the 32768 subsets that contain it have estimates between 0.01 and 0.06).
  Without it (32767 subsets) the median estimate is -0.553, and the estimates spread from -2.41 to 0.22 depending on which of the smaller trials are included.
- **Heterogeneity.** The median I^2 is 69% in the subsets that contain that trial and 26% in those that do not; over all subsets I^2 runs from 0% to 88%. Much of the heterogeneity is therefore a
  disagreement between the one large trial and the smaller ones, which is what a pattern of separate clusters indicates.
- **Meta-regression.** With latitude as the moderator the slope stays negative across the bulk of the 8174 fitted subsets (median -0.029); only subsets of two to four trials give intercepts beyond 5 in absolute value (checked in R).
  The matrix shows slope and intercept moving together along a line, an expected pattern when the subsets cover only a narrow range of latitudes.
- **Use.** A GOSH plot does not say which study is wrong. It tells you that the conclusion depends on a small set of studies and which ones to look at more closely, for example with leave-one-out and influence diagnostics.
- **Data.** The trial counts come from a published collection through the metadat package; the page makes no claim about the underlying intervention beyond what the plot and tables show.

Inspired by the page "GOSH Plot" on the metafor project website (https://www.metafor-project.org/doku.php/plots:gosh_plot); see the original for the R version. The code and figures on this page were written for this project.
