```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `default_digits`

```{raw} html
<p class="rd-title sig-summary">Default ``digits`` setting stored in an ``Escalc`` object.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.default_digits(v=4)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L176-L203">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Default ``digits`` setting stored in an ``Escalc`` object.

Parameters
----------
v : int, default 4
    Number of decimal places.

Returns
-------
dict
    Dictionary with the entries ``est``, ``se``, ``test``, ``pval``, ``ci``, ``var``, ``sevar``,
    ``fit`` and ``het`` (the groups of quantities that are printed), all set to ``v``.

See Also
--------
escalc : The ``digits`` argument sets these values.
format_escalc : Uses them when formatting an ``Escalc`` object.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.default_digits(3)[&quot;est&quot;]
3
&gt;&gt;&gt; sorted(mf.default_digits())
[&#x27;ci&#x27;, &#x27;est&#x27;, &#x27;fit&#x27;, &#x27;het&#x27;, &#x27;pval&#x27;, &#x27;se&#x27;, &#x27;sevar&#x27;, &#x27;test&#x27;, &#x27;var&#x27;]</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="v" data-r=""><td><code>v</code></td><td><em>not in R</em></td><td><code>4</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.default_digits(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
