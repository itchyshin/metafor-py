---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.matreg`

```{raw} html
<p class="rd-title">Print and Summary Methods for &#x27;matreg&#x27; Objects</p><p class="small">R help page <a href="print.matreg.html"><code>print.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.matreg</code>, <code>summary.matreg</code>, <code>print.summary.matreg</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../summary_matreg.html"><code>summary_matreg</code></a> <span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></li><li><a href="../format_matreg.html"><code>format_matreg</code></a> <span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></li><li><a href="../format_summary_matreg.html"><code>format_summary_matreg</code></a> <span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></li><li><a href="../print_matreg.html"><code>print_matreg</code></a> <span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section.</p><h4 class="py-notes-h">Value: the Python result</h4><p>print_matreg writes the text and returns None; summary_matreg returns a SummaryMatreg object (the fit with the digits stored) that prints with the additional statistics; the format_* functions return the text as a string.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A matreg fit or its summary (for print).</td></tr><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>A matreg fit (for summary).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer: number of decimal places to which the printed results are rounded. If unspecified, the value stored in the object is used.</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>Logical: whether p-values should be encoded visually with &#x27;significance stars&#x27;.<br><span class="small">Python: R defaults to the show.signif.stars option (TRUE unless changed); Python has no such global option, so the default is True.</span></td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>Logical: whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value of signif_stars.<br><span class="small">Python: None means: same as signif_stars.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> File-like object to write to (default: standard output).</td></tr></tbody></table>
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
<ul class="see-also"><li><a href="../matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li></ul>
```
