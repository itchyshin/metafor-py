---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `labbe`

```{raw} html
<p class="rd-title">L&#x27;Abbe Plots for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="labbe.html"><code>labbe</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/labbe.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>labbe</code>, <code>labbe.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../labbe.html"><code>labbe</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict-like table) with the components listed below, plus trace (the drawing record), fig and ax (the matplotlib figure and axes when draw=True) and usr (the plot region). In R the data frame is returned invisibly.</p></div>
```

## Description

```{raw} html
<p>Function to create L&#x27;Abbe plots for fitted rma models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

labbe(
    x, xlim=None, ylim=None, lim=None, xlab=None, ylab=None, flip=False,
    ci=False, pi=False, grid=False, legend=False, add=None, to=None,
    transf=None, targs=None, pch=21, psize=None, plim=(0.5, 3.5), col=None,
    bg=None, lty=None, llim=None, addyi=True, addvi=True, draw=True, ax=None,
    **ddd
)
# S3 method for class 'rma'
labbe(
    x, xlim=None, ylim=None, lim=None, xlab=None, ylab=None, flip=False,
    ci=False, pi=False, grid=False, legend=False, add=None, to=None,
    transf=None, targs=None, pch=21, psize=None, plim=(0.5, 3.5), col=None,
    bg=None, lty=None, llim=None, addyi=True, addvi=True, draw=True, ax=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model from rma_uni, rma_mh, rma_peto, or rma_glmm.</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="lim" data-r="lim"><td><code>lim</code></td><td><code>lim</code></td><td><code>None</code></td><td>axis limits. If specified, this is used for both xlim and ylim.</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="flip" data-r="flip"><td><code>flip</code></td><td><code>flip</code></td><td><code>False</code></td><td>logical to specify whether the groups to plot on the x- and y-axis should be flipped (the default is false).</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>False</code></td><td>logical to specify whether the confidence interval region should be shown in the plot (the default is false). Can also be a color name.</td></tr><tr data-args="pi" data-r="pi"><td><code>pi</code></td><td><code>pi</code></td><td><code>False</code></td><td>logical to specify whether the prediction interval region should be shown in the plot (the default is false). Can also be a color name.</td></tr><tr data-args="grid" data-r="grid"><td><code>grid</code></td><td><code>grid</code></td><td><code>False</code></td><td>logical to specify whether a grid should be added to the plot (the default is false). Can also be a color name.</td></tr><tr data-args="legend" data-r="legend"><td><code>legend</code></td><td><code>legend</code></td><td><code>False</code></td><td>logical to specify whether a legend should be added to the plot (the default is false). See Details.</td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>None</code></td><td>amount added to zero cells when computing the arm-level estimates. If unspecified, the value used when the model was fitted is taken (as R&#x27;s add=x$add). See the documentation of the escalc function for more details.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>None</code></td><td>when the values under add should be added. If unspecified, the value used when the model was fitted is taken (as R&#x27;s to=x$to). See the documentation of the escalc function for more details.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the estimates (e.g., transf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>21</code></td><td>plotting symbol to use for the estimates (R symbol codes). By default, an open circle is used. Can also be a vector of values.</td></tr><tr data-args="psize" data-r="psize"><td><code>psize</code></td><td><code>psize</code></td><td><code>None</code></td><td>optional numeric vector to specify the point sizes for the estimates. If unspecified, the point sizes are a function of the precision of the estimates. Can also be a vector of values.</td></tr><tr data-args="plim" data-r="plim"><td><code>plim</code></td><td><code>plim</code></td><td><code>(0.5, 3.5)</code></td><td>numeric vector of length 2 to scale the point sizes (ignored when psize is specified). See Details.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional string to specify the (border) color of the points. Can also be a vector.</td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>optional string to specify the background color of open plot symbols. Can also be a vector. Set to a missing value to make the plotting symbols transparent.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the diagonal reference line and the line that indicates the pooled estimate based on the fitted model. If unspecified, the function sets this to [&quot;solid&quot;, &quot;dashed&quot;] by default (use &quot;blank&quot; to suppress a line).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. The hidden R arguments are named arguments here: llim (a length-2 range over which the two reference lines are drawn), addyi and addvi (whether the add/to correction is applied when computing the arm-level estimates and their variances).</td></tr><tr data-args="llim" data-r=""><td><code>llim</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="addyi" data-r=""><td><code>addyi</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="addvi" data-r=""><td><code>addvi</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to draw the figure with matplotlib. With False, only the coordinates and the drawing record are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw into; if None, a new figure is created.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model specified via x must be a model without moderators (i.e., either an equal- or a random-effects model) fitted with either the rma_uni, rma_mh, rma_peto, or rma_glmm functions. Moreover, the model must have been fitted with measure set equal to &quot;RD&quot; (for risk differences), &quot;RR&quot; (for risk ratios), &quot;OR&quot; (for odds ratios), &quot;AS&quot; (for arcsine square root transformed risk differences), &quot;IRR&quot; (for incidence rate ratios), &quot;IRD&quot; (for incidence rate differences), or &quot;IRSD&quot; (for square root transformed incidence rate differences).</p><p>The function calculates the arm-level estimates for the two groups (e.g., treatment and control) and plots them against each other. In particular, the function plots the raw proportions of the two groups against each other when analyzing risk differences, the log of the proportions when analyzing (log) risk ratios, the log odds when analyzing (log) odds ratios, the arcsine square root transformed proportions when analyzing arcsine square root transformed risk differences, the raw incidence rates when analyzing incidence rate differences, the log of the incidence rates when analyzing (log) incidence rate ratios, and the square root transformed incidence rates when analyzing square root transformed incidence rate differences. The transf argument can be used to transform these values (e.g., transf=exp to transform the log of the proportions back to raw proportions; see also transf).</p><p>As described under the documentation for the escalc function, zero cells can lead to problems when calculating particular effect size estimates. Adding a small constant to the cells of the $2 \times 2$ tables is a common solution to this problem. By default, the function adopts the same method for handling zero cells as was used when fitting the model.</p><p>By default (i.e., when psize is not specified), the point sizes are a function of the precision (i.e., inverse standard errors) of the estimates. This way, more precise estimates are visually more prominent in the plot. By making the point sizes a function of the inverse standard errors of the estimates, their areas are proportional to the inverse sampling variances, which corresponds to the weights they would receive in an equal-effects model. However, the point sizes are rescaled so that the smallest point size is plim[1] and the largest point size is plim[2] (counting from 1, as in R). As a result, their relative sizes (i.e., areas) no longer exactly correspond to their relative weights in such a model. If exactly relative point sizes are desired, one can set the second value of plim to a missing value (NaN), in which case the points are rescaled so that the smallest point size corresponds to the first value of plim and all other points are scaled accordingly. As a result, the largest point may be very large. Alternatively, one can set the first value of plim to a missing value, in which case the points are rescaled so that the largest point size corresponds to the second value and all other points are scaled accordingly. As a result, the smallest point may be very small. To avoid the latter, one can also give a third value in plim, which enforces a minimal point size.</p><p>The solid line corresponds to identical estimates in the two groups (i.e., the absence of a difference between the two groups). The dashed line indicates the pooled estimate based on the fitted model. If ci is true, then the darker shaded region indicates the corresponding confidence interval. If pi is true, then the lighter shaded region indicates the corresponding prediction interval.</p><p>By setting the legend argument to true, a legend is added to the plot. One can also use a keyword for this argument to specify the position of the legend (e.g., legend=&quot;topleft&quot;). Finally, this argument can also be a dictionary, with elements x, y, inset, cex, and pt.cex, which control the corresponding legend settings (elements not specified are set to defaults).</p>
```

## Value

```{raw} html
<p>A data frame with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>cex</code></td><td><code>cex</code></td><td>the point sizes.</td></tr><tr><td><code>pch</code></td><td><code>pch</code></td><td>the plotting symbols.</td></tr><tr><td><code>col</code></td><td><code>col</code></td><td>the point colors.</td></tr><tr><td><code>bg</code></td><td><code>bg</code></td><td>the background colors.</td></tr><tr><td><code>ids</code></td><td><code>ids</code></td><td>the study id numbers.</td></tr><tr><td><code>slab</code></td><td><code>slab</code></td><td>the study labels.</td></tr></tbody></table><p>Note that the data frame is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Jiménez, F. J., Guallar, E., &amp; Martín-Moreno, J. M. (1997). A graphical display useful for meta-analysis. European Journal of Public Health, 7(1), 101-105. <a href="https://doi.org/10.1093/eurpub/8.1.92">https://doi.org/10.1093/eurpub/8.1.92</a></li><li>L&#x27;Abbé, K. A., Detsky, A. S., &amp; O&#x27;Rourke, K. (1987). Meta-analysis in clinical research. Annals of Internal Medicine, 107(2), 224-233. <a href="https://doi.org/10.7326/0003-4819-107-2-224">https://doi.org/10.7326/0003-4819-107-2-224</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/labbe.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### meta-analysis of log odds ratios using a random-effects model
dat = load_dataset("dat.damico2009")
res = rma(measure="OR", ai="xt", n1i="nt", ci="xc", n2i="nc", data=dat)
print(res)
### default plot with log odds on the x- and y-axis
labbe(res)
### plot with odds values on the x- and y-axis and some customization
labbe(res, ci=True, pi=True, grid=True, legend=True, transf=np.exp, xlab="Odds (Control Group)", ylab="Odds (Treatment Group)")
### plot with risk values on the x- and y-axis and some customization
labbe(res, ci=True, pi=True, grid=True, legend=True, transf=lambda x: 1 / (1 + np.exp(-x)), lim=(0, 1), xlab="Risk (Control Group)", ylab="Risk (Treatment Group)")   # transf=plogis
# the failures above come from labbe() not finding 2x2 tables for a fit made with n1i/n2i; refit with bi/di to check that labbe itself works
d2 = {k: np.asarray(dat[k], dtype=float) for k in ("xt", "nt", "xc", "nc")}
d2["bi"] = d2["nt"] - d2["xt"]; d2["di"] = d2["nc"] - d2["xc"]
res2 = rma(measure="OR", ai="xt", bi="bi", ci="xc", di="di", data=d2)
labbe(res2)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (18 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 16; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.2337 (SE = 0.1574)
tau (square root of estimated tau^2 value):      0.4835
I^2 (total heterogeneity / total variability):   61.81%
H^2 (total variability / sampling variability):  2.62

Test for Heterogeneity:
Q(df = 15) = 33.5329, p-val = 0.0040

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -1.3001  0.1700  -7.6483  &lt;.0001  -1.6333  -0.9669  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/labbe.html#examples">the examples of the R help page <code>labbe</code></a>.</p>
```
