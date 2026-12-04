# The L'Abbe plot for binary outcomes

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / The L&#x27;Abbe plot for binary outcomes</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:labbe_plot).

Checked against R <code>metafor</code> 5.3-4: 54 values, largest difference 5.7e-14. [Details](../r-check/plots/labbe-plot.md)

*Related page on the same subject:* [labbe](labbe.md), the short page with the Python and R figures side by side.


## Description

A L'Abbe plot compares, study by study, the outcome in the two arms of a trial with a binary (or event-rate) outcome. Every
study contributes one point: the control-arm value is its horizontal position and the treated-arm value its vertical position
(`flip` reverses this). The values are risks, or a transformation of them such as log risks, log odds or log rates. A study without
any difference between the arms falls on the 45-degree line. When the vertical axis is the treated arm and the event is harmful,
a point under that line means the treated arm fared better in that study. Larger symbols mark more precise studies. Reading the
cloud of points tells you how heterogeneous the studies are and whether the benefit depends on the baseline risk.

In <code>metafor</code>, `labbe()` takes a fitted model and needs the original counts, so the model must be fitted from the counts of each study
(`ai`, `bi`, `ci`, `di`, or the event counts and person-times `x1i`, `t1i`, `x2i`, `t2i`), not from effect sizes. The summary effect
is drawn as a dashed line. `ci` adds a confidence band around that line and `pi` a prediction band, `transf` back-transforms the axes
(for example log risks to risks), `lim` fixes the axis range and `flip` swaps the roles of the axes.

## Code

1. Load `dat.damico2009` (in Python with `load_dataset`).
2. Fit the random-effects model for the log risk ratio from the counts (`ai`, `bi`, `ci`, `di`), with REML. The cell counts are needed because the plot is drawn from the original risks, not from the effect sizes.
3. Draw the default plot with the reference line, the line for the estimated effect, a grid and a legend.
4. Redraw on the risk scale (`transf = exp`) with the 95% confidence band and the prediction band, with both axes running from 0 to 1.
5. Fit the odds-ratio model and draw its plot with `flip` so that the treated group is on the horizontal axis.
6. Fit the incidence rate ratio model to `dat.hart1999` and draw it with both bands (plot 4).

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

The snippets run on their own from a clone of the repository (see Getting started). In Python, drawing needs matplotlib (the call itself returns the plot recipe, `draw=False`, and `render()` draws it).

## Results

For the odds ratio the pooled log odds ratio is -1.3001 (standard error 0.1700), tau^2 = 0.2337. In the figures the points lie below the diagonal: the treated group had a lower risk in nearly every trial. The dashed line is the pooled effect, and the prediction band is much wider than the confidence band because the trials differ more than sampling error alone explains.

### Figures

Plot 1, default plot, log risks (x is the control group, y the treated group; the horizontal axis shows the control group because `flip` is off).

Plot 2, risk scale (`transf = exp`) with confidence band (dark grey) and prediction band (light grey).

Plot 3, log odds ratio model with `flip` (treated group on the horizontal axis).

Plot 4, person-time outcome (incidence rate ratio, six trials) with confidence band and prediction band.

The three drawing systems differ in fonts, line widths and the legend frame, so the figures are not identical pixel by pixel. The coordinates behind them are compared numerically below.

### Fitted models and plotted coordinates

`labbe()` returns the coordinates and point sizes it plotted. The comparison uses their sums and a few individual values, so that a change of any point shows up.

| Log risk ratio, plots 1 and 2 | Python |
|---|---|
| Pooled estimate (log scale) | -0.864355 |
| Standard error | 0.122768 |
| tau^2 | 0.118259 |
| Q statistic | 35.8826 |
| I^2 (%) | 64.7122 |
| Log-likelihood | -12.902 |
| Sum of the x coordinates | -16.5996 |
| Sum of the y coordinates | -34.4092 |
| x of study 1 | -0.265703 |
| y of study 1 | -1.49549 |
| x of the last study | -0.564398 |
| y of the last study | -1.06887 |
| Smallest point size | 0.5 |
| Largest point size | 3.5 |
| Sum of the point sizes | 22.6009 |

| Log odds ratio, plot 3 | Python |
|---|---|
| Pooled estimate (log scale) | -1.30012 |
| Standard error | 0.169987 |
| tau^2 | 0.23373 |
| Q statistic | 33.5329 |
| I^2 (%) | 61.8122 |
| Log-likelihood | -17.3845 |
| Sum of the x coordinates | -31.325 |
| Sum of the y coordinates | -7.29941 |
| x of study 1 | -1.24171 |
| y of study 1 | 1.18958 |
| x of the last study | -0.648196 |
| y of the last study | 0.276558 |
| Smallest point size | 0.5 |
| Largest point size | 3.5 |
| Sum of the point sizes | 25.1455 |

| Plot 2 (transf = exp): coordinates returned | Python |
|---|---|
| Sum of the x coordinates | 6.53056 |
| Sum of the y coordinates | 2.65742 |
| x of study 1 | 0.766667 |
| y of study 1 | 0.224138 |
| x of the last study | 0.568702 |
| y of the last study | 0.343396 |
| Smallest point size | 0.5 |
| Largest point size | 3.5 |
| Sum of the point sizes | 22.6009 |

| Log incidence rate ratio, plot 4 | Python |
|---|---|
| Pooled estimate (log scale) | -1.01682 |
| Standard error | 0.163459 |
| tau^2 | 0 |
| Q statistic | 2.96246 |
| I^2 (%) | 0 |
| Log-likelihood | -1.96679 |
| Sum of the x coordinates | -17.5332 |
| Sum of the y coordinates | -23.5641 |
| x of study 1 | -3.04201 |
| y of study 1 | -3.82622 |
| x of the last study | -2.09186 |
| y of the last study | -3.23278 |
| Smallest point size | 0.5 |
| Largest point size | 3.5 |
| Sum of the point sizes | 9.804 |

| Other fit types | Result in R and Python |
|---|---|
| IRD fit (dat.hart1999), sum of all plotted coordinates | 0.501044 (largest difference between languages 1.1e-16) |
| IRSD fit (dat.hart1999), sum of all plotted coordinates | 2.31056 (largest difference between languages 1.3e-15) |
| `rma.mh()` fit (damico2009 counts), risk ratio, `ci = TRUE`: sum of the x coordinates | -16.5996 (largest difference between languages 4.6e-14) |
| `rma.mh()` fit, `ci = TRUE, pi = TRUE` | error: 'x' and 'y' lengths differ |
| `rma.peto()` fit, `ci = TRUE` | error: Argument 'measure' must have been set to one of the following: 'RR','OR','RD','AS','IRR','IRD','IRSD'. |

### Notes on reading the plot

- The reference line is the line of equal risk. The dashed line is the pooled effect: for the risk ratio it is a straight line through the origin of the risk scale (slope 0.421); on the log-risk scale it is parallel to the diagonal.
- With `transf = exp` the axes show risks. The bands then fan out from the origin, which shows that the same relative effect gives a larger absolute difference at a higher control risk.
- Plot 3 is drawn on the log-odds scale, where the pooled effect is again a line parallel to the diagonal, shifted by the pooled log odds ratio. With `flip` the line lies on the other side, because the treated group is now on the horizontal axis.
- Plot 4 uses six trials, so the prediction band is based on very little information about heterogeneity (the estimated tau^2 is 0 for this model, so the two bands coincide).
- `labbe()` only works for models without moderators. Models fitted from `yi` and `vi` alone cannot be used, since the original counts are not stored.

## How to read this

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:labbe_plot).

## Not yet available

Everything exercised on this page runs in both languages, including the person-time measures `IRR` (plot 4), `IRD` and `IRSD` (see the table of other fit types). An earlier version of this page wrongly listed them as missing in Python. The only differences found are these:

- A prediction band (`pi`) cannot be drawn for a Mantel-Haenszel fit, and a Peto fit is not accepted by `labbe()`. This is not a gap: R does not draw them either (see the table of other fit types), and the Python copy raises an error in the same cases. Only the confidence band works for the Mantel-Haenszel fit.
- We did not test models with moderators, which `labbe()` does not accept.

---

Inspired by the L'Abbe plot page of the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/plots:labbe_plot); see the original for the R version.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```