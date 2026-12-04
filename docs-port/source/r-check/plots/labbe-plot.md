# Figures checked against R: The L'Abbe plot for binary outcomes

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / The L&#x27;Abbe plot for binary outcomes</p>
```

[Back to the lesson: The L'Abbe plot for binary outcomes](../../plots/labbe-plot.md)

```{raw} html
<p class="count-line" data-n="54" data-big="5.7e-14" data-bad="0"><strong>Values listed on this page: 54</strong> (Python beside R, in the tables below). Largest difference 5.7e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:labbe_plot).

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

This page uses 16 trials of selective decontamination of the digestive tract, the data set `dat.damico2009` from the metadat collection (the first three rows are shown only to illustrate the structure; the other rows are not reproduced here):

| study | year | xt | nt | xc | nc | conceal | blind |
|---|---|---|---|---|---|---|---|
| Abele-Horn | 1997 | 13 | 58 | 23 | 30 | 0 | 0 |
| Aerdts | 1991 | 1 | 28 | 29 | 60 | 1 | 0 |
| Blair | 1991 | 12 | 161 | 38 | 170 | 1 | 0 |

Here `xt` of `nt` treated patients and `xc` of `nc` control patients had the event. The person-time example loads `dat.hart1999` in the same way; its columns `x1i`, `t1i`, `x2i`, `t2i` are events and person-time in the treated and control groups. We fit a random-effects model for the
log risk ratio (REML) and a second one for the log odds ratio, then draw three figures: the default plot, a plot on the risk scale with
both bands, and an odds-ratio plot with the axes swapped. A fourth figure uses a person-time outcome (the six anticoagulant trials of `dat.hart1999`, incidence rate ratio), and a last check tries the Mantel-Haenszel and Peto fits.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Steps

1. Load `dat.damico2009` (in Python with `load_dataset`).
2. Fit the random-effects model for the log risk ratio from the counts (`ai`, `bi`, `ci`, `di`), with REML. The cell counts are needed because the plot is drawn from the original risks, not from the effect sizes.
3. Draw the default plot with the reference line, the line for the estimated effect, a grid and a legend.
4. Redraw on the risk scale (`transf = exp`) with the 95% confidence band and the prediction band, with both axes running from 0 to 1.
5. Fit the odds-ratio model and draw its plot with `flip` so that the treated group is on the horizontal axis.
6. Fit the incidence rate ratio model to `dat.hart1999` and draw it with both bands (plot 4).
7. Try `labbe()` on a Mantel-Haenszel fit and a Peto fit, and compare what each language reports.
8. Compare the fitted models and the plotted coordinates with R.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-labbe-plot-1" id="tabs-plots-labbe-plot-1-py" checked><label for="tabs-plots-labbe-plot-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-labbe-plot-1" id="tabs-plots-labbe-plot-1-r"><label for="tabs-plots-labbe-plot-1-r">R</label><div class="tabpanel p-py"><pre><code># L&#x27;Abbe plot of treated against control event risks (16 trials, selective decontamination of the digestive tract)
import numpy as np
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset(&quot;dat.damico2009&quot;)   # columns: study, year, xt, nt, xc, nc, conceal, blind

# Random-effects model for the log risk ratio, fitted straight from the counts
# (the L&#x27;Abbe plot needs the counts, so we give ai, bi, ci, di rather than yi and vi)
kw = dict(ai=dat[&quot;xt&quot;], bi=dat[&quot;nt&quot;] - dat[&quot;xt&quot;], ci=dat[&quot;xc&quot;], di=dat[&quot;nc&quot;] - dat[&quot;xc&quot;], method=&quot;REML&quot;)
res = mf.rma(measure=&quot;RR&quot;, **kw)

def save(r, name, size=(6, 6)):
    # draw=False returns the plot recipe in r[&quot;trace&quot;]; render() draws it with matplotlib
    fig, ax = render(r[&quot;trace&quot;], figsize=size)
    fig.set_size_inches(*size)
    fig.savefig(name, dpi=150)
    plt.close(fig)

# Plot 1: default plot (diagonal of no effect, dashed line for the pooled effect)
d1 = mf.labbe(res, grid=True, legend=True, xlab=&quot;Log risk, control&quot;, ylab=&quot;Log risk, treated&quot;, draw=False)
save(d1, &quot;labbe_default_Python.png&quot;)

# Plot 2: back-transform the axes to risks with transf = exp, add the 95% confidence band and the prediction band
d2 = mf.labbe(res, transf=np.exp, ci=True, pi=True, lim=(0, 1), grid=True,
              xlab=&quot;Risk, control&quot;, ylab=&quot;Risk, treated&quot;, draw=False)
save(d2, &quot;labbe_bands_Python.png&quot;)

# Plot 3: same model for the odds ratio, with the plot swapped (flip = True)
res_or = mf.rma(measure=&quot;OR&quot;, **kw)
d3 = mf.labbe(res_or, flip=True, grid=True, xlab=&quot;Log odds, treated&quot;, ylab=&quot;Log odds, control&quot;, draw=False)
save(d3, &quot;labbe_or_flip_Python.png&quot;)

# Plot 4: person-time outcome. Six trials of anticoagulants against placebo or control for stroke prevention
# (dat.hart1999: x1i events and t1i person-years in the treated group, x2i and t2i in the control group)
dat_ir = mf.load_dataset(&quot;dat.hart1999&quot;)
res_ir = mf.rma(measure=&quot;IRR&quot;, x1i=dat_ir[&quot;x1i&quot;], t1i=dat_ir[&quot;t1i&quot;], x2i=dat_ir[&quot;x2i&quot;], t2i=dat_ir[&quot;t2i&quot;], method=&quot;REML&quot;)
d4 = mf.labbe(res_ir, ci=True, pi=True, grid=True, xlab=&quot;Log rate, control&quot;, ylab=&quot;Log rate, treated&quot;, draw=False)
save(d4, &quot;labbe_irr_Python.png&quot;)

# Other fit types, using the damico2009 counts: the confidence band works for a Mantel-Haenszel fit,
# the prediction band does not (there is no prediction interval for such a fit), and a Peto fit is refused
res_mh = mf.rma_mh(measure=&quot;RR&quot;, **{k: v for k, v in kw.items() if k != &quot;method&quot;})
d5 = mf.labbe(res_mh, ci=True, draw=False)
def attempt(fit, **args):
    try:
        mf.labbe(fit, draw=False, **args)
        return &quot;drawn&quot;
    except Exception as e:
        return str(e)
mh_pi = attempt(res_mh, ci=True, pi=True)
res_peto = mf.rma_peto(**{k: v for k, v in kw.items() if k != &quot;method&quot;})
peto = attempt(res_peto, ci=True)

# The other two person-time measures, IRD and IRSD, on the same trials (only the plotted coordinates are kept)
ird = {}
for m in (&quot;IRD&quot;, &quot;IRSD&quot;):
    r = mf.rma(measure=m, x1i=dat_ir[&quot;x1i&quot;], t1i=dat_ir[&quot;t1i&quot;], x2i=dat_ir[&quot;x2i&quot;], t2i=dat_ir[&quot;t2i&quot;], method=&quot;REML&quot;)
    d = mf.labbe(r, draw=False)
    ird[m] = float(np.sum(d[&quot;x&quot;]) + np.sum(d[&quot;y&quot;]))</code></pre></div><div class="tabpanel p-r"><pre><code># L&#x27;Abbe plot of treated against control event risks (16 trials, selective decontamination of the digestive tract)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
library(metadat)

dat &lt;- dat.damico2009   # columns: study, year, xt, nt, xc, nc, conceal, blind

# Random-effects model for the log risk ratio, fitted straight from the counts
# (the L&#x27;Abbe plot needs the counts, so we give ai, bi, ci, di rather than yi and vi)
res &lt;- rma(measure = &quot;RR&quot;, ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat, method = &quot;REML&quot;)

# Plot 1: default plot (diagonal of no effect, dashed line for the pooled effect)
png(&quot;labbe_default_R.png&quot;, width = 6, height = 6, units = &quot;in&quot;, res = 150)
d1 &lt;- labbe(res, grid = TRUE, legend = TRUE, xlab = &quot;Log risk, control&quot;, ylab = &quot;Log risk, treated&quot;)
dev.off()

# Plot 2: back-transform the axes to risks with transf = exp, add the 95% confidence band and the prediction band
png(&quot;labbe_bands_R.png&quot;, width = 6, height = 6, units = &quot;in&quot;, res = 150)
d2 &lt;- labbe(res, transf = exp, ci = TRUE, pi = TRUE, lim = c(0, 1), grid = TRUE,
            xlab = &quot;Risk, control&quot;, ylab = &quot;Risk, treated&quot;)
dev.off()

# Plot 3: same model for the odds ratio, with the plot swapped (control on the vertical axis, flip = TRUE)
res_or &lt;- rma(measure = &quot;OR&quot;, ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat, method = &quot;REML&quot;)
png(&quot;labbe_or_flip_R.png&quot;, width = 6, height = 6, units = &quot;in&quot;, res = 150)
d3 &lt;- labbe(res_or, flip = TRUE, grid = TRUE, xlab = &quot;Log odds, treated&quot;, ylab = &quot;Log odds, control&quot;)
dev.off()

# Plot 4: person-time outcome. Six trials of anticoagulants against placebo or control for stroke prevention
# (dat.hart1999: x1i events and t1i person-years in the treated group, x2i and t2i in the control group)
dat_ir &lt;- dat.hart1999
res_ir &lt;- rma(measure = &quot;IRR&quot;, x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat_ir, method = &quot;REML&quot;)
png(&quot;labbe_irr_R.png&quot;, width = 6, height = 6, units = &quot;in&quot;, res = 150)
d4 &lt;- labbe(res_ir, ci = TRUE, pi = TRUE, grid = TRUE, xlab = &quot;Log rate, control&quot;, ylab = &quot;Log rate, treated&quot;)
dev.off()

# Other fit types, using the damico2009 counts: the confidence band works for a Mantel-Haenszel fit,
# the prediction band does not (there is no prediction interval for such a fit), and a Peto fit is refused
res_mh &lt;- rma.mh(measure = &quot;RR&quot;, ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat)
png(&quot;labbe_tmp_R.png&quot;)
d5 &lt;- labbe(res_mh, ci = TRUE)
dev.off(); unlink(&quot;labbe_tmp_R.png&quot;)
mh_pi &lt;- tryCatch({ png(&quot;labbe_tmp_R.png&quot;); labbe(res_mh, ci = TRUE, pi = TRUE); &quot;drawn&quot; },
                  error = function(e) conditionMessage(e), finally = { dev.off(); unlink(&quot;labbe_tmp_R.png&quot;) })
res_peto &lt;- rma.peto(ai = xt, bi = nt - xt, ci = xc, di = nc - xc, data = dat)
peto &lt;- tryCatch({ png(&quot;labbe_tmp_R.png&quot;); labbe(res_peto, ci = TRUE); &quot;drawn&quot; },
                 error = function(e) conditionMessage(e), finally = { dev.off(); unlink(&quot;labbe_tmp_R.png&quot;) })

# The other two person-time measures, IRD and IRSD, on the same trials (only the plotted coordinates are kept)
ird &lt;- sapply(c(&quot;IRD&quot;, &quot;IRSD&quot;), function(m) {
  r &lt;- rma(measure = m, x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat_ir, method = &quot;REML&quot;)
  png(&quot;labbe_tmp_R.png&quot;); d &lt;- labbe(r); dev.off(); unlink(&quot;labbe_tmp_R.png&quot;); sum(d$x) + sum(d$y) })</code></pre></div></div>
```

The snippets run on their own from a clone of the repository (see Getting started). In Python, drawing needs matplotlib (the call itself returns the plot recipe, `draw=False`, and `render()` draws it). The scripts `labbe_plot.R` and `labbe_plot.py` run these snippets and also write the numbers compared below to a results file; `python3 build_page.py` rebuilds this page from those files.

## Results

R <code>metafor</code> 5.3-4 gives a pooled log risk ratio of -0.8644 (standard error 0.1228), that is a risk ratio of 0.421, with
tau^2 = 0.1183, Q = 35.88 on 15 degrees of freedom and I^2 = 64.7%. For the odds ratio the pooled log odds ratio is -1.3001
(standard error 0.1700), tau^2 = 0.2337. In the figures the points lie below the diagonal: the treated group had a lower risk in nearly every trial. The dashed line
is the pooled effect, and the prediction band is much wider than the confidence band because the trials differ more than sampling error alone explains.

### Figures

Plot 1, default plot, log risks (x is the control group, y the treated group; the horizontal axis shows the control group because `flip` is off).

| Python | R |
|---|---|
| ![Python default plot](../../plots/labbe-plot_files/labbe_default_Python.png) | ![R default plot](../../plots/labbe-plot_files/labbe_default_R.png) |

Plot 2, risk scale (`transf = exp`) with confidence band (dark grey) and prediction band (light grey).

| Python | R |
|---|---|
| ![Python bands plot](../../plots/labbe-plot_files/labbe_bands_Python.png) | ![R bands plot](../../plots/labbe-plot_files/labbe_bands_R.png) |

Plot 3, log odds ratio model with `flip` (treated group on the horizontal axis).

| Python | R |
|---|---|
| ![Python flipped plot](../../plots/labbe-plot_files/labbe_or_flip_Python.png) | ![R flipped plot](../../plots/labbe-plot_files/labbe_or_flip_R.png) |

Plot 4, person-time outcome (incidence rate ratio, six trials) with confidence band and prediction band.

| Python | R |
|---|---|
| ![Python rate plot](../../plots/labbe-plot_files/labbe_irr_Python.png) | ![R rate plot](../../plots/labbe-plot_files/labbe_irr_R.png) |

The three drawing systems differ in fonts, line widths and the legend frame, so the figures are not identical pixel by pixel. The coordinates behind them are compared numerically below.

### Fitted models and plotted coordinates

`labbe()` returns the coordinates and point sizes it plotted. The comparison uses their sums and a few individual values, so that a change of any point shows up.

| Log risk ratio, plots 1 and 2 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate (log scale) | -0.864355 | -0.864355 | 2.2e-16 | ok |
| Standard error | 0.122768 | 0.122768 | 5.1e-16 | ok |
| tau^2 | 0.118259 | 0.118259 | 3.1e-16 | ok |
| Q statistic | 35.8826 | 35.8826 | 2.8e-14 | ok |
| I^2 (%) | 64.7122 | 64.7122 | 2.8e-14 | ok |
| Log-likelihood | -12.902 | -12.902 | 3.9e-14 | ok |
| Sum of the x coordinates | -16.5996 | -16.5996 | 4.6e-14 | ok |
| Sum of the y coordinates | -34.4092 | -34.4092 | 0 | ok |
| x of study 1 | -0.265703 | -0.265703 | 3.9e-16 | ok |
| y of study 1 | -1.49549 | -1.49549 | 2.7e-15 | ok |
| x of the last study | -0.564398 | -0.564398 | 3.3e-16 | ok |
| y of the last study | -1.06887 | -1.06887 | 2.2e-15 | ok |
| Smallest point size | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 22.6009 | 22.6009 | 0 | ok |

| Log odds ratio, plot 3 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate (log scale) | -1.30012 | -1.30012 | 4.2e-15 | ok |
| Standard error | 0.169987 | 0.169987 | 1.7e-16 | ok |
| tau^2 | 0.23373 | 0.23373 | 3.9e-16 | ok |
| Q statistic | 33.5329 | 33.5329 | 5.7e-14 | ok |
| I^2 (%) | 61.8122 | 61.8122 | 4.3e-14 | ok |
| Log-likelihood | -17.3845 | -17.3845 | 7.1e-15 | ok |
| Sum of the x coordinates | -31.325 | -31.325 | 2.1e-14 | ok |
| Sum of the y coordinates | -7.29941 | -7.29941 | 8.9e-16 | ok |
| x of study 1 | -1.24171 | -1.24171 | 2.9e-15 | ok |
| y of study 1 | 1.18958 | 1.18958 | 3.3e-15 | ok |
| x of the last study | -0.648196 | -0.648196 | 2.2e-16 | ok |
| y of the last study | 0.276558 | 0.276558 | 3.9e-16 | ok |
| Smallest point size | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 25.1455 | 25.1455 | 4.6e-14 | ok |

| Plot 2 (transf = exp): coordinates returned | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the x coordinates | 6.53056 | 6.53056 | 8.9e-16 | ok |
| Sum of the y coordinates | 2.65742 | 2.65742 | 1.8e-15 | ok |
| x of study 1 | 0.766667 | 0.766667 | 3.3e-16 | ok |
| y of study 1 | 0.224138 | 0.224138 | 2.5e-16 | ok |
| x of the last study | 0.568702 | 0.568702 | 1.1e-16 | ok |
| y of the last study | 0.343396 | 0.343396 | 3.3e-16 | ok |
| Smallest point size | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 22.6009 | 22.6009 | 0 | ok |

| Log incidence rate ratio, plot 4 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate (log scale) | -1.01682 | -1.01682 | 2.7e-15 | ok |
| Standard error | 0.163459 | 0.163459 | 1.9e-16 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| Q statistic | 2.96246 | 2.96246 | 8.9e-16 | ok |
| I^2 (%) | 0 | 0 | 0 | ok |
| Log-likelihood | -1.96679 | -1.96679 | 3.1e-15 | ok |
| Sum of the x coordinates | -17.5332 | -17.5332 | 1.8e-14 | ok |
| Sum of the y coordinates | -23.5641 | -23.5641 | 4.6e-14 | ok |
| x of study 1 | -3.04201 | -3.04201 | 2.7e-15 | ok |
| y of study 1 | -3.82622 | -3.82622 | 3.6e-15 | ok |
| x of the last study | -2.09186 | -2.09186 | 3.1e-15 | ok |
| y of the last study | -3.23278 | -3.23278 | 2.2e-15 | ok |
| Smallest point size | 0.5 | 0.5 | 0 | ok |
| Largest point size | 3.5 | 3.5 | 0 | ok |
| Sum of the point sizes | 9.804 | 9.804 | 5.3e-15 | ok |

| Other fit types | Result in R and Python |
|---|---|
| IRD fit (dat.hart1999), sum of all plotted coordinates | 0.501044 (largest difference between languages 1.1e-16) |
| IRSD fit (dat.hart1999), sum of all plotted coordinates | 2.31056 (largest difference between languages 1.3e-15) |
| `rma.mh()` fit (damico2009 counts), risk ratio, `ci = TRUE`: sum of the x coordinates | -16.5996 (largest difference between languages 4.6e-14) |
| `rma.mh()` fit, `ci = TRUE, pi = TRUE` | error: 'x' and 'y' lengths differ |
| `rma.peto()` fit, `ci = TRUE` | error: Argument 'measure' must have been set to one of the following: 'RR','OR','RD','AS','IRR','IRD','IRSD'. |

### Agreement

The largest difference between R and Python over all 54 compared quantities is 5.7e-14, below the 1e-6 tolerance.

### Notes on reading the plot

- The reference line is the line of equal risk. The dashed line is the pooled effect: for the risk ratio it is a straight line through the origin of the risk scale (slope 0.421); on the log-risk scale it is parallel to the diagonal.
- With `transf = exp` the axes show risks. The bands then fan out from the origin, which shows that the same relative effect gives a larger absolute difference at a higher control risk.
- Plot 3 is drawn on the log-odds scale, where the pooled effect is again a line parallel to the diagonal, shifted by the pooled log odds ratio. With `flip` the line lies on the other side, because the treated group is now on the horizontal axis.
- Plot 4 uses six trials, so the prediction band is based on very little information about heterogeneity (the estimated tau^2 is 0 for this model, so the two bands coincide).
- `labbe()` only works for models without moderators. Models fitted from `yi` and `vi` alone cannot be used, since the original counts are not stored.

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

