```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `RDataFrame`

## Signature

```text
class RDataFrame(columns=None, row_names=None, attrs=None, col_attrs=None, cls=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>Small data-frame container: ordered numpy columns plus R-style attributes.</p><p><code>col_attrs</code> maps a column name to its attribute dict (e.g. <code>{&quot;ni&quot;: ..., &quot;measure&quot;: ...}</code>), <code>attrs</code> holds the frame attributes (<code>digits</code>, <code>yi.names</code>, <code>vi.names</code>) and <code>cls</code> the class vector (<code>[&quot;data.frame&quot;]</code> or <code>[&quot;escalc&quot;, &quot;data.frame&quot;]</code>). <code>row_names</code> is <code>None</code> for automatic row names <code>1..n</code>.</p></div>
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
