---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.deltamethod`

```{raw} html
<p class="rd-title">Print Method for &#x27;deltamethod&#x27; Objects</p><p class="small">R help page <a href="print.deltamethod.html"><code>print.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.deltamethod</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../render_deltamethod.html"><code>render_deltamethod</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li><li><a href="../print_deltamethod.html"><code>print_deltamethod</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li></ul>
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
<ul class="see-also"><li><a href="../deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```
