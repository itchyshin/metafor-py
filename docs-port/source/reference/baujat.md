```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `baujat`

```{raw} html
<p class="rd-title sig-summary">Baujat Plots for Fitted Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.baujat(</span><span class="sig-l">    x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol=&quot;ids&quot;,</span><span class="sig-l">    grid=True, progbar=False, draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/baujat_plot.py#L52-L161">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/baujat.html"><code>baujat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/baujat.html">plot page <code>baujat</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: baujat() / baujat.rma(): Baujat plot of rma.uni, rma.mh and rma.peto fits.

Each study is plotted at its squared Pearson residual (its contribution to the heterogeneity statistic)
against its influence on the fitted value (from the model refitted without the study).  rma.mh fits of
incidence rate ratios / differences are refitted from the events and person-times, the others from the
2x2 table counts.

Parameters
----------
x : fitted model (rma.uni, rma.mh or rma.peto).
xlim, ylim : pair of float, optional
xlab, ylab : str, optional
cex : float, optional
    Symbol / text expansion factor (default 0.8).
symbol : &quot;ids&quot;, &quot;slab&quot;, or plotting symbol(s)
    What to show at each point: study ids (default), study labels, or symbols (one, or one per study of
    the original dataset).
grid : bool or color
    Whether to add a grid (a color name also sets its color).
**ddd
    Further graphical arguments (e.g. ``main``, ``col``, ``las``), passed on to plot(), box(), points() and
    text() as R does with ``...``.
progbar : bool
    Accepted as in R (default False).  R shows a progress bar only in interactive sessions; none is
    shown here.

Returns
-------
dictionary of plot data with x, y, ids, slab (R&#x27;s invisible data frame), trace, fig, ax, usr.</pre></details><h4 class="py-notes-h">Note</h4><p>For rma_mh fits with person-time measures (IRR, IRD), the plot is not available in Python yet.</p><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict) with the columns of R&#x27;s (invisibly returned) data frame, plus the drawing record and, when drawn, the matplotlib figure and axes.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>trace</code></td><td><code></code></td><td>the recorded drawing primitives (native-only).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>All R examples are translated.</p></div>
```

## Description

```{raw} html
<p>Function to create Baujat plots for fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

baujat(
    x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol="ids",
    grid=True, progbar=False, draw=True, ax=None, **ddd
)
# S3 method for class 'rma'
baujat(
    x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol="ids",
    grid=True, progbar=False, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model (R class &quot;rma&quot;).<br><span class="small">Python: An RmaUni, RmaMh or RmaPeto fit.</span></td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>symbol/character expansion factor.</td></tr><tr data-args="symbol" data-r="symbol"><td><code>symbol</code></td><td><code>symbol</code></td><td><code>&quot;ids&quot;</code></td><td>either an integer to specify the pch value (i.e., plotting symbol), or &quot;slab&quot; to plot the study labels, or &quot;ids&quot; (the default) to plot the study id numbers.</td></tr><tr data-args="grid" data-r="grid"><td><code>grid</code></td><td><code>grid</code></td><td><code>True</code></td><td>logical to specify whether a grid should be added to the plot. Can also be a color name.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown (the default is False).<br><span class="small">Python: Not available in Python yet; no progress bar is shown.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No further keywords are accepted.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Logical: whether to render the figure.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Where to draw. <span class="small">A matplotlib Axes.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model specified via x must be a model fitted with either the rma_uni, rma_mh, or rma_peto functions.</p><p>Baujat et al. (2002) proposed a diagnostic plot to detect sources of heterogeneity in meta-analytic data. The plot shows the contribution of each study to the overall Q-test statistic for heterogeneity on the x-axis versus the influence of each study (defined as the standardized squared difference between the overall estimate based on an equal-effects model with and without the study included in the model fitting) on the y-axis. The same type of plot can be produced by first fitting an equal-effects model with either the rma_uni (using method=&quot;EE&quot;), rma_mh, or rma_peto functions and then passing the fitted model object to the baujat function.</p><p>For models fitted with the rma_uni function (which may be random-effects or mixed-effects meta-regressions models), the idea underlying this type of plot can be generalized as described by Viechtbauer (2021): The x-axis then corresponds to the squared Pearson residual of a study, while the y-axis corresponds to the standardized squared difference between the predicted/fitted value for the study with and without the study included in the model fitting.</p><p>By default, the points plotted are the study id numbers, but one can also plot the study labels by setting symbol=&quot;slab&quot; (if study labels are available within the model object) or one can specify a plotting symbol via the symbol argument (a pch number).</p>
```

## Value

```{raw} html
<p>A data frame with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>ids</code></td><td><code>ids</code></td><td>the study id numbers.</td></tr><tr><td><code>slab</code></td><td><code>slab</code></td><td>the study labels.</td></tr></tbody></table><p>Note that the data frame is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Baujat, B., Mahe, C., Pignon, J.-P., &amp; Hill, C. (2002). A graphical method for exploring heterogeneity in meta-analyses: Application to a meta-analysis of 65 trials. Statistics in Medicine, 21(18), 2641-2652. <a href="https://doi.org/10.1002/sim.1221">https://doi.org/10.1002/sim.1221</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/baujat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import rma, baujat

### copy data from Pignon et al. (2000) into 'dat'
dat = load_dataset("dat.pignon2000")

### calculate estimated log hazard ratios and sampling variances
OmE = np.asarray(dat["OmE"], float)
V = np.asarray(dat["V"], float)
yi = OmE / V
vi = 1 / V

### meta-analysis based on all 65 trials
res = rma(yi, vi, method="EE", slab=np.asarray(dat["trial"], dtype=object))

### create Baujat plot
baujat(res)

### some variations of the plotting symbol
baujat(res, symbol=19)
baujat(res, symbol="slab")

### label only a selection of the more 'extreme' points
sav = baujat(res, symbol=19, xlim=(0, 20))
x = np.asarray(sav["x"], float)
y = np.asarray(sav["y"], float)
keep = (x >= 10) | (y >= 0.10)
sav["trace"].text(x[keep], y[keep], np.asarray(sav["slab"], dtype=object)[keep], pos=1, cex=0.8)
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>baujat</dd>
<dt>R reference cases</dt><dd>15</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>15 of the 15 R cases matched, 0 did not; 1 of the 15 are R errors, which Python also raised with the same text in 1 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid option) in baujat</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 7 per-function groups that replace the group &quot;na.action paths in the plot functions&quot; (22 of 22 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>baujat (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>63</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>63 of the 63 compared R cases matched, 0 did not; 32 of the 63 are R errors, which Python also raised with the same text in 32; first comparison 62 of 63 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pl); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the first comparison matched 62 of 63; the previous rerun matched 62 of 63; the rerun of 7 December matched 62 of 63; the rerun of 13 December matched 63 of 63; the rerun of 15 December matched 63 of 63; the rerun of 17 December matched 63 of 63; the post-fix rerun matched 63 of 63. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 2,758 numbers were compared in these cases. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (addpoly/u13_DL/default-preddist-draws-dist, gosh/all/k6/u6_DL_m, gosh/all/k7/u7_DL_m, gosh/all/k8/u8_DL_m, gosh/all/k9/u9_DL_m, plotgosh/g7_DL_m/het-QE) and 1 to not matched (addpoly/u13_DL/rma-predstyle-shade-knha); the comparison as a whole now matches 1221 of its 1241 compared cases (1216 of 1241 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (addpoly/u13_DL/rma-predstyle-shade-knha) and none to not matched; the comparison as a whole now matches 1222 of its 1241 compared cases (1221 of 1241 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>baujat (one non-default value for each of the 10 formal arguments of R&#x27;s baujat.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>10</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 10 argument rows matched, 0 did not; previous run 10 of 10 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 10 matched rows of this name, 10 return a result: R&#x27;s own result changes with the argument in 8, it does not in 2 (the row shows only that Python accepts the argument). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_baujat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.baujat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/baujat.html"><code>baujat</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/baujat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/baujat.html"><code>baujat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/baujat.html"><code>baujat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/baujat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>baujat</code>, <code>baujat.rma</code>.</p>
<p>R help page: <a href="topics/baujat.html"><code>baujat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
