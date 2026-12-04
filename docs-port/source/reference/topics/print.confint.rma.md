---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.confint.rma`

```{raw} html
<p class="rd-title">Print Methods for &#x27;confint.rma&#x27; and &#x27;list.confint.rma&#x27; Objects</p><p class="small">R help page <a href="print.confint.rma.html"><code>print.confint.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.confint.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.confint.rma</code>, <code>print.list.confint.rma</code>.</p><p class="note">No exported Python function is documented on this help page.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section; see examples/rd/confint.rma.py for printed results.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>In Python, confint returns a ListRma object; ci.print() writes the text that R prints, ci.format() returns it as a string, and print(ci) shows the same text.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>ci.print() returns None (it writes the text); ci.format() returns the text as a string. R&#x27;s print method does not return an object.</p></div>
```

## Description

```{raw} html
<p>Functions to print the results of confint (R classes confint.rma and list.confint.rma).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'confint.rma'
x.print(digits=None, file=None, **kw)
# S3 method for class 'list.confint.rma'
x.format(digits=None, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not available</em></td><td><code>x</code></td><td><code>n/a</code></td><td>an object obtained with confint (R classes confint.rma or list.confint.rma).</td></tr><tr data-args="" data-r="digits"><td><em>not available</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: There is no catch-all argument in Python.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output includes:</p><p>- estimate of the model coefficient or variance/correlation parameter</p><p>- lower bound of the confidence interval</p><p>- upper bound of the confidence interval</p>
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
<ul class="see-also"><li><a href="../confint.html"><code>confint</code></a>: confidence intervals for variance components and coefficients</li></ul>
```
