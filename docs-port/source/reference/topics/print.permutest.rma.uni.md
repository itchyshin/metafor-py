---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.permutest.rma.uni`

```{raw} html
<p class="rd-title">Print Method for &#x27;permutest.rma.uni&#x27; Objects</p><p class="small">R help page <a href="print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.permutest.rma.uni.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.permutest.rma.uni</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../render_permutest.html"><code>render_permutest</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section; see examples/rd/permutest.py for printed results.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>render_permutest returns the text that R prints; use print(render_permutest(x)) to show it.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A string with the printed output (R&#x27;s print method does not return an object).</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object obtained with permutest from a model fitted with rma_uni (or rma_uni with scale, i.e. a location-scale model).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>logical to specify whether p-values should be encoded visually with &#x27;significance stars&#x27;. In R this defaults to the show.signif.stars option (TRUE unless changed); here the default is true.</td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>logical to specify whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value for signif_stars.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. R&#x27;s hidden legend argument is a named argument here (unspecified means true; a missing value (NaN) means false).</td></tr><tr data-args="num" data-r=""><td><code>num</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> Whether to number the rows of the coefficient table.</td></tr><tr data-args="legend" data-r=""><td><code>legend</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="beta_names" data-r=""><td><code>beta_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Coefficient names to use when the object does not carry them (R: rownames(x$beta)).</td></tr><tr data-args="alpha_names" data-r=""><td><code>alpha_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Coefficient names to use when the object does not carry them (R: rownames(x$beta)).</td></tr></tbody></table>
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
<ul class="see-also"><li><a href="../permutest.html"><code>permutest</code></a>: permutation tests of the model coefficients</li></ul>
```
