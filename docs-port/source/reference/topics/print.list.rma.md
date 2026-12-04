---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.list.rma`

```{raw} html
<p class="rd-title">Print Method for &#x27;list.rma&#x27; Objects</p><p class="small">R help page <a href="print.list.rma.html"><code>print.list.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.list.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.list.rma</code>.</p><p class="note">No exported Python function is documented on this help page.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note</h4><p>See methods.list.rma for some additional method functions for these results (e.g., subset_list_rma, head_list_rma, tail_list_rma, as_data_frame_list_rma, as_matrix_list_rma).</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="../leave1out.html"><code>leave1out</code></a>: refit the model leaving out one study at a time</li><li><a href="../blup.html"><code>blup</code></a>: best linear unbiased predictions of the true effects of the studies</li><li><a href="../as_data_frame_list_rma.html"><code>as_data_frame_list_rma</code></a>: turn a per-study result into a plain table</li><li><a href="../subset_list_rma.html"><code>subset_list_rma</code></a>: select rows of a per-study result</li></ul><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>Function to print list-type results (R class &quot;list.rma&quot;), such as those returned by predict(), leave1out() or blup(), which are ListRma objects in Python.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>See the documentation of the function that creates the result for details on what is printed. In R, a data frame with the results is also returned invisibly; in Python, print() returns None and as_data_frame_list_rma(x) gives that data frame.</p></div>
```

## Description

```{raw} html
<p>Function to print list-type results (R class &quot;list.rma&quot;), such as those returned by predict(), leave1out() or blup().</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'list.rma'
x.print(digits=None, file=None, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not available</em></td><td><code>x</code></td><td><code>n/a</code></td><td>a ListRma result (R class &quot;list.rma&quot;); print() is called as a method of the object.</td></tr><tr data-args="" data-r="digits"><td><em>not available</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default, None, is to take the value from the object).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. In Python, file gives an open text stream to write to (sys.stdout when None).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>See the documentation of the function that creates the <code>&quot;list.rma&quot;</code> object for details on what is printed. Regardless of what is printed, a data frame with the results is also returned invisibly.</p><p>See <code>methods.list.rma</code> for some additional method functions for <code>&quot;list.rma&quot;</code> objects.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```
