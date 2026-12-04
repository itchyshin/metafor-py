```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_rma`

```{raw} html
<p class="rd-title sig-summary">Plot Method for Fitted Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_rma(x, qqplot=False, draw=True, ax=None, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/rma_plot.py#L62-L104">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html"><code>plot.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.rma.uni() / plot.rma.mh() / plot.rma.peto().  Extra keyword arguments (R&#x27;s ``...``) are passed on
to forest(), funnel() and radial() where those accept them (qqnorm() gets ``envelope`` only).

Records one trace for the four panels (``trace.groups`` = [(0, (2, 2))] is the mfrow the renderer uses).</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with the drawing record of the four panels (and, when drawn, the matplotlib figure). R returns nothing useful.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>trace</code></td><td><code></code></td><td>the recorded drawing primitives (native-only).</td></tr></tbody></table><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python, models with moderators work for rma_uni fits; the QQ plot envelope of R&#x27;s default (envelope=TRUE) is not reproduced exactly, so pass envelope=False for the QQ panel.</li></ul><h4 class="py-notes-h">Examples</h4><p>Both R examples are translated; the QQ panel uses envelope=False.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of R class &quot;rma.uni&quot;, &quot;rma.mh&quot;, or &quot;rma.peto&quot;. The method is not (yet) implemented for models of class &quot;rma.glmm&quot; or &quot;rma.mv&quot;.<br><span class="small">Python: plot_rma_mv and plot_rma_glmm exist and raise the same error as R.</span></td></tr><tr data-args="qqplot" data-r="qqplot"><td><code>qqplot</code></td><td><code>qqplot</code></td><td><code>False</code></td><td>logical to specify whether a normal QQ plot should be drawn (the default is False).</td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Passed on to forest, funnel and radial where those accept them; envelope is passed to qqnorm.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Logical: whether to render the figure.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Where to draw or record. <span class="small">A matplotlib Axes.</span></td></tr></tbody></table>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html#examples">the examples of the R help page <code>plot.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;plot.rma (four-panel and qq plots)&quot;, matched: 9 of 9 recorded R cases; for the group &quot;na.action paths (exclude, pass, fail, invalid) in the plot functions&quot;, matched: 22 of 22 recorded R cases; the group &quot;forest.rma and forest.default (plot calls and return values)&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the group &quot;funnel.rma and funnel.default (all yaxis values)&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the group &quot;radial&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the group &quot;qqnorm&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the group &quot;regplot&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the group &quot;forest.cumul, plot.cumul and the cumul list&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.rma (four-panel and qq plots)</dd>
<dt>R reference cases</dt><dd>9</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>9 of the 9 R cases matched, 0 did not; 1 of the 9 are R errors, which Python also raised with the same text in 1 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. The simulated envelope of qqnorm is compared with the same random seed on both sides. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid) in the plot functions</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 2 of the 22 are R errors, which Python also raised with the same text in 2 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_plotrma">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_rma(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html"><code>plot.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot.html"><code>plot</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.rma.html"><code>plot.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.rma</code>.</p>
<p>R help page: <a href="topics/plot.rma.html"><code>plot.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
