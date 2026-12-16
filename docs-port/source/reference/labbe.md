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

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;labbe&quot;, matched: 17 of 18 recorded R cases and the record lists gaps (see the gap line); for the group &quot;labbe (returned plot data on every model class, edge inputs and named arguments)&quot;, matched: 103 of 104 recorded R cases and the record lists gaps (see the gap line); for the group &quot;labbe (one non-default value for each of the 22 formal arguments of R&#x27;s labbe.rma; each argument tried once on small data)&quot;, matched: 22 of 22 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>labbe</dd>
<dt>R reference cases</dt><dd>18</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 18 R cases matched, 1 did not; 3 of the 18 are R errors, which Python also raised with the same text in 3 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. l.legend.lty3: a fault in R that <code>metafor</code> for Python does not copy. labbe(pi=TRUE, ci=TRUE, legend=TRUE, lty=c(&#x27;solid&#x27;,&#x27;dashed&#x27;,&#x27;dotted&#x27;)): R builds the legend selection as c(lty != &#x27;blank&#x27; &amp; lty != 0, ci, pi), five elements for four entries, so its legend gets a fifth entry that is NA; <code>metafor</code> for Python draws R&#x27;s first four entries. Counted as failed under the rule &#x27;every recorded case matched&#x27;.. A second comparison with R (coverage tests of 4 December 2026) records differences that are not among these cases: labbe(pi=True, ci=True, legend=True): R&#x27;s legend has 5 entries, Python&#x27;s 4; the fifth entry in R is NA and comes from a fault in R&#x27;s own selection of the legend entries, which <code>metafor</code> for Python does not copy</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>labbe (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>104</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>103 of the 104 compared R cases matched, 1 did not; 46 of the 104 are R errors, which Python also raised with the same text in 46; first comparison 91 of 104 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. 1 case(s) (named/labbe/legend-pi-ci-lty3/u13_DL): R fault, not copied: R fault not copied: with lty of length 3 R&#x27;s legend selection has five elements for four entries, so R draws a fifth NA entry; <code>metafor</code> for Python draws four</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the first comparison matched 91 of 104; the previous rerun matched 91 of 104; the rerun of 7 December matched 91 of 104; the rerun of 13 December matched 92 of 104; the post-fix rerun matched 103 of 104. The counts of changes that follow are against the last earlier run named. 11 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 2,251,016 numbers were compared in these cases. State of the package at run time: the counts given here are from the rerun of 15 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local git commit d85341f4 (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>labbe (one non-default value for each of the 22 formal arguments of R&#x27;s labbe.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 argument rows matched, 0 did not; previous run 22 of 22 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 22 matched rows of this name, 22 return a result: R&#x27;s own result changes with the argument in 21, it does not in 1 (the row shows only that Python accepts the argument). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). </p>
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
