# Figures checked against R: Contour-enhanced funnel plot with precision on the vertical axis

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Contour-enhanced funnel plot with precision on the vertical axis</p>
```

[Back to the lesson: Contour-enhanced funnel plot with precision on the vertical axis](../../plots/contour-enhanced-funnel-plot-2.md)

```{raw} html
<p class="count-line" data-n="17" data-big="3.6e-14" data-bad="0"><strong>Values listed on this page: 17</strong> (Python beside R, in the tables below). Largest difference 3.6e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2).

## Description

A funnel plot shows each study's effect size against a measure of its size or precision. With no bias, small studies scatter widely at the bottom
and large studies cluster tightly at the top, so the points form a funnel around the true effect. Publication bias, among other things, can make the funnel lopsided.

A contour-enhanced funnel plot adds shaded regions that mark where an effect would be statistically significant at the 10, 5 and 1 percent level
(Peters et al., 2008). The shading helps with a question that a plain funnel cannot answer: where do the missing studies lie? If the empty
part of the funnel falls in the white area, where results are not significant, selective reporting of significant findings is a plausible reason for the gap. If the empty
part falls in a shaded area, other causes of asymmetry, such as differences in study quality or true heterogeneity, become more plausible.

This page draws such a plot with precision (1 divided by the standard error) on the vertical axis, so that the most precise trials sit at the top and the contours bend
away from the no-effect line like a pair of horns. The data are the 17 randomised trials of injected killed whole-cell cholera vaccines in the data set
`dat.graves2010` (the trials of the Cochrane review by Graves et al., 2010), analysed as log odds ratios of cholera in vaccinated against control groups. The page runs in R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python. The figure is drawn by each language's own plotting code, so fonts and line weights differ a little; the numbers underneath are compared exactly.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>. Data: the R package metadat, as shipped with <code>metafor</code> for Python and read with `load_dataset`.

## Steps

1. Read the trial counts and compute the log odds ratio and its sampling variance for each trial with `escalc`.
2. Fit a random-effects model by REML. The funnel is drawn from the fitted model, so it is centred on the no-effect line (`refline = 0`) and the contours show significance against zero.
3. Draw the funnel with `yaxis = "seinv"` and the three significance levels. The `shade` argument gives the colour of each band from the non-significant centre outwards; `back` is the colour of the most significant region.
4. Run the regression test for funnel asymmetry, which regresses the effect sizes on their standard errors, as a number to go with the picture.
5. Compare all numbers with R.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-contour-enhanced-funnel-plot-2-1" id="tabs-plots-contour-enhanced-funnel-plot-2-1-py" checked><label for="tabs-plots-contour-enhanced-funnel-plot-2-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-contour-enhanced-funnel-plot-2-1" id="tabs-plots-contour-enhanced-funnel-plot-2-1-r"><label for="tabs-plots-contour-enhanced-funnel-plot-2-1-r">R</label><div class="tabpanel p-py"><pre><code># Contour-enhanced funnel plot with precision on the vertical axis (cholera vaccine trials)
import numpy as np
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

d = mf.load_dataset(&quot;dat.graves2010&quot;)   # columns: study, ai, n1i, ci, n2i

# Log odds ratio and sampling variance for each trial (counts: events and group sizes, vaccine vs placebo)
dat = mf.escalc(measure=&quot;OR&quot;, ai=d[&quot;ai&quot;], n1i=d[&quot;n1i&quot;], ci=d[&quot;ci&quot;], n2i=d[&quot;n2i&quot;], data=d)

# Random-effects model (REML); the funnel plot is drawn from the fitted model
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;)

# Precision (1/se) on the vertical axis, shaded bands for p &lt; .10, .05 and .01 around no effect (refline = 0)
r = mf.funnel(res, yaxis=&quot;seinv&quot;, level=[90, 95, 99], refline=0, legend=True,
              xlim=(-3.2, 1.5), ylim=(0.01, 7), steps=4, ylab=&quot;Precision (1 / standard error)&quot;,
              xlab=&quot;Log odds ratio&quot;, back=&quot;gray85&quot;, shade=[&quot;white&quot;, &quot;gray70&quot;, &quot;gray45&quot;], draw=False)
# The recorded legend call keeps its plain-text labels under a different key than the renderer reads
for c in r[&quot;trace&quot;]:
    if c.get(&quot;fn&quot;) == &quot;legend&quot; and &quot;legend.plain&quot; in c[&quot;args&quot;]:
        c[&quot;args&quot;][&quot;legend_plain&quot;] = c[&quot;args&quot;][&quot;legend.plain&quot;]
fig, ax = render(r[&quot;trace&quot;], figsize=(7, 6))
fig.set_size_inches(7, 6)
fig.savefig(&quot;funnel_contour2_Python.png&quot;, dpi=150)
plt.close(fig)

# Small-study (Egger-type) regression test
rt = mf.regtest(res, model=&quot;rma&quot;, predictor=&quot;sei&quot;)
print(rt)</code></pre></div><div class="tabpanel p-r"><pre><code># Contour-enhanced funnel plot with precision on the vertical axis (cholera vaccine trials)
library(metafor)

# Log odds ratio and sampling variance for each trial (counts: events and group sizes, vaccine vs placebo)
dat &lt;- escalc(measure = &quot;OR&quot;, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.graves2010)

# Random-effects model (REML); the funnel plot is drawn from the fitted model
res &lt;- rma(yi, vi, data = dat, method = &quot;REML&quot;)

# Precision (1/se) on the vertical axis, shaded bands for p &lt; .10, .05 and .01 around no effect (refline = 0)
png(&quot;funnel_contour2_R.png&quot;, width = 7, height = 6, units = &quot;in&quot;, res = 150)
funnel(res, yaxis = &quot;seinv&quot;, level = c(90, 95, 99), refline = 0, legend = TRUE,
       xlim = c(-3.2, 1.5), ylim = c(0.01, 7), steps = 4, ylab = &quot;Precision (1 / standard error)&quot;,
       xlab = &quot;Log odds ratio&quot;, back = &quot;gray85&quot;, shade = c(&quot;white&quot;, &quot;gray70&quot;, &quot;gray45&quot;))
dev.off()

# Small-study (Egger-type) regression test
rt &lt;- regtest(res, model = &quot;rma&quot;, predictor = &quot;sei&quot;)
rt</code></pre></div></div>
```

These snippets run on their own from a clone of the repository (see Getting started). The scripts that produced the saved results (`contour2.R`, `contour2.py`) run these snippets
and additionally write the numbers to a results file.

## Results

### The figures

Python:

![Contour-enhanced funnel plot drawn in Python](../../plots/contour-enhanced-funnel-plot-2_files/funnel_contour2_Python.png)

R:

![Contour-enhanced funnel plot drawn in R](../../plots/contour-enhanced-funnel-plot-2_files/funnel_contour2_R.png)

### Numbers behind the figure

| Effect sizes (log odds ratio) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of trials | 17 | 17 | 0 | ok |
| Sum of the log odds ratios | -16.1285 | -16.1285 | 3.6e-14 | ok |
| Sum of the sampling variances | 1.78171 | 1.78171 | 3.8e-15 | ok |
| Smallest precision (1 / standard error) | 1.30891 | 1.30891 | 2.0e-15 | ok |
| Largest precision (1 / standard error) | 6.36563 | 6.36563 | 1.8e-15 | ok |

| Random-effects model (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.803071 | -0.803071 | 1.1e-16 | ok |
| Standard error | 0.0815361 | 0.0815361 | 5.6e-17 | ok |
| tau^2 | 0.0452011 | 0.0452011 | 4.2e-17 | ok |
| I^2 (percent) | 43.5169 | 43.5169 | 2.1e-14 | ok |
| Q statistic | 32.9867 | 32.9867 | 3.6e-14 | ok |
| Log-likelihood | -8.63297 | -8.63297 | 5.3e-15 | ok |

| Trials inside each shaded contour (two-sided) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trials with p < 0.10 | 15 | 15 | 0 | ok |
| Trials with p < 0.05 | 15 | 15 | 0 | ok |
| Trials with p < 0.01 | 13 | 13 | 0 | ok |

| Regression test for funnel asymmetry (predictor: standard error) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| z value | -2.96123 | -2.96123 | 1.5e-14 | ok |
| p value | 0.00306414 | 0.00306414 | 1.5e-16 | ok |
| Slope on the standard error | -2.63173 | -2.63173 | 1.3e-14 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python value for 17 quantities. The largest absolute difference from R in any of them is 3.6e-14;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder
and written to `results_R.json` and `results_Python.json`. The two figures were also compared by eye: the points, the contour curves, the shading and the legend
text agree; only fonts, marker sizes and the legend box differ.

## How to read it

- **The funnel.** The pooled log odds ratio is -0.803 (odds ratio 0.45), so the vaccine is associated with lower odds of cholera. Most points lie to the left of the no-effect line.
- **The contours.** 15 of the 17 trials lie outside the 10 percent contour, 15 outside the 5 percent contour and 13 outside the 1 percent contour, in other words nearly all trials are individually significant.
  The white wedge in the middle, where an estimate would not be significant, contains only 2 trials.
- **What the empty space says.** No trial lies to the right of the no-effect line. The empty right half includes the white wedge, where small trials with weak or null results would
  fall if they had been run and reported, so selective publication is one reasonable explanation for the asymmetry. It is not the only one: if the vaccine truly protects, trials with harmful and
  significant results (the shaded area on the right) are not expected either, and with 17 trials and real heterogeneity (I^2 about 44 percent) other explanations stay open.
  Read the plot as a prompt for that question, not as an answer.
- **The regression test.** The test for funnel asymmetry gives z = -2.96, p = 0.0031, which points the same way as the picture.
- **Axis limits.** With precision on the vertical axis, a standard error of zero would sit at infinity, so the lower limit has to be a small positive number (here 0.01). The tick labels
  come from `steps = 4` evenly spaced values between the limits, which is why they are not round numbers. The limits (-3.2 to 1.5 and 0.01 to 7) were chosen by eye to hold all 17 points
  and are not tuned to other data: change `xlim` and `ylim` for other data sets.
- **Choice of shading.** `shade` colours the central non-significant wedge and the two bands next to it (10 to 5 percent, then 5 to 1 percent); `back` colours everything beyond the 1 percent contour.
  Here the 5 to 1 percent band is the darkest and the outer region is a light grey, so shade does not simply darken towards the edge. Any colours work if the four regions stay distinguishable from each other and from the black points.

## Not yet available

Three graphics settings that R accepts through its plotting system are not available in Python: `xaxs = "i"` and `yaxs = "i"` (axes that end exactly at the limits, with no padding), and
`las = 1` (horizontal tick labels). I tested them by passing each to `funnel` in Python; Python stopped with a TypeError (unknown argument).
Neither figure above uses these settings, so each has a small margin beyond the limits on each axis and vertical y-axis labels in R. I also ran R with `xaxs = "i"`, `yaxs = "i"` and `las = 1`; it accepted them and the axes then ended exactly at the limits, which Python cannot do.

The line-type argument `lty` is different: `funnel` accepts it in both R and Python, so it is not missing. I drew the same funnel with `lty = 0` in each language.
In both, this removes the boundary lines of the contours.
The figures on this page use the default line type. Nothing else on this page is missing.

## Credit

Inspired by the "Contour-Enhanced Funnel Plot 2" page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2); see the original for the R version.
The idea of contour-enhanced funnel plots is from Peters, Sutton, Jones, Abrams and Rushton (2008), Journal of Clinical Epidemiology, 61(10), 991-996. The trial data are those summarised by
Graves, Deeks, Demicheli and Jefferson (2010), Cochrane Database of Systematic Reviews, 8, CD000974. The code, text and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

