---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `plot.infl.rma.uni`

```{raw} html
<p class="rd-title">Plot Method for &#x27;infl.rma.uni&#x27; Objects</p><p class="small">R help page <a href="plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>plot.infl.rma.uni</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../plot_infl.html"><code>plot_infl</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>Draws the plots and returns the drawing record.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Function to plot objects of class &quot;infl.rma.uni&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'infl.rma.uni'
plot_infl(
    x, plotinf=True, plotdfbs=False, dfbsnew=False, logcov=True, slab_style=1,
    las=0, pch=21, bg=None, bg_infl=None, col_na=None, draw=True, ax=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;infl.rma.uni&quot; obtained with influence.<br><span class="small">Python: The result of influence(res) for an rma_uni fit (use metafor.uni_methods.influence, which keeps the entries the plot needs).</span></td></tr><tr data-args="plotinf" data-r="plotinf"><td><code>plotinf</code></td><td><code>plotinf</code></td><td><code>True</code></td><td>logical to specify whether the various case diagnostics should be plotted (the default is True). Can also be a vector of up to 8 integers to specify which plots to draw. See Details for the numbers corresponding to the various plots.<br><span class="small">Python: The plot numbers are 1 to 8 as in R (e.g., [1, 2, 3, 4]).</span></td></tr><tr data-args="plotdfbs" data-r="plotdfbs"><td><code>plotdfbs</code></td><td><code>plotdfbs</code></td><td><code>False</code></td><td>logical to specify whether the DFBETAS values should be plotted (the default is False). Can also be a vector of integers to specify for which coefficient(s) to plot the DFBETAS values.<br><span class="small">Python: Coefficient numbers start at 1 as in R.</span></td></tr><tr data-args="dfbsnew" data-r="dfbsnew"><td><code>dfbsnew</code></td><td><code>dfbsnew</code></td><td><code>False</code></td><td>logical to specify whether a new device should be opened for plotting the DFBETAS values (the default is False).</td></tr><tr data-args="logcov" data-r="logcov"><td><code>logcov</code></td><td><code>logcov</code></td><td><code>True</code></td><td>logical to specify whether the covariance ratios should be plotted on a log scale (the default is True).</td></tr><tr data-args="slab_style" data-r="slab.style"><td><code>slab_style</code></td><td><code>slab.style</code></td><td><code>1</code></td><td>integer to specify the style of the x-axis labels: 1 = study number, 2 = study label, 3 = abbreviated study label. Note that study labels, even when abbreviated, may be too long to fit in the margins.</td></tr><tr data-args="las" data-r="las"><td><code>las</code></td><td><code>las</code></td><td><code>0</code></td><td>integer between 0 and 3 to specify the alignment of the axis labels. The most useful alternative to 0 is 3, so that the x-axis labels are drawn vertical to the axis.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>21</code></td><td>plotting symbol to use. By default, an open circle is used.</td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>optional character string to specify the background color of open plotting symbols. If unspecified, gray is used by default.</td></tr><tr data-args="bg_infl" data-r="bg.infl"><td><code>bg_infl</code></td><td><code>bg.infl</code></td><td><code>None</code></td><td>optional character string to specify the background color when the point is considered influential. If unspecified, red is used by default.</td></tr><tr data-args="col_na" data-r="col.na"><td><code>col_na</code></td><td><code>col.na</code></td><td><code>None</code></td><td>optional character string to specify the color for lines connecting two points with missing values in between. If unspecified, a light shade of gray is used by default.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Recognised: minlength (for abbreviated labels, default 4), strict and layout (deprecated, ignored). Other names raise an error.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the figure (otherwise only the drawing record is built).</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>When plotinf=True, the function plots the (1) externally standardized residuals, (2) DFFITS values, (3) Cook&#x27;s distances, (4) covariance ratios, (5) leave-one-out τ² estimates, (6) leave-one-out (residual) heterogeneity test statistics, (7) hat values, and (8) weights. If plotdfbs=True, the DFBETAS values are also plotted either after confirming the page change (if dfbsnew=False) or on a separate device (if dfbsnew=True).</p><p>A case (which is typically synonymous with study) may be considered to be &#x27;influential&#x27; if at least one of the following is true: the absolute DFFITS value is larger than $3 \times \sqrt{p/(k-p)}$, where p is the number of model coefficients and k the number of cases; the lower tail area of a chi-square distribution with p degrees of freedom cut off by the Cook&#x27;s distance is larger than 50%; the hat value is larger than $3 \times (p/k)$; any DFBETAS value is larger than 1.</p><p>Cases which are considered influential with respect to any of these measures are indicated by the color specified for the bg_infl argument (the default is &quot;red&quot;).</p><p>The cut-offs described above are indicated in the plot with horizontal reference lines. In addition, on the plot of the externally standardized residuals, horizontal reference lines are drawn at -1.96, 0, and 1.96. On the plot of the covariance ratios, a horizontal reference line is drawn at 1. On the plot of leave-one-out τ² estimates, a horizontal reference line is drawn at the τ² estimate based on all cases. On the plot of leave-one-out (residual) heterogeneity test statistics, horizontal reference lines are drawn at the test statistic based on all cases and at k-p, the degrees of freedom of the test statistic. On the plot of the hat values, a horizontal reference line is drawn at p/k. Since the sum of the hat values is equal to p, the value p/k indicates equal hat values for all k cases. Finally, on the plot of weights, a horizontal reference line is drawn at 100/k, corresponding to the value for equal weights (in %) for all k cases. Note that all weights will automatically be equal to each other when using unweighted model fitting. Also, the hat values will be equal to the weights (except for their scaling) in models without moderators.</p><p>The chosen cut-offs are (somewhat) arbitrary. Substantively informed judgment should always be used when examining the influence of each case on the results.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112--125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.infl.rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_infl
from metafor import influence

### calculate log risk ratios and corresponding sampling variances
b = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(b["author"], b["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b, slab=slab)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)

### compute the diagnostics
inf = influence(res)

### plot the values
plot_infl(inf)

### show the abbreviated study labels on the x-axis (R: par(mar=c(8,4,4,2)) before, par(op) after)
### show the abbreviated study labels on the x-axis
plot_infl(inf, slab_style=3, las=3)

### select which plots to show
plot_infl(inf, plotinf=[1, 2, 3, 4])

### plot the DFBETAS values
plot_infl(inf, plotinf=False, plotdfbs=True)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html#examples">the examples of the R help page <code>plot.infl.rma.uni</code></a>.</p>
```
