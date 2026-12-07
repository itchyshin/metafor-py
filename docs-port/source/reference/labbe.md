```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `labbe`

```{raw} html
<p class="rd-title sig-summary">L&#x27;Abbe Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.labbe(</span><span class="sig-l">    x, xlim=None, ylim=None, lim=None, xlab=None, ylab=None, flip=False,</span><span class="sig-l">    ci=False, pi=False, grid=False, legend=False, add=None, to=None,</span><span class="sig-l">    transf=None, targs=None, pch=21, psize=None, plim=(0.5, 3.5), col=None,</span><span class="sig-l">    bg=None, lty=None, llim=None, addyi=True, addvi=True, draw=True, ax=None,</span><span class="sig-l">    **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/labbe_plot.py#L32-L310">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/labbe.html"><code>labbe</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/labbe.html">plot page <code>labbe</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: labbe() / labbe.rma().  Returns a dictionary of plot data (x, y, cex, pch, col, bg, ids, slab, trace, fig, ax, usr).
Further graphical arguments (e.g. ``main``, ``las``) are passed on to plot(), polygon(), box(), segments(),
lines() and points(), as R does with ``...``.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict-like table) with the components listed below, plus trace (the drawing record), fig and ax (the matplotlib figure and axes when draw=True) and usr (the plot region). In R the data frame is returned invisibly.</p></div>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li></ul>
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

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;labbe&quot;, matched: 17 of 18 recorded R cases and the record lists gaps (see the gap line); for the group &quot;labbe (returned plot data on every model class, edge inputs and named arguments)&quot;, matched: 91 of 104 recorded R cases and the record lists gaps (see the gap line); for the group &quot;labbe (one non-default value for each of the 22 formal arguments of R&#x27;s labbe.rma; each argument tried once on small data)&quot;, matched: 22 of 22 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>labbe</dd>
<dt>R reference cases</dt><dd>18</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 18 R cases matched, 1 did not; 3 of the 18 are R errors, which Python also raised with the same text in 3 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. l.legend.lty3: a fault in R that <code>metafor</code> for Python does not copy. labbe(pi=TRUE, ci=TRUE, legend=TRUE, lty=c(&#x27;solid&#x27;,&#x27;dashed&#x27;,&#x27;dotted&#x27;)): R builds the legend selection as c(lty != &#x27;blank&#x27; &amp; lty != 0, ci, pi), five elements for four entries, so its legend gets a fifth entry that is NA; <code>metafor</code> for Python draws R&#x27;s first four entries. Counted as failed under the rule &#x27;every recorded case matched&#x27;.. A second comparison with R (coverage tests of 4 December 2026) records differences that are not among these cases: labbe(pi=True, ci=True, legend=True): R&#x27;s legend has 5 entries, Python&#x27;s 4; the fifth entry in R is NA and comes from a fault in R&#x27;s own selection of the legend entries, which <code>metafor</code> for Python does not copy</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>labbe (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>104</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>91 of the 104 compared R cases matched, 13 did not; 46 of the 104 are R errors, which Python also raised with the same text in 45 (run on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); post-fix rerun of an earlier comparison of the same cases (984 of 1241 first, 1051 of 1241 after); not blind to fixes made before the run)</dd>
<dt>Unmatched, measured gap</dt><dd>13 case(s) did not match. 7 case(s) (grid/glZ/labbe, grid/glZZ/labbe, grid/gl13/labbe-ci-pi and 4 more of the same kind): undecided (not set aside, counted as unmatched): an rma_glmm (UM.FS) number differs by more than the kind B tolerance; R&#x27;s own value moves by a share of the gap (0.07 to 0.9) under a change of 1e-12 in one input, short of the rule; 4 case(s) (grid/gl13/labbe, grid/gl13/labbe-flip-grid, grid/glZ/labbe-ci-pi, named/labbe/legend-only/gl13): R numerical noise on an rma_glmm fit: under a change of 1e-12 in one input R&#x27;s own value moves by more than the gap to Python; 1 case(s) (grid/lsTIE/labbe): implementation difference: text difference at the fit: rma(yi, vi, scale = ~ x1) on the tied data stops on both sides, R with &quot;No missing values allowed in &#x27;alpha.init&#x27;.&quot;, <code>metafor</code> for Python with another message; 1 case(s) (named/labbe/legend-pi-ci-lty3/u13_DL): R fault, not copied: R fault not copied (known, py-plots l.legend.lty3): with lty of length 3 R&#x27;s legend selection has five elements for four entries, so R draws a fifth NA entry; <code>metafor</code> for Python draws four</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output is identical to the first run for all 1241 cases, and no implementation source file changed between the two runs. The 190 unmatched cases are 117 differences of the package (the same 117 as in the first comparison), 34 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. 406 arguments that are R expressions or functions were not compared. 22 error cases stop on both sides with different text, and they are counted as unmatched. Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); the rerun (1051 of 1241) was not checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; of the 117 differences of the package, 51 are a strict-argument design difference (an unknown argument and a na.action argument, which R ignores) and 11 are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. 2,251,016 numbers were compared in these cases. Post-fix rerun, not blind: the first comparison of the whole set matched 984 of 1241 cases; after the repair of three faults of the comparison script <code>metafor</code> for Python was run again and 1051 of 1241 matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<dl class="ev">
<dt>Group</dt><dd>labbe (one non-default value for each of the 22 formal arguments of R&#x27;s labbe.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 argument rows matched, 0 did not; previous run 22 of 22 (second run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); the first run is not used (its comparison script had a recording fault and was changed); the rules for this run were written before it, but their author had seen the first run&#x27;s results, so this run is not blind to them; post-fix rerun the same day of the Python side only against the same stored R results, tolerances and comparison script, not blind to the fixes)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run of the same design matched 694 of the 789 argument rows (68 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results, tolerances and comparison script, and 701 matched (61 differed, 13 rejected, 9 where R also stops, 5 not run). 11 rows changed from differs to matches (7 argument rows: radial arc.res, three anova.rma rows, cumul.rma.peto x, and the digits of permutest.rma.uni and permutest.rma.ls; and 4 default-call rows of anova.rma) and no row changed in the other direction (regressions: none). No row is classed as a difference of the package any more (7 in the previous run), but the classes of the 74 rows that still differ or are rejected were made by the comparison itself, are not agreement with R, and the unchanged rows keep the previous classification. What a match shows: in 572 of the 701 matches R&#x27;s own result changes with the argument; in 96 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows (R noise, R unstable, rounding-size, optimiser end point, owner decision, no R reference) were named after the comparison, from rules written before it for four of them; none of those rows is counted as a match. Of the 45 rows classed as R numerical noise, 40 meet the noise rule themselves and 5 (rma.glmm) inherit the class from the default call; only the 40 count as noise here. R also stops in 9 rows (7 are confint for a model class for which R has no method, and both sides stop with the same message); they are counted as not matched here and are not differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. Independent check, with caveats: the verifier&#x27;s own comparator reproduces every row, old and new (887 rows run), found no loosening, and found the package source unchanged during the run; the review of the source changes was partial (about 70 changed source files from several sessions). The 789 arguments include the 5 rows not run; the 887 rows run are the 784 argument rows run and the 103 default-call rows. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. Of the 22 matches, R&#x27;s own result changes with the argument in 21, and in 1 it does not (the row shows only that Python accepts the argument). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_labbe">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.labbe(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/labbe.html"><code>labbe</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/labbe.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/labbe.html"><code>labbe</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> labbe(pi=TRUE) for rma.mh fits stops in polygon()</p><p class="note-on-r"><strong>Note on R:</strong> labbe(psize=&lt;vector&gt;) stops when a study has no estimate</p><p class="note-on-r"><strong>Note on R:</strong> labbe.rma(): pi=TRUE on rma.mh fits</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/labbe.html"><code>labbe</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/labbe.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>labbe</code>, <code>labbe.rma</code>.</p>
<p>R help page: <a href="topics/labbe.html"><code>labbe</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
