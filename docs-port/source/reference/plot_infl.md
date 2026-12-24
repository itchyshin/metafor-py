```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_infl`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;infl.rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_infl(</span><span class="sig-l">    x, plotinf=True, plotdfbs=False, dfbsnew=False, logcov=True, slab_style=1,</span><span class="sig-l">    las=0, pch=21, bg=None, bg_infl=None, col_na=None, draw=True, ax=None,</span><span class="sig-l">    **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_plot.py#L46-L177">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/influence.html">plot page <code>influence</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.infl.rma.uni().  ``x`` is the result of influence() for an rma.uni fit.  Records one trace; the
mfrow of every group of panels is kept in ``trace.groups`` ([(first record index, (nrow, ncol)), ...]) for the
renderer.</pre></details><h4 class="py-notes-h">Return value</h4><p>Draws the plots and returns the drawing record.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Function to plot objects of class &quot;infl.rma.uni&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'infl.rma.uni'
plot_infl(
    x, plotinf=True, plotdfbs=False, dfbsnew=False, logcov=True, slab_style=1,
    las=0, pch=21, bg=None, bg_infl=None, col_na=None, draw=True, ax=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;infl.rma.uni&quot; obtained with influence.<br><span class="small">Python: The result of influence(res) for an rma_uni fit (use metafor.uni_methods.influence, which keeps the entries the plot needs).</span></td></tr><tr data-args="plotinf" data-r="plotinf"><td><code>plotinf</code></td><td><code>plotinf</code></td><td><code>True</code></td><td>logical to specify whether the various case diagnostics should be plotted (the default is True). Can also be a vector of up to 8 integers to specify which plots to draw. See Details for the numbers corresponding to the various plots.<br><span class="small">Python: The plot numbers are 1 to 8 as in R (e.g., [1, 2, 3, 4]).</span></td></tr><tr data-args="plotdfbs" data-r="plotdfbs"><td><code>plotdfbs</code></td><td><code>plotdfbs</code></td><td><code>False</code></td><td>logical to specify whether the DFBETAS values should be plotted (the default is False). Can also be a vector of integers to specify for which coefficient(s) to plot the DFBETAS values.<br><span class="small">Python: Coefficient numbers start at 1 as in R.</span></td></tr><tr data-args="dfbsnew" data-r="dfbsnew"><td><code>dfbsnew</code></td><td><code>dfbsnew</code></td><td><code>False</code></td><td>logical to specify whether a new device should be opened for plotting the DFBETAS values (the default is False).</td></tr><tr data-args="logcov" data-r="logcov"><td><code>logcov</code></td><td><code>logcov</code></td><td><code>True</code></td><td>logical to specify whether the covariance ratios should be plotted on a log scale (the default is True).</td></tr><tr data-args="slab_style" data-r="slab.style"><td><code>slab_style</code></td><td><code>slab.style</code></td><td><code>1</code></td><td>integer to specify the style of the x-axis labels: 1 = study number, 2 = study label, 3 = abbreviated study label. Note that study labels, even when abbreviated, may be too long to fit in the margins.</td></tr><tr data-args="las" data-r="las"><td><code>las</code></td><td><code>las</code></td><td><code>0</code></td><td>integer between 0 and 3 to specify the alignment of the axis labels. The most useful alternative to 0 is 3, so that the x-axis labels are drawn vertical to the axis.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>21</code></td><td>plotting symbol to use. By default, an open circle is used.</td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>optional character string to specify the background color of open plotting symbols. If unspecified, gray is used by default.</td></tr><tr data-args="bg_infl" data-r="bg.infl"><td><code>bg_infl</code></td><td><code>bg.infl</code></td><td><code>None</code></td><td>optional character string to specify the background color when the point is considered influential. If unspecified, red is used by default.</td></tr><tr data-args="col_na" data-r="col.na"><td><code>col_na</code></td><td><code>col.na</code></td><td><code>None</code></td><td>optional character string to specify the color for lines connecting two points with missing values in between. If unspecified, a light shade of gray is used by default.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Recognised: minlength (for abbreviated labels, default 4), strict and layout (deprecated, ignored). Other names raise an error.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the figure (otherwise only the drawing record is built).</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>When plotinf=True, the function plots the (1) externally standardized residuals, (2) DFFITS values, (3) Cook&#x27;s distances, (4) covariance ratios, (5) leave-one-out τ² estimates, (6) leave-one-out (residual) heterogeneity test statistics, (7) hat values, and (8) weights. If plotdfbs=True, the DFBETAS values are also plotted either after confirming the page change (if dfbsnew=False) or on a separate device (if dfbsnew=True).</p><p>A case (which is typically synonymous with study) may be considered to be &#x27;influential&#x27; if at least one of the following is true: the absolute DFFITS value is larger than $3 \times \sqrt{p/(k-p)}$, where p is the number of model coefficients and k the number of cases; the lower tail area of a chi-square distribution with p degrees of freedom cut off by the Cook&#x27;s distance is larger than 50%; the hat value is larger than $3 \times (p/k)$; any DFBETAS value is larger than 1.</p><p>Cases which are considered influential with respect to any of these measures are indicated by the color specified for the bg_infl argument (the default is &quot;red&quot;).</p><p>The cut-offs described above are indicated in the plot with horizontal reference lines. In addition, on the plot of the externally standardized residuals, horizontal reference lines are drawn at -1.96, 0, and 1.96. On the plot of the covariance ratios, a horizontal reference line is drawn at 1. On the plot of leave-one-out τ² estimates, a horizontal reference line is drawn at the τ² estimate based on all cases. On the plot of leave-one-out (residual) heterogeneity test statistics, horizontal reference lines are drawn at the test statistic based on all cases and at k-p, the degrees of freedom of the test statistic. On the plot of the hat values, a horizontal reference line is drawn at p/k. Since the sum of the hat values is equal to p, the value p/k indicates equal hat values for all k cases. Finally, on the plot of weights, a horizontal reference line is drawn at 100/k, corresponding to the value for equal weights (in %) for all k cases. Note that all weights will automatically be equal to each other when using unweighted model fitting. Also, the hat values will be equal to the weights (except for their scaling) in models without moderators.</p><p>The chosen cut-offs are (somewhat) arbitrary. Substantively informed judgment should always be used when examining the influence of each case on the results.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112--125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.infl.rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_infl
from metafor import influence

### calculate log risk ratios and corresponding sampling variances
b = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(b["author"], b["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b, slab=slab)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)

### compute the diagnostics
inf = influence(res)

### plot the values
plot_infl(inf)

### show the abbreviated study labels on the x-axis (R: par(mar=c(8,4,4,2)) before, par(op) after)
### show the abbreviated study labels on the x-axis
plot_infl(inf, slab_style=3, las=3)

### select which plots to show
plot_infl(inf, plotinf=[1, 2, 3, 4])

### plot the DFBETAS values
plot_infl(inf, plotinf=False, plotdfbs=True)
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.infl.rma.uni</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 3 of the 17 are R errors, which Python also raised with the same text in 3 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>plot_infl (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>82</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>82 of the 82 compared R cases matched, 0 did not; 14 of the 82 are R errors, which Python also raised with the same text in 14; first comparison 82 of 82 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 82 of 82; the rerun of 13 December matched 82 of 82; the rerun of 16 December matched 82 of 82; the rerun of 17 December matched 82 of 82; the post-fix rerun matched 82 of 82. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_infl">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_infl(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.infl.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_infl.html"><code>plot_infl</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.infl.rma.uni</code>.</p>
<p>R help page: <a href="topics/plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
