```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `register_escalc_methods`

```{raw} html
<p class="rd-title sig-summary">Attach the method functions to the ``Escalc`` class.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.register_escalc_methods(cls=&lt;class &#x27;metafor.escalc.Escalc&#x27;&gt;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L2090-L2130">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Attach the method functions to the ``Escalc`` class.

After this call an ``Escalc`` object supports ``x[...]`` indexing and item assignment
(:func:`getitem_escalc`, :func:`dollar_assign_escalc`), ``len(x)``, ``str(x)`` and ``repr(x)``,
and the methods ``x.summary()``, ``x.aggregate()``, ``x.print()``, ``x.format()``, ``x.head()``
and the static ``Escalc.cbind`` and ``Escalc.rbind``. The package calls this function on import,
so it is only needed after :func:`unregister_escalc_methods`.

Parameters
----------
cls : type, default Escalc
    Class to modify.

Returns
-------
None

See Also
--------
unregister_escalc_methods : Undo this function.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.unregister_escalc_methods()
&gt;&gt;&gt; mf.register_escalc_methods()
&gt;&gt;&gt; dat = mf.escalc(&quot;GEN&quot;, yi=[0.1, 0.2], vi=[0.01, 0.02])
&gt;&gt;&gt; len(dat), dat.head(1).keys()
(2, [&#x27;yi&#x27;, &#x27;vi&#x27;])</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="cls" data-r=""><td><code>cls</code></td><td><em>not in R</em></td><td><code>&lt;class &#x27;metafor.escalc.Escalc&#x27;&gt;</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.register_escalc_methods(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
