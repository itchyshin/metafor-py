# Forest plot in the style of a journal figure

## Description

Journals ask for different things in a forest plot: counts of events for each arm, the effect size with its confidence interval, the weight of each trial, a label for each side
of the no-effect line, and a line with heterogeneity statistics under the pooled estimate. `forest()` draws the basic layout, and the rest can be added with `text()`
and the other low-level drawing calls. This page builds such a figure step by step on a small set of invented data, so that the layout can be reused for real data.

The invented data are eight small two-arm trials of a made-up treatment, with the number of events and the group size in each arm. The effect size is the risk difference (events per person in the treatment
arm minus events per person in the control arm), pooled with a DerSimonian-Laird random-effects model. A negative risk difference means fewer events with treatment. The page runs in R metafor 5.3-4,
metafor for Python and metafor for Julia. The data are typed into each script, so nothing needs to be downloaded.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Type in the counts and compute the risk difference and its sampling variance for each trial with `escalc`.
2. Fit the DerSimonian-Laird random-effects model with `rma`.
3. Draw the forest plot with `forest`: study labels, two count columns (`ilab`), the risk difference with its interval, and the weights (`showweights`). Set the axis range (`alim`) wide enough that no interval ends in an arrow.
4. Add the text that `forest` does not draw: direction hints under the axis and two lines of statistics (between-trial variation, pooled effect), with p values formatted by `fmtp`.
5. Draw a second figure in which the prediction interval is shown as a distribution, using a predictive distribution that we supply (`preddist`) and a drawing range (`predlim`), and check whether the `fonts` argument is accepted.
6. Compare the numbers behind the figures across the three languages.

### R

```r
# Forest plot laid out like a journal figure: count columns, risk difference with 95% CI, weights, direction hints, statistics lines
library(metafor)

# Invented data: eight small trials of a made-up treatment (events and group sizes in each arm)
dat <- data.frame(
  trial = paste("Trial", LETTERS[1:8]),
  year  = c(2011, 2013, 2014, 2015, 2016, 2018, 2019, 2020),
  ai  = c(12,  8, 30,  9, 18, 22,  6, 14), n1i = c(120,  60, 310, 45, 150, 260,  80, 200),
  ci  = c(21, 11, 41,  4, 29, 24, 21, 15), n2i = c(118,  62, 305, 44, 152, 255,  79, 198))

# Risk difference (treatment minus control) and its sampling variance, one per trial
dat <- escalc(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = paste0(trial, ", ", year))

# DerSimonian-Laird random-effects model
res <- rma(yi, vi, data = dat, method = "DL")

k <- nrow(dat)
png("forest_bmj_R.png", width = 9, height = 5.5, units = "in", res = 150)
forest(res, xlim = c(-1.4, 1.0), alim = c(-0.4, 0.3), at = seq(-0.4, 0.3, 0.1), ylim = c(-4.5, k + 3),
       ilab = cbind(paste0(dat$ai, "/", dat$n1i), paste0(dat$ci, "/", dat$n2i)), ilab.xpos = c(-1.02, -0.77),
       ilab.lab = c("Treated", "Control"), header = c("Trial", "Risk difference [95% CI]"),
       showweights = TRUE, mlab = "Pooled (DL)", xlab = "", cex = 0.85, pch = 15, refline = 0, digits = c(2, 1))
# Direction hints under the axis: negative values mean fewer events with treatment
text(c(-0.05, 0.05), -3.4, c("fewer events with treatment", "fewer events with control"), pos = c(2, 4), cex = 0.8)
# Two short lines of statistics, written in one call; p values go through fmtp()
stat_lines <- c(
  sprintf("Between-trial variation: Q(%d) = %.2f, p = %s, I2 = %.0f%%, tau2 = %.4f", res$k - 1, res$QE, fmtp(res$QEp, digits = 3), res$I2, res$tau2),
  sprintf("Pooled effect: z = %.2f, p = %s", res$zval, fmtp(res$pval, digits = 3)))
text(rep(-1.4, 2), c(-1.9, -2.5), stat_lines, pos = 4, cex = 0.8)
dev.off()
fmtp(res$pval, digits = 3)
```

### Python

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

### Julia

```julia
# Forest plot laid out like a journal figure: count columns, risk difference with 95% CI, weights, direction hints, statistics lines
using Metafor
using DataFrames: DataFrame
using Metafor: render_trace, forest_trace, text!

# Invented data: eight small trials of a made-up treatment (events and group sizes in each arm)
dat = DataFrame(trial = ["Trial " * c for c in "ABCDEFGH"],
    year = [2011, 2013, 2014, 2015, 2016, 2018, 2019, 2020],
    ai  = [12, 8, 30, 9, 18, 22, 6, 14], n1i = [120, 60, 310, 45, 150, 260, 80, 200],
    ci  = [21, 11, 41, 4, 29, 24, 21, 15], n2i = [118, 62, 305, 44, 152, 255, 79, 198])
slab = string.(dat.trial, ", ", dat.year)

# Risk difference (treatment minus control) and its sampling variance, one per trial
dat = escalc("RD"; ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, data = dat)

# DerSimonian-Laird random-effects model
res = rma(dat.yi, dat.vi; method = "DL", slab = slab)

k = length(dat.yi)
r = forest_trace(res; xlim = [-1.4, 1.0], alim = [-0.4, 0.3], at = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], ylim = [-4.5, k + 3],
                 ilab = hcat(string.(dat.ai, "/", dat.n1i), string.(dat.ci, "/", dat.n2i)),
                 ilab_xpos = [-1.02, -0.77], ilab_lab = ["Treated", "Control"], header = ["Trial", "Risk difference [95% CI]"],
                 showweights = true, mlab = "Pooled (DL)", xlab = "", cex = 0.85, pch = 15, refline = 0, digits = [2, 1])
rec = r.rec   # the recorder that holds the forest plot; later calls add to it
# Direction hints under the axis: negative values mean fewer events with treatment
text!(rec, [-0.05, 0.05], [-3.4, -3.4], ["fewer events with treatment", "fewer events with control"]; pos = [2, 4], cex = 0.8)
# Two short lines of statistics, written in one call; p values go through fmtp()
stat_lines = ["Between-trial variation: Q($(res.k - 1)) = $(round(res.QE, digits = 2)), p = $(fmtp(res.QEp, digits = 3)[1]), I2 = $(round(Int, res.I2))%, tau2 = $(round(res.tau2, digits = 4))",
              "Pooled effect: z = $(round(res.zval[1], digits = 2)), p = $(fmtp(res.pval[1], digits = 3)[1])"]
text!(rec, [-1.4, -1.4], [-1.9, -2.5], stat_lines; pos = 4, cex = 0.8)
render_trace(rec.calls; file = "forest_bmj_Julia.png", size = (900, 550))   # Makie writes 2 px per unit
```

The second figure reuses `dat` and `res` from the code above:

### R (second figure)

```r
# Second figure: the prediction interval drawn as a distribution, from a custom predictive distribution; uses dat and res from above
# Custom predictive distribution: evenly spaced quantiles of a logistic distribution whose
# mean and standard deviation match the model's prediction distribution (tau2 + se^2)
p <- ppoints(2000)
draws <- as.numeric(res$beta) + sqrt(3) / pi * sqrt(res$tau2 + res$se^2) * log(p / (1 - p))
png("forest_bmj_dist_R.png", width = 9, height = 5.5, units = "in", res = 150)
forest(res, addpred = TRUE, predstyle = "dist", preddist = draws, predlim = c(-0.3, 0.2),
       xlim = c(-0.7, 0.5), alim = c(-0.4, 0.3), at = seq(-0.4, 0.3, 0.1), header = TRUE, mlab = "Pooled (DL)",
       xlab = "Risk difference", cex = 0.85, digits = 2)
dev.off()
pr <- predict(res)
# Does forest() take the fonts argument? (R: yes)
pdf(NULL)   # draw on a throwaway device
fonts_status <- tryCatch({ forest(res, fonts = c("serif", "sans")); "accepted" }, error = function(e) paste("error:", conditionMessage(e)))
invisible(dev.off())
cat("fonts:", fonts_status, "\n")
```

### Python (second figure)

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

### Julia (second figure)

```julia
# Second figure: the prediction interval drawn as a distribution, from a custom predictive distribution; uses dat and res from above
# Custom predictive distribution: evenly spaced quantiles of a logistic distribution whose
# mean and standard deviation match the model's prediction distribution (tau2 + se^2)
p = ((1:2000) .- 0.5) ./ 2000   # same as R's ppoints(2000)
draws = res.beta[1] .+ sqrt(3) / pi * sqrt(res.tau2 + res.se[1]^2) .* log.(p ./ (1 .- p))
r2 = forest_trace(res; addpred = true, predstyle = "dist", preddist = draws, predlim = [-0.3, 0.2],
                  xlim = [-0.7, 0.5], alim = [-0.4, 0.3], at = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], header = true, mlab = "Pooled (DL)",
                  xlab = "Risk difference", cex = 0.85, digits = 2)
render_trace(r2.rec.calls; file = "forest_bmj_dist_Julia.png", size = (900, 550))
pr = predict(res)
# Does forest_trace() take the fonts argument?
fonts_status = try
    forest_trace(res; fonts = "serif"); "accepted"
catch e
    "error: " * first(split(sprint(showerror, e), '\n'))
end
println("fonts: ", fonts_status)
```

The first three snippets run on their own once the packages are installed; the second-figure snippets continue from them. In Python, `textstyle.py` (in this folder) is a small helper that makes the headers bold and sets the size of the tick labels; the renderer does
not do that by itself. The scripts that produced the saved results (`bmj.R`, `bmj.py`, `bmj.jl`) run these snippets and additionally write the numbers to a results file.

## Results

### The three figures

R:

![Forest plot in journal style, drawn in R](forest_bmj_R.png)

Python:

![Forest plot in journal style, drawn in Python](forest_bmj_Python.png)

Julia:

![Forest plot in journal style, drawn in Julia](forest_bmj_Julia.png)

The second figure, with the prediction interval drawn as a distribution (from `preddist`, limited to -0.3 to 0.2 by `predlim`):

R:

![Prediction interval as a distribution, drawn in R](forest_bmj_dist_R.png)

Python:

![Prediction interval as a distribution, drawn in Python](forest_bmj_dist_Python.png)

Julia:

![Prediction interval as a distribution, drawn in Julia](forest_bmj_dist_Julia.png)

### Numbers behind the figure

| Effect sizes (risk difference) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of trials | 8 | 8 | 8 | 0 | ok |
| Sum of the risk differences | -0.327485 | -0.327485 | -0.327485 | 1.1e-16 | ok |
| Sum of the sampling variances | 0.0187356 | 0.0187356 | 0.0187356 | 2.1e-17 | ok |
| Trial A: risk difference | -0.0779661 | -0.0779661 | -0.0779661 | 4.2e-17 | ok |
| Trial A: sampling variance | 0.00198978 | 0.00198978 | 0.00198978 | 4.8e-18 | ok |
| Trial H: risk difference | -0.00575758 | -0.00575758 | -0.00575758 | 2.6e-18 | ok |
| Trial H: sampling variance | 0.000679128 | 0.000679128 | 0.000679128 | 1.1e-19 | ok |

| Random-effects model (DerSimonian-Laird) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled risk difference | -0.0400059 | -0.0400059 | -0.0400059 | 2.8e-17 | ok |
| Standard error | 0.0201836 | 0.0201836 | 0.0201836 | 5.2e-17 | ok |
| z value | -1.9821 | -1.9821 | -1.9821 | 4.7e-15 | ok |
| p value | 0.0474676 | 0.0474676 | 0.0474676 | 1.6e-16 | ok |
| CI lower | -0.079565 | -0.079565 | -0.079565 | 1.5e-16 | ok |
| CI upper | -0.000446861 | -0.000446861 | -0.000446861 | 9.0e-17 | ok |
| tau^2 | 0.00156319 | 0.00156319 | 0.00156319 | 2.2e-19 | ok |
| I^2 (percent) | 53.4941 | 53.4941 | 53.4941 | 2.1e-14 | ok |
| H^2 | 2.15026 | 2.15026 | 2.15026 | 0 | ok |
| Q statistic (7 df) | 15.0518 | 15.0518 | 15.0518 | 0 | ok |
| p value of the Q test | 0.0353405 | 0.0353405 | 0.0353405 | 3.5e-17 | ok |
| Weight of Trial A (percent) | 11.4658 | 11.4658 | 11.4658 | 4.1e-14 | ok |
| Weight of Trial B (percent) | 6.97202 | 6.97202 | 6.97202 | 1.8e-15 | ok |
| Weight of Trial C (percent) | 18.2955 | 18.2955 | 18.2955 | 3.2e-14 | ok |
| Weight of Trial D (percent) | 5.82213 | 5.82213 | 5.82213 | 2.7e-15 | ok |
| Weight of Trial E (percent) | 12.409 | 12.409 | 12.409 | 3.0e-14 | ok |
| Weight of Trial F (percent) | 18.5555 | 18.5555 | 18.5555 | 1.1e-14 | ok |
| Weight of Trial G (percent) | 8.31249 | 8.31249 | 8.31249 | 1.8e-15 | ok |
| Weight of Trial H (percent) | 18.1676 | 18.1676 | 18.1676 | 4.6e-14 | ok |
| Sum of the weights | 100 | 100 | 100 | 0 | ok |
| Prediction interval lower limit | -0.127011 | -0.127011 | -0.127011 | 7.2e-16 | ok |
| Prediction interval upper limit | 0.046999 | 0.046999 | 0.046999 | 1.8e-16 | ok |

The p values written on the figure by `fmtp` are the same text in all three languages: yes (pooled-effect test "0.047", Q test "0.035").

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 29 quantities. Nothing on this page is random (the data are typed in and the custom predictive distribution is a fixed set of quantiles), so a re-run gives the same numbers; we re-ran all three languages from scratch to confirm that. The largest absolute difference from R in any of them is 4.6e-14;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder
and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The figures were compared by eye: the layout, the numbers in the columns and the text lines are the same;
fonts, line weights and the spacing around the axis differ a little. In the second figure the shaded density and the interval printed beside it agree in the three languages; only the header text of the right-hand column differs (R prints "Risk Difference [95% CI]", Python and Julia print "Estimate [95% CI]").

## How to read it

- **Effect.** The pooled risk difference is -0.040 (95% interval -0.080 to -0.000), about 4 fewer events per 100 people with treatment; the interval only just excludes zero (p = 0.047), so this is a weak result.
- **Heterogeneity.** Q = 15.05 on 7 degrees of freedom (p = 0.035) and I^2 = 53 percent. Trial D leans the other way and Trial G is far to the left, which is why the random-effects interval is wider than a fixed-effect one would be.
  With only eight small trials, the estimate of tau^2 (0.0016) is itself uncertain.
- **Weights.** With random effects the weights are closer to equal than the sample sizes are. The three heaviest trials are Trial C (18.3 percent), Trial F (18.6 percent), Trial H (18.2 percent), each with a bit under a fifth of the total; the lightest, Trial D, has 5.8 percent.
- **Axis range.** `alim` limits the part of the axis that is drawn. When an interval reaches beyond it, `forest` ends the line with an arrow. We set `alim` to -0.4 to 0.3 so that every interval is shown in full.
  When the outcome is a ratio, plot on the log scale and use `atransf = exp`, as in a standard forest plot.
- **The favours labels** are ordinary text placed in plot coordinates (x = -0.05 and 0.05 on the risk-difference scale), not part of the axis. They do not move when you change the axis range, so move them too.
- **Square symbols.** `pch = 15` draws squares sized by weight, as many journals expect.

## Not yet available

- **Fonts.** What we measured: in R, `forest(res, fonts = c("serif", "sans"))` is accepted. In Python, `forest(..., fonts="serif")` is accepted, drawing unchanged (no error, but the argument has no effect). In Julia, `forest_trace(res; fonts = "serif")` fails with a `MethodError` (the argument does not exist). So only R can set fonts for parts of the plot. The Python figure above uses a small helper for bold headers; the Julia figure draws bold headers by itself.
- **Prediction-interval display.** `predstyle = "dist"`, `predlim` and `preddist` all ran in Python and in Julia (second figure above) and give the same interval as R (-0.1270 to 0.0470). We did not test `predlim` together with a transformation of the axis (`transf`), because risk differences are not transformed; check that combination on your own data before relying on it outside R.
- **Typography.** The shape of arrow heads, the fonts and the exact spacing differ between R, Python and Julia figures, because the Python and Julia figures are drawn by replaying R's drawing instructions with matplotlib and CairoMakie.

## Credit

Inspired by the "Forest Plot in BMJ Style" page of the metafor project wiki (https://www.metafor-project.org/doku.php/plots:forest_plot_bmj); see the original for the R version.
That page recreates a forest plot from a journal article using real published data; this page uses invented data of our own and our own layout.
The code, text, data and figures on this page were written for this project.
