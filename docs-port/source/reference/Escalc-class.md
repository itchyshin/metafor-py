```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `Escalc`

```{raw} html
<p class="rd-title sig-summary">Result of escalc(): an ordered set of named numpy columns including the &#x27;yi&#x27; and &#x27;vi&#x27; columns.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.Escalc(</span><span class="sig-l">    columns, measure=None, ni=None, yi_name=&#x27;yi&#x27;, vi_name=&#x27;vi&#x27;, row_names=None,</span><span class="sig-l">    attrs=None, col_attrs=None, slab=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc.py#L473-L610">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Result of escalc(): an ordered set of named numpy columns including the &#x27;yi&#x27; and &#x27;vi&#x27; columns.

R&#x27;s ``data.frame`` of class ``escalc`` is modelled as:
  * ``_cols``: ordered mapping column name -&gt; numpy array (``obj[name]``, ``obj.keys()``);
  * ``row_names``: list of str;
  * ``col_attrs``: per-column attributes (the yi column carries ``ni``, ``measure`` and optionally ``slab``);
  * ``attrs``: object attributes (``digits`` (dict), ``yi.names``, ``vi.names`` and, if present, ``sei.names``,
    ``zi.names``, ``pval.names``, ``ci.lb.names``, ``ci.ub.names``).
Not a DataFrame subclass; ``pandas.DataFrame(obj.to_dict())`` converts.</pre>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>escalc</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
```

## Compared with R

```{raw} html
<div class="status-py"><p><strong>NOT VERIFIED against R.</strong> A Python-only type or constant: R <code>metafor</code> has no function of this name, so there is nothing to compare with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.Escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
