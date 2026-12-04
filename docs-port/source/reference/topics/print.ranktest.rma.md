---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.ranktest.rma`

```{raw} html
<p class="rd-title">Print Method for &#x27;ranktest&#x27; Objects</p><p class="small">R help page <a href="print.ranktest.rma.html"><code>print.ranktest.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.ranktest.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.ranktest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../render_ranktest.html"><code>render_ranktest</code></a> <span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section for this topic.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, render_ranktest returns the text that R&#x27;s print method writes; show it with print(render_ranktest(x)).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>The R function does not return an object; render_ranktest returns the printed text as a string.</p></div>
```

## Description

```{raw} html
<p>Function to print objects of class &quot;ranktest&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'ranktest'
render_ranktest(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;ranktest&quot; obtained with ranktest.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).<br><span class="small">Python: None means the digits stored in the object (R: x$digits).</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Only the explicit arguments listed here are accepted.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output includes: the estimated value of Kendall&#x27;s tau rank correlation coefficient; the corresponding p-value for the test that the true tau is equal to zero.</p>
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
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li></ul>
```
