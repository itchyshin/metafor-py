```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `summary_matreg`

```{raw} html
<p class="rd-title sig-summary">Print and Summary Methods for &#x27;matreg&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.summary_matreg(object, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_matreg_methods.py#L70-L75">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html"><code>print.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: summary.matreg() -- the fit with the full digits vector stored, classed for print.summary.matreg.</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section.</p><h4 class="py-notes-h">Value: the Python result</h4><p>print_matreg writes the text and returns None; summary_matreg returns a SummaryMatreg object (the fit with the digits stored) that prints with the additional statistics; the format_* functions return the text as a string.</p></div>
```

## Description

```{raw} html
<p>Functions to print the results of matreg and of its summary (R classes &quot;matreg&quot; and &quot;summary.matreg&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'matreg'
print_matreg(x, digits=None, signif_stars=True, signif_legend=None, file=None)
# S3 method for class 'matreg'
summary_matreg(object, digits=None)
# S3 method for class 'summary.matreg'
print_matreg(x, digits=None, signif_stars=True, signif_legend=None, file=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not an argument of summary_matreg</em></td><td><code>x</code></td><td><code>n/a</code></td><td>A matreg fit or its summary (for print).<br><span class="small">Python: taken by <a href="format_matreg.html"><code>format_matreg</code></a> (<code>x</code>, default <code>required</code>), <a href="format_summary_matreg.html"><code>format_summary_matreg</code></a> (<code>x</code>, default <code>required</code>), <a href="print_matreg.html"><code>print_matreg</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>A matreg fit (for summary).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer: number of decimal places to which the printed results are rounded. If unspecified, the value stored in the object is used.</td></tr><tr data-args="" data-r="signif.stars"><td><em>not an argument of summary_matreg</em></td><td><code>signif.stars</code></td><td><code>n/a</code></td><td>Logical: whether p-values should be encoded visually with &#x27;significance stars&#x27;.<br><span class="small">Python: R defaults to the show.signif.stars option (TRUE unless changed); Python has no such global option, so the default is True.</span><br><span class="small">Python: taken by <a href="format_matreg.html"><code>format_matreg</code></a> (<code>signif_stars</code>, default <code>True</code>), <a href="format_summary_matreg.html"><code>format_summary_matreg</code></a> (<code>signif_stars</code>, default <code>True</code>), <a href="print_matreg.html"><code>print_matreg</code></a> (<code>signif_stars</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="signif.legend"><td><em>not an argument of summary_matreg</em></td><td><code>signif.legend</code></td><td><code>n/a</code></td><td>Logical: whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value of signif_stars.<br><span class="small">Python: None means: same as signif_stars.</span><br><span class="small">Python: taken by <a href="format_matreg.html"><code>format_matreg</code></a> (<code>signif_legend</code>, default <code>None</code>), <a href="format_summary_matreg.html"><code>format_summary_matreg</code></a> (<code>signif_legend</code>, default <code>None</code>), <a href="print_matreg.html"><code>print_matreg</code></a> (<code>signif_legend</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output is a table with the estimated coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds. When using summary_matreg, the output includes additional statistics, including $R^2$ and the omnibus test of the model coefficients (either an F- or a chi-square test).</p>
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
<ul class="see-also"><li><a href="matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 27 of 27).</strong> This name&#x27;s group (13 exported names) passed a translation test: 27 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 27 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.summary_matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html"><code>print.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/matreg_summary.html"><code>matreg_summary</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.matreg.html"><code>print.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>summary.matreg</code>.</p>
<p>R help page: <a href="topics/print.matreg.html"><code>print.matreg</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.matreg</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
