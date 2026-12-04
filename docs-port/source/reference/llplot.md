```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `llplot`

```{raw} html
<p class="rd-title sig-summary">Plot of Likelihood Functions for Individual Studies</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.llplot(</span><span class="sig-l">    measure=None, yi=None, vi=None, sei=None, ai=None, bi=None, ci=None,</span><span class="sig-l">    di=None, n1i=None, n2i=None, data=None, subset=None, drop00=True,</span><span class="sig-l">    xvals=1000, xlim=None, ylim=None, xlab=None, ylab=None, scale=True,</span><span class="sig-l">    lty=None, lwd=None, col=None, level=99.99, refline=0, onlyo1=False,</span><span class="sig-l">    addyi=True, addvi=True, draw=True, ax=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/likelihood_plot.py#L58-L214">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/llplot.html"><code>llplot</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: llplot().  Returns a dictionary of plot data with ``lls`` (the k x xvals likelihood matrix R returns), trace, fig, ax, usr.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data (a dict) with the likelihood matrix lls (k x xvals, which R returns invisibly), the drawing record trace and, when drawn, the matplotlib figure and axes.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>lls</code></td><td><code>(value)</code></td><td>matrix of likelihood values, one row per study, evaluated at xvals points.</td></tr><tr><td><code>trace</code></td><td><code></code></td><td>the recorded drawing primitives (native-only).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The second R example (measure=&quot;OR&quot; on dat.collins1985a) is left out because it fails in R itself without the BiasedUrn package.</p></div>
```

## Description

```{raw} html
<p>Function to plot the likelihood functions of the true effects given the study data.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

llplot(
    measure=None, yi=None, vi=None, sei=None, ai=None, bi=None, ci=None,
    di=None, n1i=None, n2i=None, data=None, subset=None, drop00=True,
    xvals=1000, xlim=None, ylim=None, xlab=None, ylab=None, scale=True,
    lty=None, lwd=None, col=None, level=99.99, refline=0, onlyo1=False,
    addyi=True, addvi=True, draw=True, ax=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>None</code></td><td>a character string to specify for which effect size or outcome measure the likelihood functions should be drawn. See &#x27;Details&#x27; for possible options and how the data should then be specified.<br><span class="small">Python: Must be given.</span></td></tr><tr data-args="yi" data-r="yi"><td><code>yi</code></td><td><code>yi</code></td><td><code>None</code></td><td>vector with the effect size estimates.<br><span class="small">Python: A column name when data is given, or a list or numpy array.</span></td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>vector with the corresponding sampling variances.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>vector with the corresponding standard errors.</td></tr><tr data-args="ai" data-r="ai"><td><code>ai</code></td><td><code>ai</code></td><td><code>None</code></td><td>vector to specify the 2x2 table frequencies (upper left cell).</td></tr><tr data-args="bi" data-r="bi"><td><code>bi</code></td><td><code>bi</code></td><td><code>None</code></td><td>vector to specify the 2x2 table frequencies (upper right cell).</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>None</code></td><td>vector to specify the 2x2 table frequencies (lower left cell).</td></tr><tr data-args="di" data-r="di"><td><code>di</code></td><td><code>di</code></td><td><code>None</code></td><td>vector to specify the 2x2 table frequencies (lower right cell).</td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>vector to specify the group sizes or row totals (first group/row).</td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>vector to specify the group sizes or row totals (second group/row).</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the variables given to the arguments above.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>optional (logical or numeric) vector to specify the subset of studies that should be included in the plot.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>True</code></td><td>logical to specify whether studies with no cases (or only cases) in both groups should be dropped. See &#x27;Details&#x27;.</td></tr><tr data-args="xvals" data-r="xvals"><td><code>xvals</code></td><td><code>xvals</code></td><td><code>1000</code></td><td>integer to specify for how many distinct values the likelihood should be evaluated.</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the y-axis limits to some sensible values.</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="ylab" data-r="ylab"><td><code>ylab</code></td><td><code>ylab</code></td><td><code>None</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="scale" data-r="scale"><td><code>scale</code></td><td><code>scale</code></td><td><code>True</code></td><td>logical to specify whether the likelihood values should be scaled, so that the total area under each curve is (approximately) equal to 1.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>the line types (either a single value or a vector of length k). If unspecified, the function sets the line types according to some characteristics of the likelihood function. See &#x27;Details&#x27;.</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>None</code></td><td>the line widths (either a single value or a vector of length k). If unspecified, the function sets the widths according to the sampling variances (so that the line is thicker for more precise studies and vice-versa).</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>the line colors (either a single value or a vector of length k). If unspecified, the function uses various shades of gray according to the sampling variances (so that darker shades are used for more precise studies and vice-versa).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>99.99</code></td><td>numeric value between 0 and 100 to specify the plotting limits for each likelihood function in terms of the confidence interval (the default is 99.99).</td></tr><tr data-args="refline" data-r="refline"><td><code>refline</code></td><td><code>refline</code></td><td><code>0</code></td><td>numeric value to specify the location of the vertical &#x27;reference&#x27; line (the default is 0). The line can be suppressed by setting this argument to float(&quot;nan&quot;).</td></tr><tr data-args="" data-r="..."><td><em>not an argument of llplot</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: All options are explicit keyword arguments.</span></td></tr><tr data-args="onlyo1" data-r=""><td><code>onlyo1</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> Options passed to the computation of the observed log odds ratios when measure=&quot;OR&quot; (as in escalc).</td></tr><tr data-args="addyi" data-r=""><td><code>addyi</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Options passed to the computation of the observed log odds ratios when measure=&quot;OR&quot; (as in escalc).</td></tr><tr data-args="addvi" data-r=""><td><code>addvi</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Options passed to the computation of the observed log odds ratios when measure=&quot;OR&quot; (as in escalc).</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Logical: whether to render the figure; with draw=False only the likelihood matrix and the drawing record are computed.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Where to draw. <span class="small">A matplotlib Axes.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>At the moment, the function only accepts measure=&quot;GEN&quot; or measure=&quot;OR&quot;.</p><p>For measure=&quot;GEN&quot;, one must specify arguments yi for the effect size estimates and vi for the corresponding sampling variances (instead of specifying vi, one can specify the standard errors via the sei argument). The function then plots the likelihood function of the true effect based on a normal sampling distribution with the observed estimate as given by yi and variance as given by vi for each study.</p><p>For measure=&quot;OR&quot;, one must specify arguments ai, bi, ci, and di, which denote the cell frequencies of the 2x2 tables. Alternatively, one can specify ai, ci, n1i, and n2i. See the escalc function for more details. The function then plots the likelihood function of the true log odds ratio based on the non-central hypergeometric distribution for each 2x2 table. Since studies with no cases (or only cases) in both groups have a flat likelihood and are not informative about the odds ratio, they are dropped by default (i.e., drop00=True) and are hence not drawn (if drop00=False, these likelihoods are indicated by dotted lines). For studies that have a single zero count, the MLE of the odds ratio is infinite and these likelihoods are indicated by dashed lines.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>van Houwelingen, H. C., Zwinderman, K. H., &amp; Stijnen, T. (1993). A bivariate approach to meta-analysis. Statistics in Medicine, 12(24), 2273-2284. <a href="https://doi.org/10.1002/sim.4780122405">https://doi.org/10.1002/sim.4780122405</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/llplot.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### draw likelihood functions
llplot(measure="GEN", yi="yi", vi="vi", data=dat, lwd=1, refline=float("nan"), xlim=(-3, 2))
# L15 (llplot with measure="OR" on dat.collins1985a) fails in R itself (BiasedUrn package not installed): not translated

### create plot (Figure 2 in van Houwelingen, Zwinderman, & Stijnen, 1993)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/llplot.html#examples">the examples of the R help page <code>llplot</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 5 of 7 recorded R cases; the record lists gaps (see the gap line); no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>llplot (GEN, OR; PETO/RR/RD = R errors)</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 (recorded test report only (the plot suite re-ran its own suites; the authors did not))</dd>
<dt>Unmatched, measured gap</dt><dd>llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R&#x27;s BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_llplot">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.llplot(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/llplot.html"><code>llplot</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/llplot.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/llplot.html"><code>llplot</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> llplot(): BiasedUrn values depend on floating-point contraction</p><p class="note-on-r"><strong>Note on R:</strong> llplot(measure=&quot;GEN&quot;, subset=...): &quot;object &#x27;id0&#x27; not found&quot;</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/llplot.html"><code>llplot</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/llplot.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>llplot</code>.</p>
<p>R help page: <a href="topics/llplot.html"><code>llplot</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
