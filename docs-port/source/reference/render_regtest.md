```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_regtest`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;regtest&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_regtest(x, digits=None, ret_fit=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py#L201-L238">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.regtest.rma.html"><code>print.regtest.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.regtest().</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The function returns the printed text as a string (the same text that R writes to the console); print() it to show it.</p></div>
```

## Description

```{raw} html
<p>Function to print the results of regtest (R class &quot;regtest&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'regtest'
render_regtest(x, digits=None, ret_fit=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a result of regtest.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="ret_fit" data-r="ret.fit"><td><code>ret_fit</code></td><td><code>ret.fit</code></td><td><code>None</code></td><td>logical to specify whether the full results from the fitted model should also be shown. If unspecified (None), the default is to take the value from the object. For model=&quot;lm&quot;, ret_fit=True raises NotImplementedError, since the summary of a weighted least squares fit is not available.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Python has no other arguments here.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output includes:</p><p>the model used for the regression test</p><p>the predictor used for the regression test</p><p>the results from the fitted model (only when ret_fit=True)</p><p>the test statistic for the regression test</p><p>the degrees of freedom of the test statistic (only if the test statistic follows a t-distribution)</p><p>the corresponding p-value</p><p>the &#x27;limit estimate&#x27; and its corresponding CI (only for predictors &quot;sei&quot;, &quot;vi&quot;, &quot;ninv&quot;, or &quot;sqrtninv&quot; and when the model does not contain any additional moderators)</p>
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
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 60 of 61).</strong> This name&#x27;s group (9 exported names) passed a translation test: 61 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 60 passed, 1 skipped. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_regtest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.regtest.rma.html"><code>print.regtest.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.regtest.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_regtest.html"><code>rtext_regtest</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.regtest.rma.html"><code>print.regtest.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.regtest.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.regtest</code>.</p>
<p>R help page: <a href="topics/print.regtest.rma.html"><code>print.regtest.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.regtest.rma</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
