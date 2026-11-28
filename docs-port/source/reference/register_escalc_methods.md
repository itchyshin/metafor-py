```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `register_escalc_methods`

## Signature

```text
def register_escalc_methods(cls=<class 'metafor.escalc.Escalc'>)
```

## Documentation

```{raw} html
<div class="docstring"><p>Attach the escalc methods to <code>Escalc</code> (the project team calls this once, e.g. from <code>__init__</code>).</p><p>Adds / replaces: <code>__getitem__</code> (R <code>[</code> and <code>[[</code>/<code>$</code> for a string key), <code>__setitem__</code> (R <code>$&lt;-</code>; <code>None</code> removes), <code>__len__</code> (number of rows), <code>__str__</code>/<code>__repr__</code> and <code>format</code>/<code>print</code> (print.escalc), <code>head</code>, <code>summary</code>, <code>aggregate</code> and the static <code>cbind</code> / <code>rbind</code>. <code>unregister_escalc_methods</code> undoes this.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>No R function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Measured against R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> NOT VERIFIED means this function's output has not yet been compared with R's, so treat its results as unchecked. No R comparison is on record for this name in the project's recorded comparison reports. It does not mean the function is wrong.</p><p>The name does not appear in any of the recorded test reports.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<p>No export of the same R function in <code>metafor</code> for Julia at build time.</p>
```
