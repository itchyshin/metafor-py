---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.regtest.rma`

```{raw} html
<p class="rd-title">Print Method for &#x27;regtest&#x27; Objects</p><p class="small">R help page <a href="print.regtest.rma.html"><code>print.regtest.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.regtest.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.regtest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../render_regtest.html"><code>render_regtest</code></a> <span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The function returns the printed text as a string (the same text that R writes to the console); print() it to show it.</p></div>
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
<ul class="see-also"><li><a href="../regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li></ul>
```
