---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `forest`

```{raw} html
<p class="rd-title">Forest Plots</p><p class="small">R help page <a href="forest.html"><code>forest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/forest.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>forest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../forest.html"><code>forest</code></a> <span class="badge ok" title="Measured, 1 case set aside">Measured, 1 case set aside</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>forest returns the plot data (a dict, like R&#x27;s invisible list) with .fig and .ax added when a figure is drawn; draw=False only computes the layout, and drawing needs matplotlib. See forest.rma.</p><h4 class="py-notes-h">Examples</h4><p>This help page has no examples of its own; see the example files examples/rd/forest.rma.py, examples/rd/forest.default.py and examples/rd/forest.cumul.rma.py.</p></div>
```

## Description

```{raw} html
<p>Function to create forest plots.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

forest(x, *args, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model from rma_uni, rma_mh or rma_peto, a vector of estimates, or the result of cumul. See Details.<br><span class="small">Python: Forest dispatches on x as R does: a fitted model goes to the forest.rma method, the result of cumul() to forest.cumul.rma, and a vector of estimates (with vi or sei) to forest.default. A location-scale model raises R&#x27;s error (&quot;Method not available for objects of class \&quot;rma.ls\&quot;&quot;).</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments, passed on to the specific method; see forest.rma.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>Currently, methods exist for three types of situations.</p><p>In the first case, object <code>x</code> is a fitted model object coming from the <code>rma_uni</code>, <code>rma_mh</code>, or <code>rma_peto</code> functions. The corresponding method is then <code>forest.rma</code>.</p><p>Alternatively, object <code>x</code> can be a vector with estimates. The corresponding method is then <code>forest.default</code>.</p><p>Finally, object <code>x</code> can be an object coming from the <code>cumul</code> function. The corresponding method is then <code>forest.cumul.rma</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Lewis, S., &amp; Clarke, M. (2001). Forest plots: Trying to see the wood and the trees. British Medical Journal, 322(7300), 1479-1480. <a href="https://doi.org/10.1136/bmj.322.7300.1479">https://doi.org/10.1136/bmj.322.7300.1479</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="forest.rma.html"><code>forest.rma</code></a>: forest plot for a fitted model</li><li><a href="forest.default.html"><code>forest.default</code></a>: forest plot from estimates and variances given directly</li><li><a href="forest.cumul.rma.html"><code>forest.cumul.rma</code></a>: forest plot of a cumulative meta-analysis</li></ul>
```
