---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `baujat`

```{raw} html
<p class="rd-title">Baujat Plots for Fitted Models</p><p class="small">R help page <a href="baujat.html"><code>baujat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/baujat.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>baujat</code>, <code>baujat.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../baujat.html"><code>baujat</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note</h4><p>For rma_mh fits with person-time measures (IRR, IRD), the plot is not available in Python yet.</p><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict) with the columns of R&#x27;s (invisibly returned) data frame, plus the drawing record and, when drawn, the matplotlib figure and axes.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>trace</code></td><td><code></code></td><td>the recorded drawing primitives (native-only).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>All R examples are translated.</p></div>
```

## Description

```{raw} html
<p>Function to create Baujat plots for fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

baujat(
    x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol="ids",
    grid=True, progbar=False, draw=True, ax=None, **ddd
)
# S3 method for class 'rma'
baujat(
    x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol="ids",
    grid=True, progbar=False, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model (R class &quot;rma&quot;).<br><span class="small">Python: An RmaUni, RmaMh or RmaPeto fit.</span></td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>symbol/character expansion factor.</td></tr><tr data-args="symbol" data-r="symbol"><td><code>symbol</code></td><td><code>symbol</code></td><td><code>&quot;ids&quot;</code></td><td>either an integer to specify the pch value (i.e., plotting symbol), or &quot;slab&quot; to plot the study labels, or &quot;ids&quot; (the default) to plot the study id numbers.</td></tr><tr data-args="grid" data-r="grid"><td><code>grid</code></td><td><code>grid</code></td><td><code>True</code></td><td>logical to specify whether a grid should be added to the plot. Can also be a color name.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown (the default is False).<br><span class="small">Python: Not available in Python yet; no progress bar is shown.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No further keywords are accepted.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Logical: whether to render the figure.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Where to draw. <span class="small">A matplotlib Axes.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model specified via x must be a model fitted with either the rma_uni, rma_mh, or rma_peto functions.</p><p>Baujat et al. (2002) proposed a diagnostic plot to detect sources of heterogeneity in meta-analytic data. The plot shows the contribution of each study to the overall Q-test statistic for heterogeneity on the x-axis versus the influence of each study (defined as the standardized squared difference between the overall estimate based on an equal-effects model with and without the study included in the model fitting) on the y-axis. The same type of plot can be produced by first fitting an equal-effects model with either the rma_uni (using method=&quot;EE&quot;), rma_mh, or rma_peto functions and then passing the fitted model object to the baujat function.</p><p>For models fitted with the rma_uni function (which may be random-effects or mixed-effects meta-regressions models), the idea underlying this type of plot can be generalized as described by Viechtbauer (2021): The x-axis then corresponds to the squared Pearson residual of a study, while the y-axis corresponds to the standardized squared difference between the predicted/fitted value for the study with and without the study included in the model fitting.</p><p>By default, the points plotted are the study id numbers, but one can also plot the study labels by setting symbol=&quot;slab&quot; (if study labels are available within the model object) or one can specify a plotting symbol via the symbol argument (a pch number).</p>
```

## Value

```{raw} html
<p>A data frame with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>ids</code></td><td><code>ids</code></td><td>the study id numbers.</td></tr><tr><td><code>slab</code></td><td><code>slab</code></td><td>the study labels.</td></tr></tbody></table><p>Note that the data frame is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Baujat, B., Mahe, C., Pignon, J.-P., &amp; Hill, C. (2002). A graphical method for exploring heterogeneity in meta-analyses: Application to a meta-analysis of 65 trials. Statistics in Medicine, 21(18), 2641-2652. <a href="https://doi.org/10.1002/sim.1221">https://doi.org/10.1002/sim.1221</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/baujat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import rma, baujat

### copy data from Pignon et al. (2000) into 'dat'
dat = load_dataset("dat.pignon2000")

### calculate estimated log hazard ratios and sampling variances
OmE = np.asarray(dat["OmE"], float)
V = np.asarray(dat["V"], float)
yi = OmE / V
vi = 1 / V

### meta-analysis based on all 65 trials
res = rma(yi, vi, method="EE", slab=np.asarray(dat["trial"], dtype=object))

### create Baujat plot
baujat(res)

### some variations of the plotting symbol
baujat(res, symbol=19)
baujat(res, symbol="slab")

### label only a selection of the more 'extreme' points
sav = baujat(res, symbol=19, xlim=(0, 20))
x = np.asarray(sav["x"], float)
y = np.asarray(sav["y"], float)
keep = (x >= 10) | (y >= 0.10)
sav["trace"].text(x[keep], y[keep], np.asarray(sav["slab"], dtype=object)[keep], pos=1, cex=0.8)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/baujat.html#examples">the examples of the R help page <code>baujat</code></a>.</p>
```
