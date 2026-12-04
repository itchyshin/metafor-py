```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_permutest`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;permutest.rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_permutest(</span><span class="sig-l">    x, digits=None, signif_stars=True, signif_legend=None, num=False,</span><span class="sig-l">    legend=None, beta_names=None, alpha_names=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L142-L223">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.permutest.rma.uni() (objects of class &quot;permutest.rma.uni&quot; and c(&quot;permutest.rma.ls&quot;, ...)).

``legend`` is R&#x27;s ``...`` argument (None = default TRUE, NaN = FALSE); ``beta_names`` / ``alpha_names`` give
the coefficient names when the object does not carry them (R: rownames(x$beta)).</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section; see examples/rd/permutest.py for printed results.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>render_permutest returns the text that R prints; use print(render_permutest(x)) to show it.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A string with the printed output (R&#x27;s print method does not return an object).</p></div>
```

## Description

```{raw} html
<p>Function to print the results of permutest (objects of class PermutestRmaUni).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'permutest.rma.uni'
render_permutest(
    x, digits=None, signif_stars=True, signif_legend=None, num=False,
    legend=None, beta_names=None, alpha_names=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object obtained with permutest from a model fitted with rma_uni (or rma_uni with scale, i.e. a location-scale model).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>logical to specify whether p-values should be encoded visually with &#x27;significance stars&#x27;. In R this defaults to the show.signif.stars option (TRUE unless changed); here the default is true.</td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>logical to specify whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value for signif_stars.</td></tr><tr data-args="" data-r="..."><td><em>not an argument of render_permutest</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. R&#x27;s hidden legend argument is a named argument here (unspecified means true; a missing value (NaN) means false).</td></tr><tr data-args="num" data-r=""><td><code>num</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> Whether to number the rows of the coefficient table.</td></tr><tr data-args="legend" data-r=""><td><code>legend</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="beta_names" data-r=""><td><code>beta_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Coefficient names to use when the object does not carry them (R: rownames(x$beta)).</td></tr><tr data-args="alpha_names" data-r=""><td><code>alpha_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Coefficient names to use when the object does not carry them (R: rownames(x$beta)).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output includes:</p><p>- the results of the omnibus test of moderators. Suppressed if the model includes only one coefficient (e.g., only an intercept, like in the equal- and random-effects models). The p-value is based on the permutation test.</p><p>- a table with the estimated coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds. The p-values are based on permutation tests. If permci was set to true, then the permutation-based CI bounds are shown.</p>
```

## Value

```{raw} html
<p>The function does not return an object.</p>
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
<ul class="see-also"><li><a href="permutest.html"><code>permutest</code></a>: permutation tests of the model coefficients</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (5 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_permutest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.permutest.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_permutest.html"><code>rtext_permutest</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.permutest.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.permutest.rma.uni</code>.</p>
<p>R help page: <a href="topics/print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.permutest.rma.uni</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
