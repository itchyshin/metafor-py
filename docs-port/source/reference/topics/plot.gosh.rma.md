---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `plot.gosh.rma`

```{raw} html
<p class="rd-title">Plot Method for gosh.rma Objects</p><p class="small">R help page <a href="plot.gosh.rma.html"><code>plot.gosh.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>plot.gosh.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../plot_gosh.html"><code>plot_gosh</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>A dict with &quot;value&quot; (1, as returned by R) and &quot;trace&quot; (the recorded plot calls); the figure is drawn when draw=True.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>This display is not available in Python yet; plot_gosh() currently raises an error for models with moderators.</li></ul></div>
```

## Description

```{raw} html
<p>Function to plot objects of class gosh.rma.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'gosh.rma'
plot_gosh(
    x, het="I2", pch=16, cex=None, out=None, col=None, alpha=None, border=None,
    xlim=None, ylim=None, xhist=True, yhist=True, hh=0.3, breaks=None,
    adjust=None, lwd=None, labels=None, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class gosh.rma obtained with gosh().</td></tr><tr data-args="het" data-r="het"><td><code>het</code></td><td><code>het</code></td><td><code>&quot;I2&quot;</code></td><td>string to specify the heterogeneity measure to plot. Either &quot;I2&quot;, &quot;H2&quot;, &quot;QE&quot;, &quot;tau2&quot;, or &quot;tau&quot; (the last two only for random/mixed-effects models).</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>16</code></td><td>plotting symbol to use. By default, a borderless filled circle is used (R symbol codes).</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>symbol expansion factor.</td></tr><tr data-args="out" data-r="out"><td><code>out</code></td><td><code>out</code></td><td><code>None</code></td><td>optional integer to specify the number of a study that may be a potential outlier. If specified, subsets containing the specified study are drawn in a different color than those not containing the study.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional string to specify the color of the points (if unspecified, points are drawn in black). When out is used, two colors should be specified (if unspecified, red is used for subsets containing the specified study and blue otherwise).</td></tr><tr data-args="alpha" data-r="alpha"><td><code>alpha</code></td><td><code>alpha</code></td><td><code>None</code></td><td>optional alpha transparency value for the points (0 means fully transparent and 1 means opaque). If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional string to specify the color of the borders of the histogram bars. Set to False to omit the borders.</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="xhist" data-r="xhist"><td><code>xhist</code></td><td><code>xhist</code></td><td><code>True</code></td><td>logical to specify whether a histogram should be drawn for the x-axis (the default is True).</td></tr><tr data-args="yhist" data-r="yhist"><td><code>yhist</code></td><td><code>yhist</code></td><td><code>True</code></td><td>logical to specify whether a histogram should be drawn for the y-axis (the default is True).</td></tr><tr data-args="hh" data-r="hh"><td><code>hh</code></td><td><code>hh</code></td><td><code>0.3</code></td><td>numeric value (or vector of two values) to adjust the height of the histogram(s). Must be between 0 and 1, but should not be too close to 0 or 1, as otherwise the plot cannot be drawn.</td></tr><tr data-args="breaks" data-r="breaks"><td><code>breaks</code></td><td><code>breaks</code></td><td><code>None</code></td><td>optional argument for choosing the (number of) breakpoints of the histogram(s), as in R&#x27;s hist().</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>None</code></td><td>optional argument for adjusting the bandwidth of the kernel density estimate(s) (values larger than 1 result in more smoothing), as in R&#x27;s density().</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>None</code></td><td>optional numeric value to specify the line width of the estimated densities. Set to 0 to omit the line(s).</td></tr><tr data-args="labels" data-r="labels"><td><code>labels</code></td><td><code>labels</code></td><td><code>None</code></td><td>optional argument to specify the x-axis and y-axis labels.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: The R argument trim and other graphical parameters are not available in Python yet.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Draw the figure with matplotlib; with False only the recorded plot calls are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Optional matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>For models without moderators, the function draws a scatter plot of the pooled estimates on the x-axis against the chosen measure of heterogeneity on the y-axis for the various subsets. Histograms of the respective distributions (with kernel density estimates superimposed) are shown in the margins (when xhist=True and yhist=True).</p><p>For models with moderators, R draws a scatter plot matrix (with the pairs() function) of the chosen measure of heterogeneity and each of the model coefficients, with histograms and kernel density estimates along the diagonal.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Olkin, I., Dahabreh, I. J., &amp; Trikalinos, T. A. (2012). GOSH - a graphical display of study heterogeneity. Research Synthesis Methods, 3(3), 214-223. <a href="https://doi.org/10.1002/jrsm.1053">https://doi.org/10.1002/jrsm.1053</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../gosh.html"><code>gosh</code></a>: fit the model to all (or many) subsets of the studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.gosh.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, gosh, plot
import numpy as np
from metafor import escalc, rma

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=load_dataset("dat.egger2001"))
### meta-analysis of all trials including ISIS-4 using an equal-effects model
res = rma("yi", "vi", data=dat, method="EE")

### fit FE model to all possible subsets (65535 models)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sav = gosh(res, progbar=False)

### create GOSH plot
### red points for subsets that include and blue points
### for subsets that exclude study 16 (the ISIS-4 trial)
plot(sav, out=16, breaks=100)
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html#examples">the examples of the R help page <code>plot.gosh.rma</code></a>.</p>
```
