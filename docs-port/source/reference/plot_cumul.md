```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_cumul`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;cumul.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_cumul(</span><span class="sig-l">    x, yaxis=None, xlim=None, ylim=None, xlab=None, ylab=None, at=None,</span><span class="sig-l">    transf=None, atransf=None, targs=None, digits=None, cols=None, grid=True,</span><span class="sig-l">    pch=19, cex=1, lwd=2, draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/cumul_plot.py#L200-L285">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html"><code>plot.cumul.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.cumul.rma().  Returns the data frame R returns (estim, yval, col) plus ``trace``.</pre></details><h4 class="py-notes-h">Return value</h4><p>Draws the plot (when draw=True) and returns the data that R returns invisibly (estim, yval, col) together with the drawing instructions (trace).</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>estim</code></td><td><code>estim</code></td><td>the (possibly transformed) pooled estimates plotted on the x-axis.</td></tr><tr><td><code>yval</code></td><td><code>yval</code></td><td>the heterogeneity values plotted on the y-axis.</td></tr><tr><td><code>col</code></td><td><code>col</code></td><td>the colors used for the points.</td></tr><tr><td><code>trace</code></td><td><code></code></td><td>the drawing instructions.</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The example uses cumul() to make the object passed to plot_cumul.</p></div>
```

## Description

```{raw} html
<p>Function to plot objects of class &quot;cumul.rma&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'cumul.rma'
plot_cumul(
    x, yaxis=None, xlim=None, ylim=None, xlab=None, ylab=None, at=None,
    transf=None, atransf=None, targs=None, digits=None, cols=None, grid=True,
    pch=19, cex=1, lwd=2, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;cumul.rma&quot; obtained with cumul.<br><span class="small">Python: The result of cumul(res, order=...).</span></td></tr><tr data-args="yaxis" data-r="yaxis"><td><code>yaxis</code></td><td><code>yaxis</code></td><td><code>None</code></td><td>Either &quot;tau2&quot;, &quot;tau&quot;, &quot;I2&quot;, or &quot;H2&quot; to specify what values should be placed on the y-axis. See &#x27;Details&#x27;.<br><span class="small">Python: None means &quot;tau2&quot; for random-effects models and &quot;I2&quot; otherwise.</span></td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.<br><span class="small">Python: A pair of numbers.</span></td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.<br><span class="small">Python: A pair of numbers.</span></td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>Title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>Title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="at" data-r="at"><td><code>at</code></td><td><code>at</code></td><td><code>None</code></td><td>Position of the x-axis tick marks and corresponding labels. If unspecified, the function sets the tick mark positions/labels to some sensible values.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional argument to specify a function to transform the pooled estimates (e.g., transf=exp). If unspecified, no transformation is used.<br><span class="small">Python: A callable, for example np.exp.</span></td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>Optional argument to specify a function to transform the x-axis labels (e.g., atransf=exp). If unspecified, no transformation is used.<br><span class="small">Python: Use either transf or atransf, not both.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function specified via transf or atransf.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the tick mark labels of the x- and y-axis should be rounded. Can also be a vector of two integers, the first to specify the number of decimal places for the x-axis, the second for the y-axis labels (e.g., digits=c(2,3)). If unspecified, the function tries to set the argument to some sensible values.<br><span class="small">Python: An int or a pair such as (2, 3). R distinguishes 2L (an integer: trailing zeros of the axis labels are dropped) from 2 (a double: they are kept), and Python makes the same distinction. When digits is not given, R&#x27;s integer defaults apply (zeros dropped). A plain Python int or float that you pass (digits=1) is read as R&#x27;s double and keeps the zeros (-1.0, -0.5, 0.0); a NumPy integer such as numpy.int32(1) is read as R&#x27;s 1L and drops them (-1, -0.5, 0). Only the axis labels are affected. This changes the labels of calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction.</span></td></tr><tr data-args="cols" data-r="cols"><td><code>cols</code></td><td><code>cols</code></td><td><code>None</code></td><td>Vector with two or more colors for visualizing the order of the cumulative results.<br><span class="small">Python: A list of color names.</span></td></tr><tr data-args="grid" data-r="grid"><td><code>grid</code></td><td><code>grid</code></td><td><code>True</code></td><td>Logical to specify whether a grid should be added to the plot. Can also be a color name.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>19</code></td><td>Plotting symbol to use. By default, a filled circle is used.<br><span class="small">Python: R&#x27;s symbol codes.</span></td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>1</code></td><td>Symbol expansion factor.</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>2</code></td><td>Line width.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Accepts addgrid (same as grid) and at_lab (labels for the at positions); other names raise an error. Further R graphics parameters are not available in Python yet.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Draw the plot with matplotlib. With False, only the drawing instructions and the data are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into; a new figure is used when None.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to visualize the results from a cumulative meta-analysis as obtained with the cumul function.</p><p>The plot shows the pooled estimate on the x-axis and some measure of heterogeneity on the y-axis in the cumulative order of the results in the &quot;cumul.rma&quot; object. By default, $\tau^2$ is shown on the y-axis for a random-effects model and $I^2$ otherwise, but one can also use argument yaxis to specify the measure of heterogeneity to place on the y-axis.</p><p>The color gradient of the points/lines indicates the order of the cumulative results (by default, light gray at the beginning, dark gray at the end). A different set of colors can be chosen via the cols argument.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="cumul.html"><code>cumul</code></a>: cumulative meta-analysis, adding one study at a time</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.cumul.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_cumul
from metafor import cumul

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### random-effects model
res = rma("yi", "vi", data=dat)

### cumulative meta-analysis (in the order of publication year)
sav = cumul(res, order=dat["year"])

### plot of the pooled estimates and tau^2 over time
plot_cumul(sav)

### illustrate some other plot options
plot_cumul(sav, yaxis="I2", ylim=[0, 100], transf=np.exp, xlim=[0.25, 0.55], lwd=5, cex=1.5, cols=["green", "blue", "red"])
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html#examples">the examples of the R help page <code>plot.cumul.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;forest.cumul, plot.cumul and the cumul list&quot;, matched: 29 of 29 recorded R cases and the record lists gaps (see the gap line); for the group &quot;na.action paths (exclude, pass, fail, invalid) in the plot functions&quot;, matched: 22 of 22 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>forest.cumul, plot.cumul and the cumul list</dd>
<dt>R reference cases</dt><dd>29</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>29 of the 29 R cases matched, 0 did not; 6 of the 29 are R errors, which Python also raised with the same text in 6 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run. A second comparison with R (coverage tests of 4 December 2026) records differences that are not among these cases: plot_cumul(yaxis=&#x27;tau&#x27;, cols=...): one colour of the ramp differs from R by 1 in one hex digit; forest.cumul.rma ignores tabfig, which R&#x27;s forest.cumul.rma() applies</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid) in the plot functions</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 2 of the 22 are R errors, which Python also raised with the same text in 2 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_cumul">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_cumul(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html"><code>plot.cumul.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.cumul.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_cumul.html"><code>plot_cumul</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.cumul.rma.html"><code>plot.cumul.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.cumul.rma</code>.</p>
<p>R help page: <a href="topics/plot.cumul.rma.html"><code>plot.cumul.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
