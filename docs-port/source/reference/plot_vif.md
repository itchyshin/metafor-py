```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_vif`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;vif.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_vif(</span><span class="sig-l">    x, breaks=&quot;Scott&quot;, freq=False, col=None, border=None, col_out=None,</span><span class="sig-l">    col_density=None, trim=0, adjust=1, lwd=(2, 0), draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L633-L751">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html"><code>plot.vif.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Plot the distributions of the simulated VIFs from :func:`vif` (``sim=True``).

R: ``plot.vif.rma()``.  One histogram per (G)VIF of the values obtained when the moderators are randomly
permuted, with the bars at or beyond the observed (G)VIF shaded and the observed value marked by a dashed line
(``lwd[0]``; an arrow when it lies beyond the x-axis limit); ``lwd[1] &gt; 0`` adds a kernel density estimate.

Parameters
----------
x : vif result
    Object of class &quot;vif.rma&quot; holding ``vifs``, ``vif`` (with ``m``), ``names`` and the simulation matrix
    ``sim`` (one column per (G)VIF); for location-scale models, ``beta`` and ``alpha`` parts.
breaks, freq, col, border, col_out, col_density, trim, adjust, lwd :
    As for :func:`plot_permutest` (``lwd`` = widths of the observed-value line and of the density curve).
draw : bool
    Render with matplotlib.
**ddd
    R&#x27;s ``...`` (``mainadd``, ``setmfrow``, ``tail``; other graphical arguments are recorded).

Returns
-------
dictionary of plot data
    ``trace``, ``usr``, and ``fig`` / ``ax`` when drawn.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with the plot records (trace), the plot limits (usr), and fig / ax when drawn. (R returns nothing.)</p></div>
```

## Description

```{raw} html
<p>Plot method for the results of vif (R class &quot;vif.rma&quot;) with simulated distributions.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'vif.rma'
plot_vif(
    x, breaks="Scott", freq=False, col=None, border=None, col_out=None,
    col_density=None, trim=0, adjust=1, lwd=(2, 0), draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;vif.rma&quot; obtained with vif (with sim=TRUE in R).<br><span class="small">Python: vif(sim=True) is not available in Python yet, so the simulated distributions must come from elsewhere (for example an object exported from R).</span></td></tr><tr data-args="breaks" data-r="breaks"><td><code>breaks</code></td><td><code>breaks</code></td><td><code>&quot;Scott&quot;</code></td><td>the method for determining (or the number of, or the vector of) breakpoints of the histograms, as for R&#x27;s hist.</td></tr><tr data-args="freq" data-r="freq"><td><code>freq</code></td><td><code>freq</code></td><td><code>False</code></td><td>logical to specify whether frequencies (if true) or probability densities should be plotted.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the histogram bars.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional character string to specify the color of the borders around the bars.</td></tr><tr data-args="col_out" data-r="col.out"><td><code>col_out</code></td><td><code>col.out</code></td><td><code>None</code></td><td>optional character string to specify the color of the bars that are more extreme than the observed (G)VIF value (the default is a semi-transparent shade of red).</td></tr><tr data-args="col_density" data-r="col.density"><td><code>col_density</code></td><td><code>col.density</code></td><td><code>None</code></td><td>optional character string to specify the color of the kernel density estimate of the distribution that is superimposed on top of the histogram (the default is blue).</td></tr><tr data-args="trim" data-r="trim"><td><code>trim</code></td><td><code>trim</code></td><td><code>0</code></td><td>the fraction (up to 0.5) of observations to be trimmed from the upper tail of each distribution before its histogram is plotted.</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>1</code></td><td>numeric value for adjusting the bandwidth of the kernel density estimate (as for R&#x27;s density).</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>(2, 0)</code></td><td>numeric vector to specify the width of the vertical lines corresponding to the value of the observed (G)VIFs and of the density estimate (note: by default, the density estimate has a line width of 0 and is therefore not plotted).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (mainadd, setmfrow, tail; other graphical arguments are recorded).</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the plot with matplotlib.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw on.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function plots the distribution of each (G)VIF as simulated under independence as a histogram.</p><p>Arguments breaks, freq, col, and border are used as in R&#x27;s hist function for the plotting.</p><p>Argument trim can be used to trim away a certain fraction of observations from the upper tail of each distribution before its histogram is plotted. By setting this to a value above 0, one can quickly remove some of the extreme values that might lead to the bulk of the distribution getting squished together at the left (typically, a small value such as trim=0.01 is sufficient for this purpose).</p><p>The observed (G)VIF value is indicated as a vertical dashed line. If the observed value exceeds the upper plot limit, then this is indicated by an arrow pointing to the line.</p><p>Argument col_out is used to specify the color for the bars in the histogram that are more extreme than the observed (G)VIF value.</p><p>A kernel density estimate of the distribution can be superimposed on top of the histogram (as a smoothed representation of the distribution). Note that the kernel density estimate of the distribution is only shown when setting the line width for this element greater than 0 via the lwd argument (e.g., lwd=(2, 2)).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="vif.html"><code>vif</code></a>: variance inflation factors, to check for collinear moderators</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.vif.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, vif, plot
import numpy as np
from metafor import rma

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ length + wic + feedback + info + pers + imag + meta", data=dat)

### use the simulation approach to analyze the size of the VIFs
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
vifs = vif(res, sim=True, seed=1234)
print(vifs)

### plot the simulated distributions of the VIFs
plot(vifs)

### add densities, trim away some extremes, and set break points
plot(vifs, lwd=[2, 2], trim=0.01, breaks=np.arange(1, 2.2 + 1e-9, 0.05), adjust=1.5)
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (9 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(vifs)</code></p><pre class="out">             vif  prop 
length    1.5371  0.95 
wic       1.3860  0.86 
feedback  1.6490  0.98 
info      1.8340  0.98 
pers      5.6780  1.00 
imag      1.1554  0.47 
meta      4.5333  1.00 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.vif.rma (outcome of the call, invisible NULL; errors)</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 5 of the 17 are R errors, which Python also raised with the same text in 5 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>plot_vif (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>114</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>114 of the 114 compared R cases matched, 0 did not; 51 of the 114 are R errors, which Python also raised with the same text in 51; first comparison 114 of 114 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 114 of 114; the rerun of 13 December matched 114 of 114; the rerun of 16 December matched 114 of 114; the rerun of 17 December matched 114 of 114; the post-fix rerun matched 114 of 114. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 68 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#prd_plot_vif_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_vif(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html"><code>plot.vif.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.vif.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_vif.html"><code>plot_vif</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.vif.rma.html"><code>plot.vif.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.vif.rma</code>.</p>
<p>R help page: <a href="topics/plot.vif.rma.html"><code>plot.vif.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
