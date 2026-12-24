```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_rma_mv`

```{raw} html
<p class="rd-title sig-summary">Plot Method for Fitted Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_rma_mv(x, qqplot=False, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L814-L816">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html"><code>plot.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``plot.rma.mv()`` -- not available in metafor: raises R&#x27;s error.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with the drawing record of the four panels (and, when drawn, the matplotlib figure). R returns nothing useful.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>trace</code></td><td><code></code></td><td>the recorded drawing primitives (native-only).</td></tr></tbody></table><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python, models with moderators work for rma_uni fits; the QQ plot envelope of R&#x27;s default (envelope=TRUE) is not reproduced exactly, so pass envelope=False for the QQ panel.</li></ul><h4 class="py-notes-h">Examples</h4><p>Both R examples are translated; the QQ panel uses envelope=False.</p></div>
```

## Description

```{raw} html
<p>Functions to plot fitted models of R class &quot;rma.uni&quot;, &quot;rma.mh&quot;, &quot;rma.peto&quot;, and &quot;rma.glmm&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
plot_rma(x, qqplot=False, draw=True, ax=None, **kw)
# S3 method for class 'rma.mh'
plot_rma(x, qqplot=False, draw=True, ax=None, **kw)
# S3 method for class 'rma.peto'
plot_rma(x, qqplot=False, draw=True, ax=None, **kw)
# S3 method for class 'rma.glmm'
plot_rma_glmm(x, qqplot=False, **kw)
# S3 method for class 'rma.mv'
plot_rma_mv(x, qqplot=False, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of R class &quot;rma.uni&quot;, &quot;rma.mh&quot;, or &quot;rma.peto&quot;. The method is not (yet) implemented for models of class &quot;rma.glmm&quot; or &quot;rma.mv&quot;.<br><span class="small">Python: plot_rma_mv and plot_rma_glmm exist and raise the same error as R.</span></td></tr><tr data-args="qqplot" data-r="qqplot"><td><code>qqplot</code></td><td><code>qqplot</code></td><td><code>False</code></td><td>logical to specify whether a normal QQ plot should be drawn (the default is False).</td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Passed on to forest, funnel and radial where those accept them; envelope is passed to qqnorm.</span><br><span class="small">Python: also accepted here: <code>draw</code> (Logical: whether to render the figure.); <code>ax</code> (Where to draw or record.)</span></td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of plot_rma_mv</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Logical: whether to render the figure.<br><span class="small">Python: taken by <a href="plot_rma.html"><code>plot_rma</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of plot_rma_mv</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Where to draw or record.<br><span class="small">Python: taken by <a href="plot_rma.html"><code>plot_rma</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Four plots are produced. If the model does not contain any moderators, then a forest plot, funnel plot, radial plot, and a plot of the standardized residuals is provided. If qqplot=True, the last plot is replaced by a normal QQ plot of the standardized residuals.</p><p>If the model contains moderators, then a forest plot, funnel plot, plot of the standardized residuals against the fitted values, and a plot of the standardized residuals is provided. If qqplot=True, the last plot is replaced by a normal QQ plot of the standardized residuals.</p>
```

## Note

```{raw} html
<p>If the number of studies is large, the forest plot may become difficult to read due to the small font size. Making the figure taller should provide more space.</p>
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
<ul class="see-also"><li><a href="forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li><li><a href="funnel.html"><code>funnel</code></a>: funnel plot of the effect sizes against their precision</li><li><a href="radial.html"><code>radial</code></a>: radial (Galbraith) plot</li><li><a href="qqnorm.html"><code>qqnorm</code></a>: normal QQ plot of the residuals</li></ul>
```

## Examples

```{raw} html
<p class="small own-example">A short example that calls <code>plot_rma_mv</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma_mv, plot_rma_mv

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)

# there is no plot method for models fitted with rma_mv(): the call stops with the same message as in R
try:
    plot_rma_mv(res)
except ValueError as err:
    print(err)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (1 line)</summary><p class="small ex-call">Printed by <code class="ex-call-src">try:
    plot_rma_mv(res)
except ValueError as err:
    print(err)</code></p><pre class="out">Method not available for objects of class &quot;rma.mv&quot;.</pre></details>
```

```{raw} html
<p class="small">The example of the help page <code>plot.rma</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_rma

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit random-effects model
res = rma("yi", "vi", data=dat)
### plot results
plot_rma(res, qqplot=True)   # envelope=TRUE (R default; guarded: it raised NotImplementedInPort in earlier versions)
plot_rma(res, qqplot=True, envelope=False)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### plot results
plot_rma(res, qqplot=True)
plot_rma(res, qqplot=True, envelope=False)
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.rma.mv (method not available: R&#x27;s error text)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 6 of the 6 are R errors, which Python also raised with the same text in 6 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#prd_plot_rma_mv_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_rma_mv(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html"><code>plot.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot.html"><code>plot</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.rma.html"><code>plot.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.rma.mv</code>.</p>
<p>R help page: <a href="topics/plot.rma.html"><code>plot.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
