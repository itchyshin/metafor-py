```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_gosh`

```{raw} html
<p class="rd-title sig-summary">Plot Method for gosh.rma Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_gosh(</span><span class="sig-l">    x, het=&quot;I2&quot;, pch=16, cex=None, out=None, col=None, alpha=None, border=None,</span><span class="sig-l">    xlim=None, ylim=None, xhist=True, yhist=True, hh=0.3, breaks=None,</span><span class="sig-l">    adjust=None, lwd=None, labels=None, draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/gosh_plot.py#L374-L600">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html"><code>plot.gosh.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/gosh.html">plot page <code>gosh</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.gosh.rma(): GOSH plot of the results of gosh().

For models without moderators: the scatterplot of the heterogeneity statistic against the pooled estimate
over all fitted subsets, with marginal histograms and kernel density estimates.  For models with
moderators: the scatterplot matrix (R&#x27;s ``pairs()``) of the heterogeneity statistic and the model
coefficients, with histograms and density estimates on the diagonal.

Parameters
----------
x : Gosh
    Result of ``gosh()``.
het : {&quot;I2&quot;, &quot;QE&quot;, &quot;H2&quot;, &quot;tau2&quot;, &quot;tau&quot;}
    Heterogeneity statistic to plot (&quot;I^2&quot;, &quot;H^2&quot; and &quot;tau^2&quot; are accepted too).
pch, cex : plotting symbol and its size (R&#x27;s default size is 0.5).
out : int, optional
    Number (1-based) of a study; subsets with and without it are drawn in two colors.
col : color (or two colors when ``out`` is given; default red and blue).
alpha : float or list
    Transparency of the points (default ``nrow ** -0.2``), the histograms (0.5) and the density lines (0.9).
border, xlim, ylim, xhist, yhist, hh, breaks, adjust, lwd, labels :
    As in R (``hh``: height of the histograms; ``breaks``, ``adjust``, ``lwd``: one value or one per margin).
trim : float, list, optional (keyword)
    Fraction of the subsets to trim from each tail before plotting: rows whose heterogeneity statistic or
    coefficient lies below the ``trim`` quantile or above the ``1 - trim`` quantile are dropped.  One value
    per plotted variable can be given, and a list of pairs gives separate lower and upper fractions.

Returns
-------
dictionary of plot data
    ``value`` is what R&#x27;s function returns (1, the value of the final ``layout(matrix(1))``, for models
    without moderators; None for the scatterplot matrix), plus ``trace`` with every graphics primitive in
    R&#x27;s order.  For the scatterplot matrix the trace holds the primitives of the diagonal panels followed
    by one ``pairs`` record (the plotted matrix, symbols, colors and labels).</pre></details><h4 class="py-notes-h">Return value</h4><p>A dict with &quot;value&quot; (1, as returned by R) and &quot;trace&quot; (the recorded plot calls); the figure is drawn when draw=True.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>This display is not available in Python yet; plot_gosh() currently raises an error for models with moderators.</li></ul></div>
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
<ul class="see-also"><li><a href="gosh.html"><code>gosh</code></a>: fit the model to all (or many) subsets of the studies</li></ul>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot_gosh (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>196</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>196 of the 196 compared R cases matched, 0 did not; 28 of the 196 are R errors, which Python also raised with the same text in 28; first comparison 139 of 196 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pl); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the first comparison matched 139 of 196; the previous rerun matched 176 of 196; the rerun of 7 December matched 176 of 196; the rerun of 13 December matched 195 of 196; the rerun of 15 December matched 195 of 196; the rerun of 17 December matched 196 of 196; the post-fix rerun matched 196 of 196. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 1,131,298 numbers were compared in these cases. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (addpoly/u13_DL/default-preddist-draws-dist, gosh/all/k6/u6_DL_m, gosh/all/k7/u7_DL_m, gosh/all/k8/u8_DL_m, gosh/all/k9/u9_DL_m, plotgosh/g7_DL_m/het-QE) and 1 to not matched (addpoly/u13_DL/rma-predstyle-shade-knha); the comparison as a whole now matches 1221 of its 1241 compared cases (1216 of 1241 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (addpoly/u13_DL/rma-predstyle-shade-knha) and none to not matched; the comparison as a whole now matches 1222 of its 1241 compared cases (1221 of 1241 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plotdat_plot_gosh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_gosh(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html"><code>plot.gosh.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.gosh.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_gosh.html"><code>plot_gosh</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> plot.gosh.rma(trim=) keeps the subsets with a missing value</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.gosh.rma.html"><code>plot.gosh.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.gosh.rma</code>.</p>
<p>R help page: <a href="topics/plot.gosh.rma.html"><code>plot.gosh.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
