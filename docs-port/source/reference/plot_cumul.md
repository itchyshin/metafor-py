```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_cumul`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;cumul.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_cumul(</span><span class="sig-l">    x, yaxis=None, xlim=None, ylim=None, xlab=None, ylab=None, at=None,</span><span class="sig-l">    transf=None, atransf=None, targs=None, digits=None, cols=None, grid=True,</span><span class="sig-l">    pch=19, cex=1, lwd=2, draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/cumul_plot.py#L208-L303">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html"><code>plot.cumul.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.cumul.rma().  Returns the data frame R returns (estim, yval, col) plus ``trace``.  Further graphics
arguments are passed on to plot(), axis(), segments(), points() and box(), as through R&#x27;s ``...``.</pre></details><h4 class="py-notes-h">Return value</h4><p>Draws the plot (when draw=True) and returns the data that R returns invisibly (estim, yval, col) together with the drawing instructions (trace).</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>estim</code></td><td><code>estim</code></td><td>the (possibly transformed) pooled estimates plotted on the x-axis.</td></tr><tr><td><code>yval</code></td><td><code>yval</code></td><td>the heterogeneity values plotted on the y-axis.</td></tr><tr><td><code>col</code></td><td><code>col</code></td><td>the colors used for the points.</td></tr><tr><td><code>trace</code></td><td><code></code></td><td>the drawing instructions.</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The example uses cumul() to make the object passed to plot_cumul.</p></div>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>forest.cumul, plot.cumul and the cumul list</dd>
<dt>R reference cases</dt><dd>35</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>35 of the 35 R cases matched, 0 did not; 7 of the 35 are R errors, which Python also raised with the same text in 7 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>plot_cumul (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>71</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>71 of the 71 compared R cases matched, 0 did not; 2 of the 71 are R errors, which Python also raised with the same text in 2; first comparison 46 of 71 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pl); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the first comparison matched 46 of 71; the previous rerun matched 46 of 71; the rerun of 7 December matched 46 of 71; the rerun of 13 December matched 71 of 71; the rerun of 15 December matched 71 of 71; the rerun of 17 December matched 71 of 71; the post-fix rerun matched 71 of 71. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 73,205 numbers were compared in these cases. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (addpoly/u13_DL/default-preddist-draws-dist, gosh/all/k6/u6_DL_m, gosh/all/k7/u7_DL_m, gosh/all/k8/u8_DL_m, gosh/all/k9/u9_DL_m, plotgosh/g7_DL_m/het-QE) and 1 to not matched (addpoly/u13_DL/rma-predstyle-shade-knha); the comparison as a whole now matches 1221 of its 1241 compared cases (1216 of 1241 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (addpoly/u13_DL/rma-predstyle-shade-knha) and none to not matched; the comparison as a whole now matches 1222 of its 1241 compared cases (1221 of 1241 before; skipped cases and rows not run are not counted). </p>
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
