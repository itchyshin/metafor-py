# Figures checked against R: Forest plot in the style of a journal figure

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot in the style of a journal figure</p>
```

[Back to the lesson: Forest plot in the style of a journal figure](../../plots/forest-plot-bmj.md)

```{raw} html
<p class="count-line" data-n="29" data-big="4.6e-14" data-bad="0"><strong>Values listed on this page: 29</strong> (Python beside R, in the tables below). Largest difference 4.6e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:forest_plot_bmj).

## Description

Journals ask for different things in a forest plot: counts of events for each arm, the effect size with its confidence interval, the weight of each trial, a label for each side
of the no-effect line, and a line with heterogeneity statistics under the pooled estimate. `forest()` draws the basic layout, and the rest can be added with `text()`
and the other low-level drawing calls. This page builds such a figure step by step on a small set of invented data, so that the layout can be reused for real data.

The invented data are eight small two-arm trials of a made-up treatment, with the number of events and the group size in each arm. The effect size is the risk difference (events per person in the treatment
arm minus events per person in the control arm), pooled with a DerSimonian-Laird random-effects model. A negative risk difference means fewer events with treatment. The page runs in R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python. The data are typed into each script, so nothing needs to be downloaded.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Steps

1. Type in the counts and compute the risk difference and its sampling variance for each trial with `escalc`.
2. Fit the DerSimonian-Laird random-effects model with `rma`.
3. Draw the forest plot with `forest`: study labels, two count columns (`ilab`), the risk difference with its interval, and the weights (`showweights`). Set the axis range (`alim`) wide enough that no interval ends in an arrow.
4. Add the text that `forest` does not draw: direction hints under the axis and two lines of statistics (between-trial variation, pooled effect), with p values formatted by `fmtp`.
5. Draw a second figure in which the prediction interval is shown as a distribution, using a predictive distribution that we supply (`preddist`) and a drawing range (`predlim`), and check whether the `fonts` argument is accepted.
6. Compare the numbers behind the figures with R.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-forest-plot-bmj-1" id="tabs-plots-forest-plot-bmj-1-py" checked><label for="tabs-plots-forest-plot-bmj-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-forest-plot-bmj-1" id="tabs-plots-forest-plot-bmj-1-r"><label for="tabs-plots-forest-plot-bmj-1-r">R</label><div class="tabpanel p-py"><pre><code># Forest plot laid out like a journal figure: count columns, risk difference with 95% CI, weights, direction hints, statistics lines
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render
from textstyle import restyle   # small helper: bold headers and tick-label size, which the renderer leaves out

# Invented data: eight small trials of a made-up treatment (events and group sizes in each arm)
dat = pd.DataFrame({
    &quot;trial&quot;: [&quot;Trial &quot; + c for c in &quot;ABCDEFGH&quot;],
    &quot;year&quot;: [2011, 2013, 2014, 2015, 2016, 2018, 2019, 2020],
    &quot;ai&quot;:  [12, 8, 30, 9, 18, 22, 6, 14], &quot;n1i&quot;: [120, 60, 310, 45, 150, 260, 80, 200],
    &quot;ci&quot;:  [21, 11, 41, 4, 29, 24, 21, 15], &quot;n2i&quot;: [118, 62, 305, 44, 152, 255, 79, 198]})
slab = [f&quot;{t}, {y}&quot; for t, y in zip(dat[&quot;trial&quot;], dat[&quot;year&quot;])]

# Risk difference (treatment minus control) and its sampling variance, one per trial
dat = mf.escalc(measure=&quot;RD&quot;, ai=dat[&quot;ai&quot;], n1i=dat[&quot;n1i&quot;], ci=dat[&quot;ci&quot;], n2i=dat[&quot;n2i&quot;], data=dat)

# DerSimonian-Laird random-effects model
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;DL&quot;, slab=slab)

k = len(dat)
r = mf.forest(res, xlim=(-1.4, 1.0), alim=(-0.4, 0.3), at=[-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], ylim=(-4.5, k + 3),
              ilab=np.column_stack([[f&quot;{a}/{n}&quot; for a, n in zip(dat[&quot;ai&quot;], dat[&quot;n1i&quot;])],
                                    [f&quot;{c}/{n}&quot; for c, n in zip(dat[&quot;ci&quot;], dat[&quot;n2i&quot;])]]),
              ilab_xpos=[-1.02, -0.77], ilab_lab=[&quot;Treated&quot;, &quot;Control&quot;], header=[&quot;Trial&quot;, &quot;Risk difference [95% CI]&quot;],
              showweights=True, mlab=&quot;Pooled (DL)&quot;, xlab=&quot;&quot;, cex=0.85, pch=15, refline=0, digits=(2, 1), draw=False)
tr = r[&quot;trace&quot;]
# Direction hints under the axis: negative values mean fewer events with treatment
tr.text([-0.05, 0.05], [-3.4, -3.4], [&quot;fewer events with treatment&quot;, &quot;fewer events with control&quot;], pos=[2, 4], cex=0.8)
# Two short lines of statistics, written in one call; p values go through fmtp()
stat_lines = [
    f&quot;Between-trial variation: Q({res.k - 1}) = {res.QE:.2f}, p = {mf.fmtp(res.QEp, digits=3)[0]}, I2 = {res.I2:.0f}%, tau2 = {res.tau2:.4f}&quot;,
    f&quot;Pooled effect: z = {float(res.zval[0]):.2f}, p = {mf.fmtp(float(res.pval[0]), digits=3)[0]}&quot;]
tr.text([-1.4, -1.4], [-1.9, -2.5], stat_lines, pos=4, cex=0.8)
fig, ax = render(tr, figsize=(9, 5.5))
fig.set_size_inches(9, 5.5)
restyle(ax, tr, cex=0.85)
fig.savefig(&quot;forest_bmj_Python.png&quot;, dpi=150)
plt.close(fig)</code></pre></div><div class="tabpanel p-r"><pre><code># Forest plot laid out like a journal figure: count columns, risk difference with 95% CI, weights, direction hints, statistics lines
library(metafor)

# Invented data: eight small trials of a made-up treatment (events and group sizes in each arm)
dat &lt;- data.frame(
  trial = paste(&quot;Trial&quot;, LETTERS[1:8]),
  year  = c(2011, 2013, 2014, 2015, 2016, 2018, 2019, 2020),
  ai  = c(12,  8, 30,  9, 18, 22,  6, 14), n1i = c(120,  60, 310, 45, 150, 260,  80, 200),
  ci  = c(21, 11, 41,  4, 29, 24, 21, 15), n2i = c(118,  62, 305, 44, 152, 255,  79, 198))

# Risk difference (treatment minus control) and its sampling variance, one per trial
dat &lt;- escalc(measure = &quot;RD&quot;, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = paste0(trial, &quot;, &quot;, year))

# DerSimonian-Laird random-effects model
res &lt;- rma(yi, vi, data = dat, method = &quot;DL&quot;)

k &lt;- nrow(dat)
png(&quot;forest_bmj_R.png&quot;, width = 9, height = 5.5, units = &quot;in&quot;, res = 150)
forest(res, xlim = c(-1.4, 1.0), alim = c(-0.4, 0.3), at = seq(-0.4, 0.3, 0.1), ylim = c(-4.5, k + 3),
       ilab = cbind(paste0(dat$ai, &quot;/&quot;, dat$n1i), paste0(dat$ci, &quot;/&quot;, dat$n2i)), ilab.xpos = c(-1.02, -0.77),
       ilab.lab = c(&quot;Treated&quot;, &quot;Control&quot;), header = c(&quot;Trial&quot;, &quot;Risk difference [95% CI]&quot;),
       showweights = TRUE, mlab = &quot;Pooled (DL)&quot;, xlab = &quot;&quot;, cex = 0.85, pch = 15, refline = 0, digits = c(2, 1))
# Direction hints under the axis: negative values mean fewer events with treatment
text(c(-0.05, 0.05), -3.4, c(&quot;fewer events with treatment&quot;, &quot;fewer events with control&quot;), pos = c(2, 4), cex = 0.8)
# Two short lines of statistics, written in one call; p values go through fmtp()
stat_lines &lt;- c(
  sprintf(&quot;Between-trial variation: Q(%d) = %.2f, p = %s, I2 = %.0f%%, tau2 = %.4f&quot;, res$k - 1, res$QE, fmtp(res$QEp, digits = 3), res$I2, res$tau2),
  sprintf(&quot;Pooled effect: z = %.2f, p = %s&quot;, res$zval, fmtp(res$pval, digits = 3)))
text(rep(-1.4, 2), c(-1.9, -2.5), stat_lines, pos = 4, cex = 0.8)
dev.off()
fmtp(res$pval, digits = 3)</code></pre></div></div>
```

**Second figure**

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-forest-plot-bmj-2" id="tabs-plots-forest-plot-bmj-2-py" checked><label for="tabs-plots-forest-plot-bmj-2-py">Python</label><input type="radio" class="t-r" name="tabs-plots-forest-plot-bmj-2" id="tabs-plots-forest-plot-bmj-2-r"><label for="tabs-plots-forest-plot-bmj-2-r">R</label><div class="tabpanel p-py"><pre><code># Second figure: the prediction interval drawn as a distribution, from a custom predictive distribution; uses dat and res from above
# Custom predictive distribution: evenly spaced quantiles of a logistic distribution whose
# mean and standard deviation match the model&#x27;s prediction distribution (tau2 + se^2)
p = (np.arange(1, 2001) - 0.5) / 2000   # same as R&#x27;s ppoints(2000)
draws = float(res.beta[0]) + np.sqrt(3) / np.pi * np.sqrt(res.tau2 + res.se[0] ** 2) * np.log(p / (1 - p))
r2 = mf.forest(res, addpred=True, predstyle=&quot;dist&quot;, preddist=draws, predlim=(-0.3, 0.2),
               xlim=(-0.7, 0.5), alim=(-0.4, 0.3), at=[-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3], header=True, mlab=&quot;Pooled (DL)&quot;,
               xlab=&quot;Risk difference&quot;, cex=0.85, digits=2, draw=False)
fig, ax = render(r2[&quot;trace&quot;], figsize=(9, 5.5))
fig.set_size_inches(9, 5.5)
restyle(ax, r2[&quot;trace&quot;], cex=0.85)
fig.savefig(&quot;forest_bmj_dist_Python.png&quot;, dpi=150)
plt.close(fig)
pr = mf.predict(res)
# Does forest() take the fonts argument? Compare the drawing instructions with and without it.
try:
    same = mf.forest(res, fonts=&quot;serif&quot;, draw=False)[&quot;trace&quot;].to_json() == mf.forest(res, draw=False)[&quot;trace&quot;].to_json()
    fonts_status = &quot;accepted, drawing unchanged&quot; if same else &quot;accepted, drawing changed&quot;
except Exception as e:
    fonts_status = &quot;error: &quot; + str(e)
print(&quot;fonts:&quot;, fonts_status)</code></pre></div><div class="tabpanel p-r"><pre><code># Second figure: the prediction interval drawn as a distribution, from a custom predictive distribution; uses dat and res from above
# Custom predictive distribution: evenly spaced quantiles of a logistic distribution whose
# mean and standard deviation match the model&#x27;s prediction distribution (tau2 + se^2)
p &lt;- ppoints(2000)
draws &lt;- as.numeric(res$beta) + sqrt(3) / pi * sqrt(res$tau2 + res$se^2) * log(p / (1 - p))
png(&quot;forest_bmj_dist_R.png&quot;, width = 9, height = 5.5, units = &quot;in&quot;, res = 150)
forest(res, addpred = TRUE, predstyle = &quot;dist&quot;, preddist = draws, predlim = c(-0.3, 0.2),
       xlim = c(-0.7, 0.5), alim = c(-0.4, 0.3), at = seq(-0.4, 0.3, 0.1), header = TRUE, mlab = &quot;Pooled (DL)&quot;,
       xlab = &quot;Risk difference&quot;, cex = 0.85, digits = 2)
dev.off()
pr &lt;- predict(res)
# Does forest() take the fonts argument? (R: yes)
pdf(NULL)   # draw on a throwaway device
fonts_status &lt;- tryCatch({ forest(res, fonts = c(&quot;serif&quot;, &quot;sans&quot;)); &quot;accepted&quot; }, error = function(e) paste(&quot;error:&quot;, conditionMessage(e)))
invisible(dev.off())
cat(&quot;fonts:&quot;, fonts_status, &quot;\n&quot;)</code></pre></div></div>
```

The first three snippets run on their own from a clone of the repository (see Getting started); the second-figure snippets continue from them. In Python, `textstyle.py` (in this folder) is a small helper that makes the headers bold and sets the size of the tick labels; the renderer does
not do that by itself. The scripts that produced the saved results (`bmj.R`, `bmj.py`) run these snippets and additionally write the numbers to a results file.

## Results

### The figures

Python:

![Forest plot in journal style, drawn in Python](../../plots/forest-plot-bmj_files/forest_bmj_Python.png)

R:

![Forest plot in journal style, drawn in R](../../plots/forest-plot-bmj_files/forest_bmj_R.png)

The second figure, with the prediction interval drawn as a distribution (from `preddist`, limited to -0.3 to 0.2 by `predlim`):

Python:

![Prediction interval as a distribution, drawn in Python](../../plots/forest-plot-bmj_files/forest_bmj_dist_Python.png)

R:

![Prediction interval as a distribution, drawn in R](../../plots/forest-plot-bmj_files/forest_bmj_dist_R.png)

### Numbers behind the figure

| Effect sizes (risk difference) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of trials | 8 | 8 | 0 | ok |
| Sum of the risk differences | -0.327485 | -0.327485 | 1.1e-16 | ok |
| Sum of the sampling variances | 0.0187356 | 0.0187356 | 2.1e-17 | ok |
| Trial A: risk difference | -0.0779661 | -0.0779661 | 4.2e-17 | ok |
| Trial A: sampling variance | 0.00198978 | 0.00198978 | 4.8e-18 | ok |
| Trial H: risk difference | -0.00575758 | -0.00575758 | 2.6e-18 | ok |
| Trial H: sampling variance | 0.000679128 | 0.000679128 | 1.1e-19 | ok |

| Random-effects model (DerSimonian-Laird) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled risk difference | -0.0400059 | -0.0400059 | 1.4e-17 | ok |
| Standard error | 0.0201836 | 0.0201836 | 5.2e-17 | ok |
| z value | -1.9821 | -1.9821 | 4.7e-15 | ok |
| p value | 0.0474676 | 0.0474676 | 1.6e-16 | ok |
| CI lower | -0.079565 | -0.079565 | 8.3e-17 | ok |
| CI upper | -0.000446861 | -0.000446861 | 7.4e-18 | ok |
| tau^2 | 0.00156319 | 0.00156319 | 2.2e-19 | ok |
| I^2 (percent) | 53.4941 | 53.4941 | 1.4e-14 | ok |
| H^2 | 2.15026 | 2.15026 | 0 | ok |
| Q statistic (7 df) | 15.0518 | 15.0518 | 0 | ok |
| p value of the Q test | 0.0353405 | 0.0353405 | 3.5e-17 | ok |
| Weight of Trial A (percent) | 11.4658 | 11.4658 | 4.1e-14 | ok |
| Weight of Trial B (percent) | 6.97202 | 6.97202 | 1.8e-15 | ok |
| Weight of Trial C (percent) | 18.2955 | 18.2955 | 3.2e-14 | ok |
| Weight of Trial D (percent) | 5.82213 | 5.82213 | 2.7e-15 | ok |
| Weight of Trial E (percent) | 12.409 | 12.409 | 3.0e-14 | ok |
| Weight of Trial F (percent) | 18.5555 | 18.5555 | 7.1e-15 | ok |
| Weight of Trial G (percent) | 8.31249 | 8.31249 | 1.8e-15 | ok |
| Weight of Trial H (percent) | 18.1676 | 18.1676 | 4.6e-14 | ok |
| Sum of the weights | 100 | 100 | 0 | ok |
| Prediction interval lower limit | -0.127011 | -0.127011 | 5.6e-16 | ok |
| Prediction interval upper limit | 0.046999 | 0.046999 | 2.8e-17 | ok |

The p values written on the figure by `fmtp` are the same text in R and Python: yes (pooled-effect test "0.047", Q test "0.035").

## Compared with R

The tables above set the R 5.3-4 value beside the Python value for 29 quantities. Nothing on this page is random (the data are typed in and the custom predictive distribution is a fixed set of quantiles), so a re-run gives the same numbers; we re-ran R and Python from scratch to confirm that. The largest absolute difference from R in any of them is 4.6e-14;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder
and written to `results_R.json` and `results_Python.json`. The two figures were compared by eye: the layout, the numbers in the columns and the text lines are the same;
fonts, line weights and the spacing around the axis differ a little. In the second figure the shaded density and the interval printed beside it agree in both; only the header text of the right-hand column differs (R prints "Risk Difference [95% CI]", Python prints "Estimate [95% CI]").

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

- **Fonts.** What we measured: in R, `forest(res, fonts = c("serif", "sans"))` is accepted. In Python, `forest(..., fonts="serif")` is accepted, drawing unchanged (no error, but the argument has no effect). So only R can set fonts for parts of the plot. The Python figure above uses a small helper for bold headers.
- **Prediction-interval display.** `predstyle = "dist"`, `predlim` and `preddist` all ran in Python (second figure above) and give the same interval as R (-0.1270 to 0.0470). We did not test `predlim` together with a transformation of the axis (`transf`), because risk differences are not transformed; check that combination on your own data before relying on it outside R.
- **Typography.** The shape of arrow heads, the fonts and the exact spacing differ between the R and Python figures, because the Python figure is drawn by replaying R's drawing instructions with matplotlib.

## Credit

Inspired by the "Forest Plot in BMJ Style" page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/plots:forest_plot_bmj); see the original for the R version.
That page recreates a forest plot from a journal article using real published data; this page uses invented data of our own and our own layout.
The code, text, data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

