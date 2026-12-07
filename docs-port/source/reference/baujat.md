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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/baujat.html#examples">the examples of the R help page <code>baujat</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;baujat (returned plot data on every model class, edge inputs and named arguments)&quot;, matched: 62 of 63 recorded R cases and the record lists gaps (see the gap line); for the group &quot;baujat&quot;, matched: 15 of 15 recorded R cases; for the group &quot;na.action paths (exclude, pass, fail, invalid option) in baujat&quot;, matched: 2 of 2 recorded R cases; for the group &quot;baujat (one non-default value for each of the 10 formal arguments of R&#x27;s baujat.rma; each argument tried once on small data)&quot;, matched: 10 of 10 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>baujat (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>63</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>62 of the 63 compared R cases matched, 1 did not; 32 of the 63 are R errors, which Python also raised with the same text in 31 (run on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); post-fix rerun of an earlier comparison of the same cases (984 of 1241 first, 1051 of 1241 after); not blind to fixes made before the run)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. 1 case(s) (grid/lsTIE/baujat): implementation difference: text difference at the fit: rma(yi, vi, scale = ~ x1) on the tied data stops on both sides, R with &quot;No missing values allowed in &#x27;alpha.init&#x27;.&quot;, <code>metafor</code> for Python with another message</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output is identical to the first run for all 1241 cases, and no implementation source file changed between the two runs. The 190 unmatched cases are 117 differences of the package (the same 117 as in the first comparison), 34 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. 406 arguments that are R expressions or functions were not compared. 22 error cases stop on both sides with different text, and they are counted as unmatched. Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); the rerun (1051 of 1241) was not checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; of the 117 differences of the package, 51 are a strict-argument design difference (an unknown argument and a na.action argument, which R ignores) and 11 are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. 2,758 numbers were compared in these cases. Post-fix rerun, not blind: the first comparison of the whole set matched 984 of 1241 cases; after the repair of three faults of the comparison script <code>metafor</code> for Python was run again and 1051 of 1241 matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<dl class="ev">
<dt>Group</dt><dd>baujat</dd>
<dt>R reference cases</dt><dd>15</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>15 of the 15 R cases matched, 0 did not; 1 of the 15 are R errors, which Python also raised with the same text in 1 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid option) in baujat</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 7 per-function groups that replace the group &quot;na.action paths in the plot functions&quot; (22 of 22 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>baujat (one non-default value for each of the 10 formal arguments of R&#x27;s baujat.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>10</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 10 argument rows matched, 0 did not; previous run 10 of 10 (second run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); the first run is not used (its comparison script had a recording fault and was changed); the rules for this run were written before it, but their author had seen the first run&#x27;s results, so this run is not blind to them; post-fix rerun the same day of the Python side only against the same stored R results, tolerances and comparison script, not blind to the fixes)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run of the same design matched 694 of the 789 argument rows (68 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results, tolerances and comparison script, and 701 matched (61 differed, 13 rejected, 9 where R also stops, 5 not run). 11 rows changed from differs to matches (7 argument rows: radial arc.res, three anova.rma rows, cumul.rma.peto x, and the digits of permutest.rma.uni and permutest.rma.ls; and 4 default-call rows of anova.rma) and no row changed in the other direction (regressions: none). No row is classed as a difference of the package any more (7 in the previous run), but the classes of the 74 rows that still differ or are rejected were made by the comparison itself, are not agreement with R, and the unchanged rows keep the previous classification. What a match shows: in 572 of the 701 matches R&#x27;s own result changes with the argument; in 96 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows (R noise, R unstable, rounding-size, optimiser end point, owner decision, no R reference) were named after the comparison, from rules written before it for four of them; none of those rows is counted as a match. Of the 45 rows classed as R numerical noise, 40 meet the noise rule themselves and 5 (rma.glmm) inherit the class from the default call; only the 40 count as noise here. R also stops in 9 rows (7 are confint for a model class for which R has no method, and both sides stop with the same message); they are counted as not matched here and are not differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. Independent check, with caveats: the verifier&#x27;s own comparator reproduces every row, old and new (887 rows run), found no loosening, and found the package source unchanged during the run; the review of the source changes was partial (about 70 changed source files from several sessions). The 789 arguments include the 5 rows not run; the 887 rows run are the 784 argument rows run and the 103 default-call rows. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. Of the 10 matches, R&#x27;s own result changes with the argument in 8, and in 2 it does not (the row shows only that Python accepts the argument). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plotdat_baujat">this group on the Verification page</a>.</p>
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
