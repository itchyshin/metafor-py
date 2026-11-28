```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `new_escalc`

## Signature

```text
def new_escalc(columns, *, kinds=None, colattrs=None, attrs=None, row_names=None, auto=None, levels=None, cls=('escalc', 'data.frame'), digits=<object object at 0x10aeb80e0>)
```

## Documentation

```{raw} html
<div class="docstring"><p>Build an Escalc object carrying the full set of R attributes.</p><p>columns : ordered dict name -&gt; array-like (or list of (name, array) pairs, so names may repeat) kinds : name -&gt; &#x27;double&#x27; | &#x27;integer&#x27; | &#x27;logical&#x27; | &#x27;character&#x27; | &#x27;factor&#x27; (default: inferred) colattrs : name -&gt; dict of column attributes, e.g. {&#x27;ni&#x27;: [...], &#x27;slab&#x27;: [...], &#x27;measure&#x27;: [&#x27;RR&#x27;]} attrs : object attributes (<code>yi.names</code>, <code>vi.names</code>, <code>sei.names</code> ..., <code>digits</code>) row_names : list of row names (ints or strings); default 1..n (automatic) digits : value of the <code>digits</code> attribute (default: all 4; <code>None</code> for none)</p></div>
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
