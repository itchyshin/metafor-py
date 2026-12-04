```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_selmodel`

```{raw} html
<p class="rd-title sig-summary">Plot Method for Selection Model Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_selmodel(</span><span class="sig-l">    x, xlim=None, ylim=None, n=1000, prec=&quot;max&quot;, scale=False, ci=False,</span><span class="sig-l">    reps=1000, shade=True, rug=True, add=False, lty=(&#x27;solid&#x27;, &#x27;dotted&#x27;),</span><span class="sig-l">    lwd=(2, 1), draw=True, ax=None, seed=None, _dsim=None, **kw</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_selmodel_confint_plot.py#L370-L499">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.uni.selmodel.html"><code>plot.rma.uni.selmodel</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: plot.rma.uni.selmodel().  Returns a dictionary of plot data with ``xs``, ``ys``, ``ys.lb``, ``ys.ub``, the trace.

``seed`` is R&#x27;s ``set.seed(seed)`` for the bootstrap CI (``ci=True`` or ``ci=&quot;boot&quot;``): the draws come from a
translation of R&#x27;s generator, so the same seed gives R&#x27;s interval; without ``seed`` the current stream of
the generator continues, as in R.  ``_dsim`` (testing) supplies the bootstrap draws directly.  Extra keyword
arguments are passed to the plotting primitives as in R.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data (a dict) with the values of the selection function, plus the figure and axes when drawn. R returns the same data frame invisibly.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>xs</code></td><td><code>xs</code></td><td>the p-values at which the function was computed.</td></tr><tr><td><code>ys</code></td><td><code>ys</code></td><td>the values of the selection function.</td></tr><tr><td><code>ys.lb</code></td><td><code>ys.lb</code></td><td>lower confidence interval bounds (NaN without ci).</td></tr><tr><td><code>ys.ub</code></td><td><code>ys.ub</code></td><td>upper confidence interval bounds (NaN without ci).</td></tr></tbody></table><h4 class="py-notes-h">Note</h4><p>Selection functions cannot be drawn for selection models of type &quot;trunc&quot; or &quot;truncest&quot;; the function raises an error for these.</p></div>
```

## Description

```{raw} html
<p>Function to plot the estimated selection function of a fitted selection model.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni.selmodel'
plot_selmodel(
    x, xlim=None, ylim=None, n=1000, prec="max", scale=False, ci=False,
    reps=1000, shade=True, rug=True, add=False, lty=('solid', 'dotted'),
    lwd=(2, 1), draw=True, ax=None, seed=None, _dsim=None, **kw
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a selection model object obtained with selmodel.</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. Essentially the range of p-values for which the selection function should be drawn. If unspecified, the function sets the limits automatically.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>y-axis limits. If unspecified, the function sets the limits automatically.</td></tr><tr data-args="n" data-r="n"><td><code>n</code></td><td><code>n</code></td><td><code>1000</code></td><td>numeric value to specify for how many p-values within the x-axis limits the function value should be computed (the default is 1000).</td></tr><tr data-args="prec" data-r="prec"><td><code>prec</code></td><td><code>prec</code></td><td><code>&quot;max&quot;</code></td><td>either a character string (with options &quot;max&quot;, &quot;min&quot;, &quot;mean&quot;, or &quot;median&quot;) or a numeric value. See &#x27;Details&#x27;.</td></tr><tr data-args="scale" data-r="scale"><td><code>scale</code></td><td><code>scale</code></td><td><code>False</code></td><td>logical to specify whether the function values should be rescaled to a 0 to 1 range (the default is False).</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>False</code></td><td>logical to specify whether a confidence interval should be drawn around the selection function (the default is False). Can also be a string (with options &quot;boot&quot; or &quot;wald&quot;). See &#x27;Details&#x27;.</td></tr><tr data-args="reps" data-r="reps"><td><code>reps</code></td><td><code>reps</code></td><td><code>1000</code></td><td>numeric value to specify the number of bootstrap samples to draw for generating the confidence interval bounds (the default is 1000).</td></tr><tr data-args="shade" data-r="shade"><td><code>shade</code></td><td><code>shade</code></td><td><code>True</code></td><td>logical to specify whether the confidence interval region should be shaded (the default is True). Can also be a character string to specify the color for the shading.</td></tr><tr data-args="rug" data-r="rug"><td><code>rug</code></td><td><code>rug</code></td><td><code>True</code></td><td>logical to specify whether the observed p-values should be added as tick marks on the x-axis (the default is True).</td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>False</code></td><td>logical to specify whether the function should be added to an existing plot (the default is False).</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>(&#x27;solid&#x27;, &#x27;dotted&#x27;)</code></td><td>the line types for the selection function and the confidence interval bounds.</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>(2, 1)</code></td><td>the line widths for the selection function and the confidence interval bounds.</td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, passed on to the drawing calls (for example col=&quot;blue&quot;).</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> If False, the plot is not drawn and only the values are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into.</td></tr><tr data-args="seed" data-r=""><td><code>seed</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Seed for the random numbers of the bootstrap confidence interval (numpy&#x27;s generator, so draws differ from R&#x27;s).</td></tr><tr data-args="_dsim" data-r=""><td><code>_dsim</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to draw the estimated selection function based on a fitted selection model.</p><p>When the selection function incorporates a measure of precision (which, strictly speaking, is really a measure of imprecision), one can specify for which level of precision the selection function should be drawn. When prec=&quot;max&quot;, then the function is drawn for the least precise study (maximum imprecision), when prec=&quot;min&quot;, then the function is drawn for the most precise study (minimum imprecision), while prec=&quot;mean&quot; and prec=&quot;median&quot; will show the function for the mean and median level of imprecision, respectively. Alternatively, one can specify a numeric value for argument prec to specify the precision value (where prec=&quot;max&quot; corresponds to prec=1 and higher levels of precision to prec values below 1).</p><p>When ci=True (or equivalently, ci=&quot;boot&quot;), a confidence interval is drawn around the selection function. The bounds of this interval are generated using parametric bootstrapping, with argument reps controlling the number of bootstrap samples to draw for generating the confidence interval bounds. When both n and reps are large, constructing the confidence interval can take some time.</p><p>For models where the selection function involves a single $\delta$ parameter, one can also set ci=&quot;wald&quot;, in which case the confidence interval will be constructed based on the Wald-type CI of the $\delta$ parameter (doing so is much quicker than using parametric bootstrapping). This option is also available for step function models (even if they involve multiple $\delta$ parameters).</p>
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
<ul class="see-also"><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li><li><a href="confint_selmodel.html"><code>confint_selmodel</code></a>: confidence intervals for the parameters of a selection model</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.rma.uni.selmodel.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import rma, selmodel
from metafor import plot_selmodel

### copy data into 'dat' and examine data
dat = load_dataset("dat.hackshaw1998")
### fit random-effects model using the log odds ratios
res = rma("yi", "vi", data=dat, method="ML")
print(res)

### fit step selection model
sel1 = selmodel(res, type="stepfun", steps=[0.05, 0.10, 0.50, 1.00])
### plot selection function
plot_selmodel(sel1, scale=True)
### fit negative exponential selection model
sel2 = selmodel(res, type="negexp")
### add selection function to the existing plot
plot_selmodel(sel2, add=True, col="blue")
### plot selection function with CI
plot_selmodel(sel1, ci="wald")
### plot selection function with CI
plot_selmodel(sel2, ci="wald")
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


Random-Effects Model (k = 37; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0204 (SE = 0.0165)
tau (square root of estimated tau^2 value):      0.1427
I^2 (total heterogeneity / total variability):   27.62%
H^2 (total variability / sampling variability):  1.38

Test for Heterogeneity:
Q(df = 36) = 47.4979, p-val = 0.0952

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2171  0.0486  4.4712  <.0001  0.1219  0.3123  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.uni.selmodel.html#examples">the examples of the R help page <code>plot.rma.uni.selmodel</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong). Its group was also run in a translation test (44 tests, each against a stored R <code>metafor</code> 5.3-4 output file on simulated data; in the run for this documentation build 42 passed, 2 failed). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_selmodel(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.uni.selmodel.html"><code>plot.rma.uni.selmodel</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.rma.uni.selmodel.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_selmodel.html"><code>plot_selmodel</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.rma.uni.selmodel.html"><code>plot.rma.uni.selmodel</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.rma.uni.selmodel.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.rma.uni.selmodel</code>.</p>
<p>R help page: <a href="topics/plot.rma.uni.selmodel.html"><code>plot.rma.uni.selmodel</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>plot.rma.uni.selmodel</code> under Plots / Figures).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
