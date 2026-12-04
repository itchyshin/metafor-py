```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `print_deltamethod`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;deltamethod&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.print_deltamethod(</span><span class="sig-l">    x, digits=None, signif_stars=True, signif_legend=None, file=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L580-L582">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html"><code>print.deltamethod</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no example section; see deltamethod for examples.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The function does not return an object (it writes the table).</p></div>
```

## Description

```{raw} html
<p>Function to print the results of deltamethod (R class &quot;deltamethod&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'deltamethod'
print_deltamethod(
    x, digits=None, signif_stars=True, signif_legend=None, file=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>the result of deltamethod (R class &quot;deltamethod&quot;).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>logical to specify whether p-values should be encoded visually with &#x27;significance stars&#x27;.<br><span class="small">Python: R takes the default from options(&quot;show.signif.stars&quot;), which is TRUE unless changed; there is no such global option here.</span></td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>logical to specify whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value for signif_stars.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A file-like object to write to (default: standard output).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output is a table with the estimated coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds.</p>
```

## Value

```{raw} html
<p>The function does not return an object.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong). Its group was also run in a translation test (4 tests, each against a stored R <code>metafor</code> 5.3-4 output file on simulated data; in the run for this documentation build 2 passed, 2 failed). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.print_deltamethod(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html"><code>print.deltamethod</code></a> (<a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/print_deltamethod.html"><code>print_deltamethod</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.deltamethod.html"><code>print.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.deltamethod</code>.</p>
<p>R help page: <a href="topics/print.deltamethod.html"><code>print.deltamethod</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.deltamethod</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
