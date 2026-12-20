---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `addpoly`

```{raw} html
<p class="rd-title">Add Polygons to Forest Plots</p><p class="small">R help page <a href="addpoly.html"><code>addpoly</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/addpoly.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>addpoly</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../addpoly.html"><code>addpoly</code></a> <span class="badge ok" title="Measured, 1 case set aside">Measured, 1 case set aside</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>See the help page of the specific method.</p><h4 class="py-notes-h">Examples</h4><p>See the example scripts of the specific methods: examples/rd/addpoly.default.py, examples/rd/addpoly.rma.py and examples/rd/addpoly.predict.rma.py.</p></div>
```

## Description

```{raw} html
<p>Function to add polygons (sometimes called &#x27;diamonds&#x27;) to a forest plot, for example to show pooled estimates for subgroups of studies or to show fitted/predicted values based on models involving moderators.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

addpoly(x, *args, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>either a fitted model, the result of predict, or the values at which polygons should be drawn. See &#x27;Details&#x27;.</td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Passed on to the method chosen for x.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Currently, methods exist for three types of situations.</p><p>In the first case, object x is a fitted model coming from the rma_uni, rma_mh, rma_peto, rma_glmm, or rma_mv functions. The model must either be an equal- or a random-effects model, that is, the model should not contain any moderators. The corresponding method is addpoly.rma. It can be used to add a polygon to an existing forest plot (usually at the bottom), showing the pooled estimate (with its confidence interval) based on the fitted model.</p><p>Alternatively, x can be the result of the predict function. In this case, polygons based on the predicted values are drawn. The corresponding method is addpoly.predict.rma.</p><p>Alternatively, object x can be a vector with the values at which one or more polygons should be drawn. The corresponding method is addpoly.default.</p><p>addpoly dispatches on the type of x: a fitted model goes to addpoly.rma, a predict result to addpoly.predict.rma, and numbers to addpoly.default.</p>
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
<ul class="see-also"><li><a href="addpoly.rma.html"><code>addpoly.rma</code></a>: add the pooled estimate of a fitted model to a forest plot</li><li><a href="addpoly.predict.rma.html"><code>addpoly.predict.rma</code></a>: add predicted values to a forest plot</li><li><a href="addpoly.default.html"><code>addpoly.default</code></a>: add polygons from estimates given directly</li><li><a href="../forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li></ul>
```
