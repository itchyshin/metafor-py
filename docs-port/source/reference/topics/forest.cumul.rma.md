---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `forest.cumul.rma`

```{raw} html
<p class="rd-title">Forest Plots (Method for &#x27;cumul.rma&#x27; Objects)</p><p class="small">R help page <a href="forest.cumul.rma.html"><code>forest.cumul.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/forest.cumul.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>forest.cumul.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../forest.html"><code>forest</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="forest.html"><code>forest</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>Draws the plot; returns the drawing record and the chosen values (in R, some information about the chosen values is returned invisibly).</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Function to create forest plots for objects of class &quot;cumul.rma&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'cumul.rma'
forest(
    x, annotate=True, header=True, xlim=None, alim=None, olim=None, ylim=None,
    at=None, steps=5, refline=0, digits=2, width=None, xlab=None, ilab=None,
    ilab_lab=None, ilab_xpos=None, ilab_pos=None, transf=None, atransf=None,
    targs=None, rows=None, efac=1, pch=15, psize=1, col=None, colci=None,
    shade=None, colshade=None, lty=None, fonts=None, cex=None, cex_lab=None,
    cex_axis=None, par_cex=1.0, mfrow=(1, 1), trace=None, draw=True, ax=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;cumul.rma&quot; obtained with cumul.</td></tr><tr data-args="annotate" data-r="annotate"><td><code>annotate</code></td><td><code>annotate</code></td><td><code>True</code></td><td>logical to specify whether annotations should be added to the plot (the default is True).</td></tr><tr data-args="header" data-r="header"><td><code>header</code></td><td><code>header</code></td><td><code>True</code></td><td>logical to specify whether column headings should be added to the plot (the default is True). Can also be a character vector to specify the left and right headings (or only the left one).</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>horizontal limits of the plot region. If unspecified, the function sets the horizontal plot limits to some sensible values.</td></tr><tr data-args="alim" data-r="alim"><td><code>alim</code></td><td><code>alim</code></td><td><code>None</code></td><td>the x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="olim" data-r="olim"><td><code>olim</code></td><td><code>olim</code></td><td><code>None</code></td><td>argument to specify observation limits. If unspecified, no limits are used.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>the y-axis limits of the plot. If unspecified, the function sets the y-axis limits to some sensible values. Can also be a single value to set the lower bound (while the upper bound is still set automatically).</td></tr><tr data-args="at" data-r="at"><td><code>at</code></td><td><code>at</code></td><td><code>None</code></td><td>position of the x-axis tick marks and corresponding labels. If unspecified, the function sets the tick mark positions/labels to some sensible values.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>5</code></td><td>the number of tick marks for the x-axis (the default is 5). Ignored when the positions are specified via the at argument.</td></tr><tr data-args="refline" data-r="refline"><td><code>refline</code></td><td><code>refline</code></td><td><code>0</code></td><td>numeric value to specify the location of the vertical &#x27;reference&#x27; line (the default is 0). The line can be suppressed by setting this argument to None or float(&quot;nan&quot;). Can also be a vector to add multiple lines.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>2</code></td><td>integer to specify the number of decimal places to which the annotations and tick mark labels of the x-axis should be rounded (the default is 2). Can also be a vector of two integers, the first to specify the number of decimal places for the annotations, the second for the x-axis labels. When specifying a NumPy integer (e.g., numpy.int32(2), the counterpart of R&#x27;s 2L), trailing zeros after the decimal mark are dropped for the x-axis labels. When specifying a plain Python number (e.g., 2 or 2.0, the counterpart of R&#x27;s 2), trailing zeros are retained.<br><span class="small">Python: R distinguishes 2L (an integer: trailing zeros of the axis labels are dropped) from 2 (a double: they are kept), and Python makes the same distinction. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int or float that you pass (digits=1) is read as R&#x27;s double and keeps the zeros (-1.0, -0.5, 0.0); a NumPy integer such as numpy.int32(1) is read as R&#x27;s 1L and drops them (-1, -0.5, 0). Only the axis labels are affected. This changes the labels of calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction.</span></td></tr><tr data-args="width" data-r="width"><td><code>width</code></td><td><code>width</code></td><td><code>None</code></td><td>optional integer to manually adjust the width of the columns for the annotations (either a single integer or a vector of the same length as the number of annotation columns).</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title. Can also be a vector of three/two values (to also/only add labels at the end points of the x-axis limits).</td></tr><tr data-args="ilab" data-r="ilab"><td><code>ilab</code></td><td><code>ilab</code></td><td><code>None</code></td><td>optional vector, matrix, or data frame providing additional information about the studies that should be added to the plot.</td></tr><tr data-args="ilab_lab" data-r="ilab.lab"><td><code>ilab_lab</code></td><td><code>ilab.lab</code></td><td><code>None</code></td><td>optional character vector with (column) labels for the variable(s) given via ilab.</td></tr><tr data-args="ilab_xpos" data-r="ilab.xpos"><td><code>ilab_xpos</code></td><td><code>ilab.xpos</code></td><td><code>None</code></td><td>optional numeric vector to specify the horizontal position(s) of the variable(s) given via ilab.</td></tr><tr data-args="ilab_pos" data-r="ilab.pos"><td><code>ilab_pos</code></td><td><code>ilab.pos</code></td><td><code>None</code></td><td>integer(s) (either 1, 2, 3, or 4) to specify the alignment of the variable(s) given via ilab (2 means right, 4 means left aligned). If unspecified, the default is to center the values.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the estimates and confidence interval bounds (e.g., transf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the x-axis labels and annotations (e.g., atransf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via transf or atransf.</td></tr><tr data-args="rows" data-r="rows"><td><code>rows</code></td><td><code>rows</code></td><td><code>None</code></td><td>optional vector to specify the rows (or more generally, the positions) for plotting the estimates. Can also be a single value to specify the row of the first estimate (the remaining estimates are then plotted below this starting row).</td></tr><tr data-args="efac" data-r="efac"><td><code>efac</code></td><td><code>efac</code></td><td><code>1</code></td><td>vertical expansion factor for confidence interval limits and arrows. The default value of 1 should usually work fine. Can also be a vector of two numbers, the first for CI limits, the second for arrows.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>15</code></td><td>plotting symbol to use for the estimates. By default, a filled square is used. Can also be a vector of values.</td></tr><tr data-args="psize" data-r="psize"><td><code>psize</code></td><td><code>psize</code></td><td><code>1</code></td><td>numeric value to specify the point sizes for the estimates (the default is 1). Can also be a vector of values.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the estimates. Can also be a vector.</td></tr><tr data-args="colci" data-r="colci"><td><code>colci</code></td><td><code>colci</code></td><td><code>None</code></td><td>optional character string to specify the color of the CI lines. Can also be a vector.</td></tr><tr data-args="shade" data-r="shade"><td><code>shade</code></td><td><code>shade</code></td><td><code>None</code></td><td>optional character string or a (logical or numeric) vector for shading rows of the plot.</td></tr><tr data-args="colshade" data-r="colshade"><td><code>colshade</code></td><td><code>colshade</code></td><td><code>None</code></td><td>optional argument to specify the color for the shading.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the confidence intervals. If unspecified, the function sets this to &quot;solid&quot; by default.</td></tr><tr data-args="fonts" data-r="fonts"><td><code>fonts</code></td><td><code>fonts</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional character string to specify the font for the study labels, annotations, and the extra information (if specified via ilab). If unspecified, the default font is used.<br><span class="small">Python: Not available in Python yet: the default font is always used.</span></td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>optional character and symbol expansion factor. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="cex_lab" data-r="cex.lab"><td><code>cex_lab</code></td><td><code>cex.lab</code></td><td><code>None</code></td><td>optional expansion factor for the x-axis title. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="cex_axis" data-r="cex.axis"><td><code>cex_axis</code></td><td><code>cex.axis</code></td><td><code>None</code></td><td>optional expansion factor for the x-axis labels. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Recognised: textpos, top, rowadj, annosym, xlabadj, xlabfont, at_lab, clim (same as olim); envelope and tabfig are accepted and ignored. Other names raise an error.</span></td></tr><tr data-args="par_cex" data-r=""><td><code>par_cex</code></td><td><em>not in R</em></td><td><code>1.0</code></td><td><strong>Python only.</strong> The value of R&#x27;s par(&quot;cex&quot;) used to size text and symbols.</td></tr><tr data-args="mfrow" data-r=""><td><code>mfrow</code></td><td><em>not in R</em></td><td><code>(1, 1)</code></td><td><strong>Python only.</strong> The panel layout R&#x27;s par(&quot;mfrow&quot;) would have; used for text sizing.</td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing drawing record to add to.</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the figure (otherwise only the drawing record is built and returned).</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The cumul function can be used to conduct a cumulative meta-analysis. Passing an object created by this function to forest() (or forest.cumul.rma) creates a cumulative forest plot that shows the pooled estimate with corresponding confidence interval bounds as one estimate at a time is added to the analysis.</p><p>See forest.rma and forest.default for further details on the purpose of the various arguments.</p>
```

## Note

```{raw} html
<p>The function sets some sensible values for the optional arguments, but it may be necessary to adjust these in certain circumstances.</p><p>The function actually returns some information about the chosen values together with the drawing record. Printing this information is useful as a starting point to customize the plot.</p><p>If the number of studies is quite large, the labels, annotations, and symbols may become quite small and impossible to read. Stretching the plot window vertically may then provide a more readable figure (one should call the function again after adjusting the window size, so that the label/symbol sizes can be properly adjusted). Also, the cex, cex_lab, and cex_axis arguments are then useful to adjust the symbol and text sizes.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits (i.e., the pooled estimates and confidence interval bounds cannot exceed those limits then).</p><p>The lty argument can also be a vector of two elements, the first for specifying the line type of the individual CIs (&quot;solid&quot; by default), the second for the line type of the horizontal line that is automatically added to the plot (&quot;solid&quot; by default; set to &quot;blank&quot; to remove it).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Chalmers, T. C., &amp; Lau, J. (1993). Meta-analytic stimulus for changes in clinical trials. Statistical Methods in Medical Research, 2(2), 161--172. <a href="https://doi.org/10.1177/096228029300200204">https://doi.org/10.1177/096228029300200204</a></li><li>Lau, J., Schmid, C. H., &amp; Chalmers, T. C. (1995). Cumulative meta-analysis of clinical trials builds evidence for exemplary medical care. Journal of Clinical Epidemiology, 48(1), 45--57. <a href="https://doi.org/10.1016/0895-4356(94)00106-z">https://doi.org/10.1016/0895-4356(94)00106-z</a></li><li>Lewis, S., &amp; Clarke, M. (2001). Forest plots: Trying to see the wood and the trees. British Medical Journal, 322(7300), 1479--1480. <a href="https://doi.org/10.1136/bmj.322.7300.1479">https://doi.org/10.1136/bmj.322.7300.1479</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li><li><a href="../cumul.html"><code>cumul</code></a>: cumulative meta-analysis, adding one study at a time</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/forest.cumul.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

from metafor import cumul
### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
res = rma("yi", "vi", data=dat, slab=slab)
### fit random-effects model
### draw cumulative forest plots
x = cumul(res, order=bcg["year"])
forest(x)
forest(x, xlim=(-4, 2.5), alim=(-2, 1), steps=7)
# Mantel-Haenszel
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
### draw cumulative forest plot
x = cumul(res, order=bcg["year"])
forest(x, xlim=(-4, 2.5), alim=(-2, 1), steps=7)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/forest.cumul.rma.html#examples">the examples of the R help page <code>forest.cumul.rma</code></a>.</p>
```
