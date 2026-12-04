# The L'Abbe plot for binary outcomes

## Description

A L'Abbe plot compares, study by study, the outcome in the two arms of a trial with a binary (or event-rate) outcome. Every
study contributes one point: the control-arm value is its horizontal position and the treated-arm value its vertical position
(`flip` reverses this). The values are risks, or a transformation of them such as log risks, log odds or log rates. A study without
any difference between the arms falls on the 45-degree line. When the vertical axis is the treated arm and the event is harmful,
a point under that line means the treated arm fared better in that study. Larger symbols mark more precise studies. Reading the
cloud of points tells you how heterogeneous the studies are and whether the benefit depends on the baseline risk.

In metafor, `labbe()` takes a fitted model and needs the original counts, so the model must be fitted from the counts of each study
(`ai`, `bi`, `ci`, `di`, or the event counts and person-times `x1i`, `t1i`, `x2i`, `t2i`), not from effect sizes. The summary effect
is drawn as a dashed line. `ci` adds a confidence band around that line and `pi` a prediction band, `transf` back-transforms the axes
(for example log risks to risks), `lim` fixes the axis range and `flip` swaps the roles of the axes.

This page uses 16 trials of selective decontamination of the digestive tract, the data set `dat.damico2009` from the metadat
companion packages (the first three rows are shown only to illustrate the structure; the other rows are not reproduced here):

| study | year | xt | nt | xc | nc | conceal | blind |
|---|---|---|---|---|---|---|---|
| Abele-Horn | 1997 | 13 | 58 | 23 | 30 | 0 | 0 |
| Aerdts | 1991 | 1 | 28 | 29 | 60 | 1 | 0 |
| Blair | 1991 | 12 | 161 | 38 | 170 | 1 | 0 |

Here `xt` of `nt` treated patients and `xc` of `nc` control patients had the event. The person-time example loads `dat.hart1999` in the same way; its columns `x1i`, `t1i`, `x2i`, `t2i` are events and person-time in the treated and control groups. We fit a random-effects model for the
log risk ratio (REML) and a second one for the log odds ratio, then draw three figures: the default plot, a plot on the risk scale with
both bands, and an odds-ratio plot with the axes swapped. A fourth figure uses a person-time outcome (the six anticoagulant trials of `dat.hart1999`, incidence rate ratio), and a last check tries the Mantel-Haenszel and Peto fits.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load `dat.damico2009` from the metadat package of each language.
2. Fit the random-effects model for the log risk ratio from the counts (`ai`, `bi`, `ci`, `di`), with REML. The cell counts are needed because the plot is drawn from the original risks, not from the effect sizes.
3. Draw the default plot with the reference line, the line for the estimated effect, a grid and a legend.
4. Redraw on the risk scale (`transf = exp`) with the 95% confidence band and the prediction band, with both axes running from 0 to 1.
5. Fit the odds-ratio model and draw its plot with `flip` so that the treated group is on the horizontal axis.
6. Fit the incidence rate ratio model to `dat.hart1999` and draw it with both bands (plot 4).
7. Try `labbe()` on a Mantel-Haenszel fit and a Peto fit, and compare what each language reports.
8. Compare the fitted models and the plotted coordinates across the three languages.

### R

```r
# L'Abbe plot of treated against control event risks (16 trials, selective decontamination of the digestive tract)
.libPaths(c("path/to/your/R-library", .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
library(metadat)

dat <- dat.damico2009   # columns: study, year, xt, nt, xc, nc, conceal, blind

# Random-effects model for the log risk ratio, fitted straight from the counts
# (the L'Abbe plot needs the counts, so we give ai, bi, ci, di rather than yi and vi)
res <- rma(measure = "RR", ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat, method = "REML")

# Plot 1: default plot (diagonal of no effect, dashed line for the pooled effect)
png("labbe_default_R.png", width = 6, height = 6, units = "in", res = 150)
d1 <- labbe(res, grid = TRUE, legend = TRUE, xlab = "Log risk, control", ylab = "Log risk, treated")
dev.off()

# Plot 2: back-transform the axes to risks with transf = exp, add the 95% confidence band and the prediction band
png("labbe_bands_R.png", width = 6, height = 6, units = "in", res = 150)
d2 <- labbe(res, transf = exp, ci = TRUE, pi = TRUE, lim = c(0, 1), grid = TRUE,
            xlab = "Risk, control", ylab = "Risk, treated")
dev.off()

# Plot 3: same model for the odds ratio, with the plot swapped (control on the vertical axis, flip = TRUE)
res_or <- rma(measure = "OR", ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat, method = "REML")
png("labbe_or_flip_R.png", width = 6, height = 6, units = "in", res = 150)
d3 <- labbe(res_or, flip = TRUE, grid = TRUE, xlab = "Log odds, treated", ylab = "Log odds, control")
dev.off()

# Plot 4: person-time outcome. Six trials of anticoagulants against placebo or control for stroke prevention
# (dat.hart1999: x1i events and t1i person-years in the treated group, x2i and t2i in the control group)
dat_ir <- dat.hart1999
res_ir <- rma(measure = "IRR", x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat_ir, method = "REML")
png("labbe_irr_R.png", width = 6, height = 6, units = "in", res = 150)
d4 <- labbe(res_ir, ci = TRUE, pi = TRUE, grid = TRUE, xlab = "Log rate, control", ylab = "Log rate, treated")
dev.off()

# Other fit types, using the damico2009 counts: the confidence band works for a Mantel-Haenszel fit,
# the prediction band does not (there is no prediction interval for such a fit), and a Peto fit is refused
res_mh <- rma.mh(measure = "RR", ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat)
png("labbe_tmp_R.png")
d5 <- labbe(res_mh, ci = TRUE)
dev.off(); unlink("labbe_tmp_R.png")
mh_pi <- tryCatch({ png("labbe_tmp_R.png"); labbe(res_mh, ci = TRUE, pi = TRUE); "drawn" },
                  error = function(e) conditionMessage(e), finally = { dev.off(); unlink("labbe_tmp_R.png") })
res_peto <- rma.peto(ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat)
peto <- tryCatch({ png("labbe_tmp_R.png"); labbe(res_peto, ci = TRUE); "drawn" },
                 error = function(e) conditionMessage(e), finally = { dev.off(); unlink("labbe_tmp_R.png") })

# The other two person-time measures, IRD and IRSD, on the same trials (only the plotted coordinates are kept)
ird <- sapply(c("IRD", "IRSD"), function(m) {
  r <- rma(measure = m, x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat_ir, method = "REML")
  png("labbe_tmp_R.png"); d <- labbe(r); dev.off(); unlink("labbe_tmp_R.png"); sum(d$x) + sum(d$y) })
```

### Python

```python
# L'Abbe plot of treated against control event risks (16 trials, selective decontamination of the digestive tract)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.damico2009")   # columns: study, year, xt, nt, xc, nc, conceal, blind

# Random-effects model for the log risk ratio, fitted straight from the counts
# (the L'Abbe plot needs the counts, so we give ai, bi, ci, di rather than yi and vi)
kw = dict(ai=dat["xt"], bi=dat["nt"] - dat["xt"], ci=dat["xc"], di=dat["nc"] - dat["xc"], method="REML")
res = mf.rma(measure="RR", **kw)

def save(r, name, size=(6, 6)):
    # draw=False returns the plot recipe in r["trace"]; render() draws it with matplotlib
    fig, ax = render(r["trace"], figsize=size)
    fig.set_size_inches(*size)
    fig.savefig(name, dpi=150)
    plt.close(fig)

# Plot 1: default plot (diagonal of no effect, dashed line for the pooled effect)
d1 = mf.labbe(res, grid=True, legend=True, xlab="Log risk, control", ylab="Log risk, treated", draw=False)
save(d1, "labbe_default_Python.png")

# Plot 2: back-transform the axes to risks with transf = exp, add the 95% confidence band and the prediction band
d2 = mf.labbe(res, transf=np.exp, ci=True, pi=True, lim=(0, 1), grid=True,
              xlab="Risk, control", ylab="Risk, treated", draw=False)
save(d2, "labbe_bands_Python.png")

# Plot 3: same model for the odds ratio, with the plot swapped (flip = True)
res_or = mf.rma(measure="OR", **kw)
d3 = mf.labbe(res_or, flip=True, grid=True, xlab="Log odds, treated", ylab="Log odds, control", draw=False)
save(d3, "labbe_or_flip_Python.png")

# Plot 4: person-time outcome. Six trials of anticoagulants against placebo or control for stroke prevention
# (dat.hart1999: x1i events and t1i person-years in the treated group, x2i and t2i in the control group)
dat_ir = mf.load_dataset("dat.hart1999")
res_ir = mf.rma(measure="IRR", x1i=dat_ir["x1i"], t1i=dat_ir["t1i"], x2i=dat_ir["x2i"], t2i=dat_ir["t2i"], method="REML")
d4 = mf.labbe(res_ir, ci=True, pi=True, grid=True, xlab="Log rate, control", ylab="Log rate, treated", draw=False)
save(d4, "labbe_irr_Python.png")

# Other fit types, using the damico2009 counts: the confidence band works for a Mantel-Haenszel fit,
# the prediction band does not (there is no prediction interval for such a fit), and a Peto fit is refused
res_mh = mf.rma_mh(measure="RR", **{k: v for k, v in kw.items() if k != "method"})
d5 = mf.labbe(res_mh, ci=True, draw=False)
def attempt(fit, **args):
    try:
        mf.labbe(fit, draw=False, **args)
        return "drawn"
    except Exception as e:
        return str(e)
mh_pi = attempt(res_mh, ci=True, pi=True)
res_peto = mf.rma_peto(**{k: v for k, v in kw.items() if k != "method"})
peto = attempt(res_peto, ci=True)

# The other two person-time measures, IRD and IRSD, on the same trials (only the plotted coordinates are kept)
ird = {}
for m in ("IRD", "IRSD"):
    r = mf.rma(measure=m, x1i=dat_ir["x1i"], t1i=dat_ir["t1i"], x2i=dat_ir["x2i"], t2i=dat_ir["t2i"], method="REML")
    d = mf.labbe(r, draw=False)
    ird[m] = float(np.sum(d["x"]) + np.sum(d["y"]))
```

### Julia

```julia
# L'Abbe plot of treated against control event risks (16 trials, selective decontamination of the digestive tract)
using Metafor, CairoMakie   # CairoMakie draws the figure
using Metafor: render_trace

dat = load_dataset("dat.damico2009")   # columns: study, year, xt, nt, xc, nc, conceal, blind

# Random-effects model for the log risk ratio, fitted straight from the counts
# (the L'Abbe plot needs the counts, so we give ai, bi, ci, di rather than yi and vi)
ai, bi, ci, di = dat.xt, dat.nt .- dat.xt, dat.xc, dat.nc .- dat.xc
tables = (ai = ai, bi = bi, ci = ci, di = di)
res = rma(; measure = "RR", ai = ai, bi = bi, ci = ci, di = di, method = "REML")

# draw = false returns the plot recipe in r.trace; render_trace() draws it with CairoMakie (6 x 6 in at 150 dpi)
save(r, name) = render_trace(r.trace; file = name, size = (450, 450))

# Plot 1: default plot (diagonal of no effect, dashed line for the pooled effect)
d1 = labbe(res; tables = tables, grid = true, legend = true, xlab = "Log risk, control", ylab = "Log risk, treated", draw = false)
save(d1, "labbe_default_Julia.png")

# Plot 2: back-transform the axes to risks with transf = exp, add the 95% confidence band and the prediction band
d2 = labbe(res; tables = tables, transf = exp, ci = true, pi = true, lim = (0, 1), grid = true,
           xlab = "Risk, control", ylab = "Risk, treated", draw = false)
save(d2, "labbe_bands_Julia.png")

# Plot 3: same model for the odds ratio, with the plot swapped (flip = true)
res_or = rma(; measure = "OR", ai = ai, bi = bi, ci = ci, di = di, method = "REML")
d3 = labbe(res_or; tables = tables, flip = true, grid = true, xlab = "Log odds, treated", ylab = "Log odds, control", draw = false)
save(d3, "labbe_or_flip_Julia.png")

# Plot 4: person-time outcome. Six trials of anticoagulants against placebo or control for stroke prevention
# (dat.hart1999: x1i events and t1i person-years in the treated group, x2i and t2i in the control group)
dat_ir = load_dataset("dat.hart1999")
tables_ir = (x1i = dat_ir.x1i, t1i = dat_ir.t1i, x2i = dat_ir.x2i, t2i = dat_ir.t2i)
res_ir = rma(; measure = "IRR", x1i = dat_ir.x1i, t1i = dat_ir.t1i, x2i = dat_ir.x2i, t2i = dat_ir.t2i, method = "REML")
d4 = labbe(res_ir; tables = tables_ir, ci = true, pi = true, grid = true, xlab = "Log rate, control", ylab = "Log rate, treated", draw = false)
save(d4, "labbe_irr_Julia.png")

# Other fit types, using the damico2009 counts: the confidence band works for a Mantel-Haenszel fit,
# the prediction band does not (there is no prediction interval for such a fit), and a Peto fit is refused
res_mh = rma_mh(; measure = "RR", ai = ai, bi = bi, ci = ci, di = di)
d5 = labbe(res_mh; ci = true, draw = false)
function attempt(fit; args...)
    try
        labbe(fit; draw = false, args...)
        return "drawn"
    catch e
        return e isa ArgumentError ? e.msg : sprint(showerror, e)
    end
end
mh_pi = attempt(res_mh; ci = true, pi = true)
res_peto = rma_peto(; ai = ai, bi = bi, ci = ci, di = di)
peto = attempt(res_peto; ci = true)

# The other two person-time measures, IRD and IRSD, on the same trials (only the plotted coordinates are kept)
ird = Dict{String,Float64}()
for m in ("IRD", "IRSD")
    r = rma(; measure = m, x1i = dat_ir.x1i, t1i = dat_ir.t1i, x2i = dat_ir.x2i, t2i = dat_ir.t2i, method = "REML")
    d = labbe(r; tables = tables_ir, draw = false)
    ird[m] = sum(Float64.(d.x)) + sum(Float64.(d.y))
end
```

The snippets run on their own once the packages are installed. To run the Julia script you need an environment holding Metafor, Metadat and CairoMakie (`] add Metafor Metadat CairoMakie`), and `labbe_plot.jl` also reads the small helper `jsonlite_min.jl` that sits in this folder. In Python, drawing needs matplotlib (the call itself returns the plot recipe, `draw=False`, and `render()` draws it). In Julia, drawing needs CairoMakie, and the cell counts are passed again as `tables` because the fitted object does not keep them. The scripts `labbe_plot.R`, `labbe_plot.py` and `labbe_plot.jl` run these snippets and also write the numbers compared below to a results file; `python3 build_page.py` rebuilds this page from those files.

## Results

R metafor 5.3-4 gives a pooled log risk ratio of -0.8644 (standard error 0.1228), that is a risk ratio of 0.421, with
tau^2 = 0.1183, Q = 35.88 on 15 degrees of freedom and I^2 = 64.7%. For the odds ratio the pooled log odds ratio is -1.3001
(standard error 0.1700), tau^2 = 0.2337. In the figures the points lie below the diagonal: the treated group had a lower risk in nearly every trial. The dashed line
is the pooled effect, and the prediction band is much wider than the confidence band because the trials differ more than sampling error alone explains.

### Figures

Plot 1, default plot, log risks (x is the control group, y the treated group; the horizontal axis shows the control group because `flip` is off).

| R | Python | Julia |
|---|---|---|
| ![R default plot](labbe_default_R.png) | ![Python default plot](labbe_default_Python.png) | ![Julia default plot](labbe_default_Julia.png) |

Plot 2, risk scale (`transf = exp`) with confidence band (dark grey) and prediction band (light grey).

| R | Python | Julia |
|---|---|---|
| ![R bands plot](labbe_bands_R.png) | ![Python bands plot](labbe_bands_Python.png) | ![Julia bands plot](labbe_bands_Julia.png) |

Plot 3, log odds ratio model with `flip` (treated group on the horizontal axis).

| R | Python | Julia |
|---|---|---|
| ![R flipped plot](labbe_or_flip_R.png) | ![Python flipped plot](labbe_or_flip_Python.png) | ![Julia flipped plot](labbe_or_flip_Julia.png) |

Plot 4, person-time outcome (incidence rate ratio, six trials) with confidence band and prediction band.

| R | Python | Julia |
|---|---|---|
| ![R rate plot](labbe_irr_R.png) | ![Python rate plot](labbe_irr_Python.png) | ![Julia rate plot](labbe_irr_Julia.png) |

The three drawing systems differ in fonts, line widths and the legend frame, so the figures are not identical pixel by pixel. The coordinates behind them are compared numerically below.

### Fitted models and plotted coordinates

`labbe()` returns the coordinates and point sizes it plotted. The comparison uses their sums and a few individual values, so that a change of any point shows up.

| Log risk ratio, plots 1 and 2 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate (log scale) | -0.864355 | -0.864355 | -0.864355 | 2.2e-16 | ok |
| Standard error | 0.122768 | 0.122768 | 0.122768 | 5.1e-16 | ok |
| tau^2 | 0.118259 | 0.118259 | 0.118259 | 3.3e-16 | ok |
| Q statistic | 35.8826 | 35.8826 | 35.8826 | 2.8e-14 | ok |
| I^2 (%) | 64.7122 | 64.7122 | 64.7122 | 2.8e-14 | ok |
| Log-likelihood | -12.902 | -12.902 | -12.902 | 3.9e-14 | ok |
| Sum of the x coordinates | -16.5996 | -16.5996 | -16.5996 | 4.6e-14 | ok |
| Sum of the y coordinates | -34.4092 | -34.4092 | -34.4092 | 7.1e-15 | ok |
| x of study 1 | -0.265703 | -0.265703 | -0.265703 | 3.9e-16 | ok |
| y of study 1 | -1.49549 | -1.49549 | -1.49549 | 2.7e-15 | ok |
| x of the last study | -0.564398 | -0.564398 | -0.564398 | 3.3e-16 | ok |
| y of the last study | -1.06887 | -1.06887 | -1.06887 | 2.2e-15 | ok |
| Smallest point size | 0.5 | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 22.6009 | 22.6009 | 22.6009 | 3.6e-15 | ok |

| Log odds ratio, plot 3 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate (log scale) | -1.30012 | -1.30012 | -1.30012 | 4.2e-15 | ok |
| Standard error | 0.169987 | 0.169987 | 0.169987 | 1.7e-16 | ok |
| tau^2 | 0.23373 | 0.23373 | 0.23373 | 3.9e-16 | ok |
| Q statistic | 33.5329 | 33.5329 | 33.5329 | 5.7e-14 | ok |
| I^2 (%) | 61.8122 | 61.8122 | 61.8122 | 4.3e-14 | ok |
| Log-likelihood | -17.3845 | -17.3845 | -17.3845 | 7.1e-15 | ok |
| Sum of the x coordinates | -31.325 | -31.325 | -31.325 | 2.5e-14 | ok |
| Sum of the y coordinates | -7.29941 | -7.29941 | -7.29941 | 8.9e-16 | ok |
| x of study 1 | -1.24171 | -1.24171 | -1.24171 | 2.9e-15 | ok |
| y of study 1 | 1.18958 | 1.18958 | 1.18958 | 3.3e-15 | ok |
| x of the last study | -0.648196 | -0.648196 | -0.648196 | 2.2e-16 | ok |
| y of the last study | 0.276558 | 0.276558 | 0.276558 | 3.9e-16 | ok |
| Smallest point size | 0.5 | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 25.1455 | 25.1455 | 25.1455 | 5.0e-14 | ok |

| Plot 2 (transf = exp): coordinates returned | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the x coordinates | 6.53056 | 6.53056 | 6.53056 | 2.7e-15 | ok |
| Sum of the y coordinates | 2.65742 | 2.65742 | 2.65742 | 1.8e-15 | ok |
| x of study 1 | 0.766667 | 0.766667 | 0.766667 | 3.3e-16 | ok |
| y of study 1 | 0.224138 | 0.224138 | 0.224138 | 2.5e-16 | ok |
| x of the last study | 0.568702 | 0.568702 | 0.568702 | 1.1e-16 | ok |
| y of the last study | 0.343396 | 0.343396 | 0.343396 | 3.3e-16 | ok |
| Smallest point size | 0.5 | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 22.6009 | 22.6009 | 22.6009 | 3.6e-15 | ok |

| Log incidence rate ratio, plot 4 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate (log scale) | -1.01682 | -1.01682 | -1.01682 | 2.7e-15 | ok |
| Standard error | 0.163459 | 0.163459 | 0.163459 | 1.9e-16 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| Q statistic | 2.96246 | 2.96246 | 2.96246 | 8.9e-16 | ok |
| I^2 (%) | 0 | 0 | 0 | 0 | ok |
| Log-likelihood | -1.96679 | -1.96679 | -1.96679 | 3.3e-15 | ok |
| Sum of the x coordinates | -17.5332 | -17.5332 | -17.5332 | 1.8e-14 | ok |
| Sum of the y coordinates | -23.5641 | -23.5641 | -23.5641 | 4.6e-14 | ok |
| x of study 1 | -3.04201 | -3.04201 | -3.04201 | 2.7e-15 | ok |
| y of study 1 | -3.82622 | -3.82622 | -3.82622 | 3.6e-15 | ok |
| x of the last study | -2.09186 | -2.09186 | -2.09186 | 3.1e-15 | ok |
| y of the last study | -3.23278 | -3.23278 | -3.23278 | 2.2e-15 | ok |
| Smallest point size | 0.5 | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 9.804 | 9.804 | 9.804 | 5.3e-15 | ok |

| Other fit types | Result in all three languages |
|---|---|
| IRD fit (dat.hart1999), sum of all plotted coordinates | 0.501044 (largest difference between languages 1.1e-16) |
| IRSD fit (dat.hart1999), sum of all plotted coordinates | 2.31056 (largest difference between languages 1.3e-15) |
| `rma.mh()` fit (damico2009 counts), risk ratio, `ci = TRUE`: sum of the x coordinates | -16.5996 (largest difference between languages 4.6e-14) |
| `rma.mh()` fit, `ci = TRUE, pi = TRUE` | error: 'x' and 'y' lengths differ |
| `rma.peto()` fit, `ci = TRUE` | error: Argument 'measure' must have been set to one of the following: 'RR','OR','RD','AS','IRR','IRD','IRSD'. |

### Agreement

The largest difference between R, Python and Julia over all 54 compared quantities is 5.7e-14, below the 1e-6 tolerance.

### Notes on reading the plot

- The reference line is the line of equal risk. The dashed line is the pooled effect: for the risk ratio it is a straight line through the origin of the risk scale (slope 0.421); on the log-risk scale it is parallel to the diagonal.
- With `transf = exp` the axes show risks. The bands then fan out from the origin, which shows that the same relative effect gives a larger absolute difference at a higher control risk.
- Plot 3 is drawn on the log-odds scale, where the pooled effect is again a line parallel to the diagonal, shifted by the pooled log odds ratio. With `flip` the line lies on the other side, because the treated group is now on the horizontal axis.
- Plot 4 uses six trials, so the prediction band is based on very little information about heterogeneity (the estimated tau^2 is 0 for this model, so the two bands coincide).
- `labbe()` only works for models without moderators. Models fitted from `yi` and `vi` alone cannot be used, since the original counts are not stored.

## Not yet available

Everything exercised on this page runs in all three languages, including the person-time measures `IRR` (plot 4), `IRD` and `IRSD` (see the table of other fit types). An earlier version of this page wrongly listed them as missing in Python and Julia. The only differences found are these:

- A prediction band (`pi`) cannot be drawn for a Mantel-Haenszel fit, and a Peto fit is not accepted by `labbe()`. This is not a gap: R behaves the same way (see the table of other fit types), and the Python and Julia copies reproduce R's errors. Only the confidence band works for the Mantel-Haenszel fit.
- We did not test models with moderators, which `labbe()` does not accept.
- Julia draws through CairoMakie as an optional add-on; without it `render_trace` returns nothing.

---

Inspired by the L'Abbe plot page of the metafor project website (https://www.metafor-project.org/doku.php/plots:labbe_plot); see the original for the R version.
