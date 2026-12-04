---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `funnel`

```{raw} html
<p class="rd-title">Funnel Plots</p><p class="small">R help page <a href="funnel.html"><code>funnel</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/funnel.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>funnel</code>, <code>funnel.rma</code>, <code>funnel.default</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../funnel.html"><code>funnel</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>Plotting objects returned by trimfill is not available in Python yet.</li><li>In Python, None means the default color for back, shade, and hlines, and R&#x27;s refline=NULL has no working equivalent yet.</li><li>The Python funnel() accepts the legend argument but does not draw a legend yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A dict with the plotted data (in R, the data frame of the coordinates). The matplotlib figure and axes are available as .fig and .ax when draw=True.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>refline</code></td><td><code></code></td><td>The reference line that was used (not returned by R).</td></tr></tbody></table></div>
```

## Description

```{raw} html
<p>Function to create funnel plots.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

funnel(x, *args, **kw)
# S3 method for class 'rma'
funnel(
    x, yaxis="sei", xlim=None, ylim=None, xlab=None, ylab=None, slab=None,
    steps=5, at=None, atransf=None, targs=None, digits=None, level=None,
    addtau2=False, type="rstandard", back=None, shade=None, hlines=None,
    refline=None, lty=3, pch=None, pch_fill=None, col=None, bg=None,
    label=False, offset=0.4, legend=False, trace=None, draw=True, ax=None,
    **ddd
)
# Default S3 method
funnel(
    x, vi=None, sei=None, ni=None, subset=None, yaxis="sei", xlim=None,
    ylim=None, xlab=None, ylab=None, slab=None, steps=5, at=None, atransf=None,
    targs=None, digits=None, level=95, back=None, shade=None, hlines=None,
    refline=0, lty=3, pch=None, col=None, bg=None, label=False, offset=0.4,
    legend=False, measure=None, trace=None, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model (from rma_uni, rma_mh, rma_peto, or an intercept-only rma_mv model) for funnel.rma; a vector (list or numpy array) with the effect size estimates for funnel.default.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>Vector with the corresponding sampling variances (needed if x is a vector with estimates).<br><span class="small">Python: Only for numbers passed as x (funnel.default).</span></td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>Vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).<br><span class="small">Python: Only for numbers passed as x (funnel.default).</span></td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>Vector with the corresponding sample sizes. Only relevant when passing a vector via x.<br><span class="small">Python: Only for numbers passed as x (funnel.default).</span></td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>Optional (boolean or numeric) vector to specify the subset of studies that should be included in the plot. Only relevant when passing a vector via x.<br><span class="small">Python: Only for numbers passed as x (funnel.default); numeric values are 1-based indices, as in R.</span></td></tr><tr data-args="yaxis" data-r="yaxis"><td><code>yaxis</code></td><td><code>yaxis</code></td><td><code>&quot;sei&quot;</code></td><td>Either &quot;sei&quot;, &quot;vi&quot;, &quot;seinv&quot;, &quot;vinv&quot;, &quot;ni&quot;, &quot;ninv&quot;, &quot;sqrtni&quot;, &quot;sqrtninv&quot;, &quot;lni&quot;, or &quot;wi&quot; to specify what values should be placed on the y-axis. See Details.</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits (a pair of numbers). If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits (a pair of numbers). If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>Title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>Title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>Optional vector with labels for the k studies. If unspecified, the function tries to extract study labels from x.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>5</code></td><td>The number of tick marks for the y-axis.</td></tr><tr data-args="at" data-r="at"><td><code>at</code></td><td><code>at</code></td><td><code>None</code></td><td>Position of the x-axis tick marks and corresponding labels. If unspecified, the function sets the tick mark positions and labels to some sensible values.</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>Optional function to transform the x-axis labels (e.g., atransf=numpy.exp; see also the transf_* functions). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function specified via atransf.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the tick mark labels of the x- and y-axis should be rounded. Can also be a pair of integers, the first for the x-axis, the second for the y-axis labels (e.g., digits=(2, 3)). If unspecified, the function tries to set the argument to some sensible values.<br><span class="small">Python: R distinguishes 2L (an integer: trailing zeros of the axis labels are dropped) from 2 (a double: they are kept), and Python makes the same distinction. When digits is not given, R&#x27;s integer defaults apply (zeros dropped). A plain Python int or float that you pass (digits=1) is read as R&#x27;s double and keeps the zeros (-1.0, -0.5, 0.0); a NumPy integer such as numpy.int32(1) is read as R&#x27;s 1L and drops them (-1, -0.5, 0). Only the axis labels are affected. This changes the labels of calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction.</span></td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>Numeric value between 0 and 100 to specify the level of the pseudo confidence interval region. For a fitted model (funnel.rma), None takes the value from the object (R: level=x$level). May also be a list of values to obtain multiple regions (for contour-enhanced funnel plots).</td></tr><tr data-args="addtau2" data-r="addtau2"><td><code>addtau2</code></td><td><code>addtau2</code></td><td><code>False</code></td><td>Whether the amount of heterogeneity should be accounted for when drawing the pseudo confidence interval region. Ignored when x is a meta-regression model and residuals are plotted. See Details.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;rstandard&quot;</code></td><td>Either &quot;rstandard&quot; or &quot;rstudent&quot; to specify whether the usual or deleted residuals should be used in creating the funnel plot when x is a meta-regression model.</td></tr><tr data-args="back" data-r="back"><td><code>back</code></td><td><code>back</code></td><td><code>None</code></td><td>Optional color of the plotting region background. None uses the default light gray.<br><span class="small">Python: R&#x27;s back=NULL (no background) has no Python equivalent yet.</span></td></tr><tr data-args="shade" data-r="shade"><td><code>shade</code></td><td><code>shade</code></td><td><code>None</code></td><td>Optional color of the pseudo confidence interval region. When level is a list of values, different shading colors can be specified for each region (a list of colors).</td></tr><tr data-args="hlines" data-r="hlines"><td><code>hlines</code></td><td><code>hlines</code></td><td><code>None</code></td><td>Optional color of the horizontal reference lines. None uses the default (white).</td></tr><tr data-args="refline" data-r="refline"><td><code>refline</code></td><td><code>refline</code></td><td><code>None</code></td><td>Numeric value to specify the location of the vertical reference line and where the pseudo confidence interval should be centered. None (the default) draws the line at the pooled estimate from an equal- or random-effects model and at zero for meta-regression models (in which case the residuals are plotted).<br><span class="small">Python: R&#x27;s refline=NULL (which suppresses the funnel) has no working Python equivalent yet; refline=float(&quot;nan&quot;) raises an error.</span></td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>3</code></td><td>Line type for the pseudo confidence interval region and the reference line, using R&#x27;s line type codes (3 = dotted). Can be a single value or a pair to specify the two line types separately.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>None</code></td><td>Plotting symbol for the estimates (R&#x27;s symbol codes). Can also be a vector of values.<br><span class="small">Python: funnel() accepts the argument, but the drawing always uses circles.</span></td></tr><tr data-args="pch_fill" data-r="pch.fill"><td><code>pch_fill</code></td><td><code>pch.fill</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> Plotting symbol for estimates filled in by the trim and fill method.<br><span class="small">Python: Not available in Python yet: objects created by trimfill cannot be plotted with funnel() yet.</span></td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>Border color of the points. Can also be a vector.</td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>Background color of open plot symbols. Can also be a vector. None uses a light gray.</td></tr><tr data-args="label" data-r="label"><td><code>label</code></td><td><code>label</code></td><td><code>False</code></td><td>Controls the labeling of the points: True or &quot;all&quot; labels all points, &quot;out&quot; labels points outside the pseudo confidence region, an integer n labels the n most extreme points. See Details.</td></tr><tr data-args="offset" data-r="offset"><td><code>offset</code></td><td><code>offset</code></td><td><code>0.4</code></td><td>Distance between the points and the corresponding labels.<br><span class="small">Python: funnel() accepts the argument; labels are placed at a fixed small distance from the points.</span></td></tr><tr data-args="legend" data-r="legend"><td><code>legend</code></td><td><code>legend</code></td><td><code>False</code></td><td>Whether a legend should be added to the plot (R also accepts a position keyword or a list).<br><span class="small">Python: Accepted, but funnel() does not draw a legend yet.</span></td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Extra keywords: refline2 (a second reference line with its own funnel), level2 (level for the second funnel), lty2 (its line type, default 3), and ci_res (number of points used to draw a curved region, default 1000). Other names raise an error.</td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A recorder object that stores the graphics calls.</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> If False, nothing is drawn and only the plot data are computed and returned (matplotlib is then not needed).</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into. If None, a new figure is created.</td></tr><tr data-args="measure" data-r=""><td><code>measure</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The effect size measure of the estimates (R takes it from attr(yi, &quot;measure&quot;)); used for the x-axis title. <span class="small">Only for numbers passed as x (funnel.default).</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>For equal- and random-effects models (i.e., models not involving moderators), the plot shows the effect size estimates on the x-axis against the corresponding standard errors (i.e., the square root of the sampling variances) on the y-axis. A vertical line indicates the pooled estimate based on the model (or at the value specified via the refline argument). A pseudo confidence interval region is drawn around this value with bounds equal to $\pm 1.96 \text{SE}$ (assuming level=95), where SE is the standard error value from the y-axis. If addtau2=True (only for models fitted with rma_uni), then the bounds of the pseudo confidence interval region are equal to $\pm 1.96 \sqrt{\text{SE}^2 + \hat{\tau}^2}$, where $\hat{\tau}^2$ is the amount of heterogeneity as estimated by the model.</p><p>The level argument can be an entire vector to highlight multiple pseudo confidence interval regions in the plot. The shade argument can be used to specify the corresponding colors (if unspecified, default colors are chosen). This way, one can draw contour-enhanced funnel plots (Peters et al., 2008).</p><p>For (mixed-effects) meta-regression models (i.e., models involving moderators), the plot shows the residuals on the x-axis against their corresponding standard errors. Either the usual or deleted residuals can be used for that purpose (set via the type argument). See rstandard and rstudent for more details on the different types of residuals.</p><p>With the atransf argument, the labels on the x-axis can be transformed with some suitable function. For example, when plotting log odds ratios, one could use atransf=numpy.exp to obtain a funnel plot with the values on the x-axis corresponding to the odds ratios. See also the transf_* functions for some other useful transformation functions in the context of a meta-analysis.</p><p>Instead of placing the standard errors on the y-axis, several other options are available by setting the yaxis argument to: &quot;vi&quot; for the sampling variances, &quot;seinv&quot; for the inverse of the standard errors, &quot;vinv&quot; for the inverse of the sampling variances, &quot;ni&quot; for the sample sizes, &quot;ninv&quot; for the inverse of the sample sizes, &quot;sqrtni&quot; for the square root of the sample sizes, &quot;sqrtninv&quot; for the inverse square root of the sample sizes, &quot;lni&quot; for the log of the sample sizes, and &quot;wi&quot; for the weights.</p><p>However, only when yaxis=&quot;sei&quot; (the default) will the pseudo confidence region have the expected (upside-down) funnel shape with straight lines. Also, when placing (a function of) the sample sizes or the weights on the y-axis, then the pseudo confidence region cannot be drawn. See Sterne and Egger (2001) for more details on the choice of the y-axis.</p><p>If the object passed to the function comes from the trimfill function, the studies that are filled in by the trim and fill method are also added to the funnel plot (in R, the symbol for these studies is set via pch.fill).</p><p>One can also directly pass a vector with estimates (via x) and the corresponding sampling variances (via vi), standard errors (via sei), and/or sample sizes (via ni) to funnel (the funnel.default method). By default, the vertical reference line is then drawn at zero.</p><p>The arguments back, shade, and hlines can be set to NULL to suppress the shading and the horizontal reference lines, and refline=NULL suppresses the funnel. Using the extra keyword refline2, one can also add a second reference line with a funnel to the plot (see the examples).</p><p>With the label argument, one can control whether points in the plot will be labeled. If label=&quot;all&quot; (or label=True), all points in the plot will be labeled. If label=&quot;out&quot;, points falling outside of the pseudo confidence region will be labeled. Finally, one can also set this argument to a numeric value (between 1 and k) to specify how many of the most extreme points should be labeled (e.g., with label=1 only the most extreme point is labeled, while with label=3, the most extreme, and the second and third most extreme points are labeled). With the offset argument, one can adjust the distance between the labels and the corresponding points.</p><p>Setting legend=TRUE adds a legend to the plot (a position keyword or a list with elements x, y, inset, bty, bg, studies, and show can also be given).</p>
```

## Note

```{raw} html
<p>Placing (a function of) the sample sizes on the y-axis (i.e., using yaxis=&quot;ni&quot;, &quot;ninv&quot;, &quot;sqrtni&quot;, &quot;sqrtninv&quot;, or &quot;lni&quot;) is only possible when information about the sample sizes is actually stored within the object passed to the function. That should automatically be the case when the estimates were computed with escalc or within the model fitting function. Otherwise, pass the sample sizes to rma_uni (for example rma_uni(yi, vi, ni=&quot;ni&quot;, data=dat)).</p><p>When using unweighted estimation, using yaxis=&quot;wi&quot; will place all points on a horizontal line. When directly passing a vector with the estimates to the function, yaxis=&quot;wi&quot; is equivalent to yaxis=&quot;vinv&quot;, except that the weights are expressed in percent.</p><p>For argument slab and when specifying vectors for arguments pch, col, and/or bg and when x is a fitted model, the variables specified are assumed to be of the same length as the data passed to the model fitting function. Any subsetting and removal of studies with missing values is automatically applied to the variables specified via these arguments.</p>
```

## Value

```{raw} html
<p>A data frame with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>The x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>The y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>slab</code></td><td><code>slab</code></td><td>The study labels.</td></tr></tbody></table><p>Note that the data frame is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Light, R. J., &amp; Pillemer, D. B. (1984). Summing up: The science of reviewing research. Cambridge, MA: Harvard University Press.</li><li>Peters, J. L., Sutton, A. J., Jones, D. R., Abrams, K. R., &amp; Rushton, L. (2008). Contour-enhanced meta-analysis funnel plots help distinguish publication bias from other causes of asymmetry. Journal of Clinical Epidemiology, 61(10), 991–996. <a href="https://doi.org/10.1016/j.jclinepi.2007.11.010">https://doi.org/10.1016/j.jclinepi.2007.11.010</a></li><li>Sterne, J. A. C., &amp; Egger, M. (2001). Funnel plots for detecting bias in meta-analysis: Guidelines on choice of axis. Journal of Clinical Epidemiology, 54(10), 1046–1055. <a href="https://doi.org/10.1016/s0895-4356(01)00377-8">https://doi.org/10.1016/s0895-4356(01)00377-8</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="../regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="../ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/funnel.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### copy BCG vaccine data into 'dat'
bcg = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

### fit random-effects model
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
res = rma("yi", "vi", data=dat, slab=slab)
D = dict(draw=False)

### draw a standard funnel plot
funnel(res, **D)

### show risk ratio values on x-axis (log scale)
funnel(res, atransf=np.exp, **D)

### label points outside of the pseudo confidence interval region
funnel(res, atransf=np.exp, label="out", **D)

### passing log risk ratios and sampling variances directly to the function
### note: same plot, except that the reference line is centered at zero
funnel(dat["yi"], dat["vi"], **D)
# Python: funnel() on plain vectors is funnel()

### the with() function can be used to avoid having to retype dat$... over and over
funnel(dat["yi"], dat["vi"], **D)
# Python: with() is not needed, the columns are passed directly

### can accomplish the same thing by setting refline=0
funnel(res, refline=0, **D)

### adjust the position of the x-axis labels, number of digits, and y-axis limits
funnel(res, atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2]), digits=3, ylim=(0, 0.8), **D)

### contour-enhanced funnel plot centered at 0 (see Peters et al., 2008)
funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, legend=True, **D)

### default shades are chosen if the argument is not specified
funnel(res, level=[90, 95, 99], refline=0, legend=True, **D)

### same, but show risk ratio values on the x-axis and some further adjustments
funnel(res, level=[90, 95, 99], digits=3, ylim=(0, 0.8), atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4, 8]), refline=0, legend=True, **D)

### same, but show confidence interval levels in the legend
funnel(res, level=[90, 95, 99], digits=3, ylim=(0, 0.8), atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4, 8]), refline=0, legend=dict(show="cis"), **D)

### illustrate the use of vectors for 'pch' and 'col'
res = rma("yi", "vi", data=dat, subset=np.arange(2, 11))   # R: subset=2:10 (numeric subsets are 1-based, as in R)
yi_ = np.asarray(dat["yi"], dtype=float); vi_ = np.asarray(dat["vi"], dtype=float)   # all 13 studies, as R does
funnel(res, pch=np.where(yi_ > -1, 19, 21), col=np.where(np.sqrt(vi_) > 0.3, "red", "blue"), **D)

### can add a second funnel via (undocumented) argument refline2
funnel(res, atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4]), digits=3, ylim=(0, 0.8), refline2=0, **D)

### mixed-effects model with absolute latitude in the model
res = rma("yi", "vi", mods="~ ablat", data=dat)
### funnel plot of the residuals
funnel(res, **D)

### simulate a large meta-analytic dataset (correlations with rho = 0.2)
### with no heterogeneity or publication bias; then try out different
### versions of the funnel plot

# Python: the package's R-compatible RNG (r_rng.py) only has runif/sample, no rnorm/rchisq, so numpy's generator is used;
# the simulated values cannot match R's (nothing numeric was recorded for these lines anyway)
rng = np.random.default_rng(1234)
def gencor(rhoi, ni):
    x1 = rng.normal(0, 1, ni); x2 = rng.normal(0, 1, ni)
    x3 = rhoi * x1 + np.sqrt(1 - rhoi ** 2) * x2
    return np.corrcoef(x1, x3)[0, 1]

k = 200   # number of studies to simulate
ni = np.round(rng.chisquare(2, k) * 20 + 20).astype(int)   # simulate sample sizes (skewed distribution)
ri = np.array([gencor(0.2, int(n)) for n in ni])   # simulate correlations

res = rma(measure="ZCOR", ri=ri, ni=ni, method="EE")   # use r-to-z transformed correlations
for key, ya in zip(("L84", "L85", "L86", "L87", "L88", "L89", "L90", "L91", "L92", "L93"),
                   ("sei", "vi", "seinv", "vinv", "ni", "ninv", "sqrtni", "sqrtninv", "lni", "wi")):
    funnel(res, yaxis=ya, **D)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/funnel.html#examples">the examples of the R help page <code>funnel</code></a>.</p>
```
