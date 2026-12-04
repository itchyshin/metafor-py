---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `methods.deltamethod`

```{raw} html
<p class="rd-title">Extract the Estimates and Variance-Covariance Matrix from deltamethod Objects</p><p class="small">R help page <a href="methods.deltamethod.html"><code>methods.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>coef.deltamethod</code>, <code>vcov.deltamethod</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../coef_deltamethod.html"><code>coef_deltamethod</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li><li><a href="../vcov_deltamethod.html"><code>vcov_deltamethod</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>This page has no examples; see examples/rd/deltamethod.py.</p><h4 class="py-notes-h">Value: the Python result</h4><p>Either a vector with the transformed estimates (a NamedVec, named by the row names of the results table) or a variance-covariance matrix (with row and column names when fun returned names).</p></div>
```

## Description

```{raw} html
<p>Methods for objects returned by deltamethod (R class &quot;deltamethod&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'deltamethod'
coef_deltamethod(object, **ddd)
# S3 method for class 'deltamethod'
vcov_deltamethod(object, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>an object returned by deltamethod (R class &quot;deltamethod&quot;).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored, as in R.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The coef function extracts the transformed estimates from deltamethod objects. The vcov function extracts the corresponding variance-covariance matrix.</p>
```

## Value

```{raw} html
<p>Either a vector with the transformed estimates or a variance-covariance matrix.</p>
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
<ul class="see-also"><li><a href="../deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```
