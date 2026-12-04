```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `escalc_info`

```{raw} html
<p class="rd-title sig-summary">Summarise the structure and attributes of an ``Escalc`` object.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.escalc_info(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L594-L627">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Summarise the structure and attributes of an ``Escalc`` object.

Parameters
----------
x : Escalc
    Object to inspect.

Returns
-------
dict
    With keys ``names`` (column names), ``kinds`` (storage types), ``cattrs`` (column
    attributes), ``levels`` (factor levels), ``row_names``, ``row_names_auto`` (whether the row
    names are the automatic 1, 2, ...), ``attrs`` (object attributes such as ``digits`` and
    ``yi.names``), ``class`` and ``nrow``.

See Also
--------
new_escalc : Build an object with explicit attributes.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(&quot;GEN&quot;, yi=[0.1, 0.2], vi=[0.01, 0.02])
&gt;&gt;&gt; info = mf.escalc_info(dat)
&gt;&gt;&gt; info[&quot;names&quot;], info[&quot;nrow&quot;], info[&quot;class&quot;]
([&#x27;yi&#x27;, &#x27;vi&#x27;], 2, [&#x27;escalc&#x27;, &#x27;data.frame&#x27;])
&gt;&gt;&gt; info[&quot;attrs&quot;][&quot;yi.names&quot;]
[&#x27;yi&#x27;]</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r=""><td><code>x</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name does not appear in any of the recorded test reports against R <code>metafor</code> 5.3-4 (a worked example or cross-check noted on this page is separate from those reports).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.escalc_info(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
