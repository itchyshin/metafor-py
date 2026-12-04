# Contour-enhanced funnel plot with precision on the vertical axis

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Contour-enhanced funnel plot with precision on the vertical axis</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2).

Checked against R <code>metafor</code> 5.3-4: 17 values, largest difference 3.6e-14. [Details](../r-check/plots/contour-enhanced-funnel-plot-2.md)

*Related page on the same subject:* [funnel](funnel.md), the basic funnel plot, which this page builds on.


## Description

A funnel plot shows each study's effect size against a measure of its size or precision. With no bias, small studies scatter widely at the bottom
and large studies cluster tightly at the top, so the points form a funnel around the true effect. Publication bias, among other things, can make the funnel lopsided.

A contour-enhanced funnel plot adds shaded regions that mark where an effect would be statistically significant at the 10, 5 and 1 percent level
(Peters et al., 2008). The shading helps with a question that a plain funnel cannot answer: where do the missing studies lie? If the empty
part of the funnel falls in the white area, where results are not significant, selective reporting of significant findings is a plausible reason for the gap. If the empty
part falls in a shaded area, other causes of asymmetry, such as differences in study quality or true heterogeneity, become more plausible.

## Code

1. Read the trial counts and compute the log odds ratio and its sampling variance for each trial with `escalc`.
2. Fit a random-effects model by REML. The funnel is drawn from the fitted model, so it is centred on the no-effect line (`refline = 0`) and the contours show significance against zero.
3. Draw the funnel with `yaxis = "seinv"` and the three significance levels. The `shade` argument gives the colour of each band from the non-significant centre outwards; `back` is the colour of the most significant region.
4. Run the regression test for funnel asymmetry, which regresses the effect sizes on their standard errors, as a number to go with the picture.

```python
# Contour-enhanced funnel plot with precision on the vertical axis (cholera vaccine trials)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

d = mf.load_dataset("dat.graves2010")   # columns: study, ai, n1i, ci, n2i

# Log odds ratio and sampling variance for each trial (counts: events and group sizes, vaccine vs placebo)
dat = mf.escalc(measure="OR", ai=d["ai"], n1i=d["n1i"], ci=d["ci"], n2i=d["n2i"], data=d)

# Random-effects model (REML); the funnel plot is drawn from the fitted model
res = mf.rma(dat["yi"], dat["vi"], method="REML")

# Precision (1/se) on the vertical axis, shaded bands for p < .10, .05 and .01 around no effect (refline = 0)
r = mf.funnel(res, yaxis="seinv", level=[90, 95, 99], refline=0, legend=True,
              xlim=(-3.2, 1.5), ylim=(0.01, 7), steps=4, ylab="Precision (1 / standard error)",
              xlab="Log odds ratio", back="gray85", shade=["white", "gray70", "gray45"], draw=False)
# The recorded legend call keeps its plain-text labels under a different key than the renderer reads
for c in r["trace"]:
    if c.get("fn") == "legend" and "legend.plain" in c["args"]:
        c["args"]["legend_plain"] = c["args"]["legend.plain"]
fig, ax = render(r["trace"], figsize=(7, 6))
fig.set_size_inches(7, 6)
fig.savefig("funnel_contour2_Python.png", dpi=150)
plt.close(fig)

# Small-study (Egger-type) regression test
rt = mf.regtest(res, model="rma", predictor="sei")
print(rt)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Results

### The figures

![Contour-enhanced funnel plot drawn in Python](contour-enhanced-funnel-plot-2_files/funnel_contour2_Python.png)

### Numbers behind the figure

| Effect sizes (log odds ratio) | Python |
|---|---|
| Number of trials | 17 |
| Sum of the log odds ratios | -16.1285 |
| Sum of the sampling variances | 1.78171 |
| Smallest precision (1 / standard error) | 1.30891 |
| Largest precision (1 / standard error) | 6.36563 |

| Random-effects model (REML) | Python |
|---|---|
| Pooled log odds ratio | -0.803071 |
| Standard error | 0.0815361 |
| tau^2 | 0.0452011 |
| I^2 (percent) | 43.5169 |
| Q statistic | 32.9867 |
| Log-likelihood | -8.63297 |

| Trials inside each shaded contour (two-sided) | Python |
|---|---|
| Trials with p < 0.10 | 15 |
| Trials with p < 0.05 | 15 |
| Trials with p < 0.01 | 13 |

| Regression test for funnel asymmetry (predictor: standard error) | Python |
|---|---|
| z value | -2.96123 |
| p value | 0.00306414 |
| Slope on the standard error | -2.63173 |

## How to read this

The pooled log odds ratio is -0.803 (odds ratio 0.45), so the vaccine is associated with lower odds of cholera. Most points lie to the left of the no-effect line. 15 of the 17 trials lie outside the 10 percent contour, 15 outside the 5 percent contour and 13 outside the 1 percent contour, in other words nearly all trials are individually significant. The white wedge in the middle, where an estimate would not be significant, contains only 2 trials. No trial lies to the right of the no-effect line. The empty right half includes the white wedge, where small trials with weak or null results would fall if they had been run and reported, so selective publication is one reasonable explanation for the asymmetry. It is not the only one: if the vaccine truly protects, trials with harmful and significant results (the shaded area on the right) are not expected either, and with 17 trials and real heterogeneity (I^2 about 44 percent) other explanations stay open.

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2).

## Not yet available

Three graphics settings that R accepts through its plotting system are not available in Python: `xaxs = "i"` and `yaxs = "i"` (axes that end exactly at the limits, with no padding), and
`las = 1` (horizontal tick labels). I tested them by passing each to `funnel` in Python; Python stopped with a TypeError (unknown argument).
Neither figure above uses these settings, so each has a small margin beyond the limits on each axis and vertical y-axis labels in R. I also ran R with `xaxs = "i"`, `yaxs = "i"` and `las = 1`; it accepted them and the axes then ended exactly at the limits, which Python cannot do.

In both, this removes the boundary lines of the contours. The figures on this page use the default line type. Nothing else on this page is missing.

## Credit

Inspired by the "Contour-Enhanced Funnel Plot 2" page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2); see the original for the R version.
The idea of contour-enhanced funnel plots is from Peters, Sutton, Jones, Abrams and Rushton (2008), Journal of Clinical Epidemiology, 61(10), 991-996. The trial data are those summarised by
Graves, Deeks, Demicheli and Jefferson (2010), Cochrane Database of Systematic Reviews, 8, CD000974. The code, text and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```