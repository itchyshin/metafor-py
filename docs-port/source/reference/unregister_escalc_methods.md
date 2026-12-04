```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `unregister_escalc_methods`

```{raw} html
<p class="rd-title sig-summary">Restore the attributes that :func:`register_escalc_methods` replaced.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.unregister_escalc_methods(cls=&lt;class &#x27;metafor.escalc.Escalc&#x27;&gt;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L2133-L2167">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Restore the attributes that :func:`register_escalc_methods` replaced.

Methods that the class did not have before are removed again, and replaced ones are put
back. Calling it twice does nothing the second time.

Parameters
----------
cls : type, default Escalc
    Class to restore.

Returns
-------
None

See Also
--------
register_escalc_methods : Attach the method functions.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.unregister_escalc_methods()
&gt;&gt;&gt; mf.register_escalc_methods()
&gt;&gt;&gt; mf.escalc(&quot;GEN&quot;, yi=[0.1], vi=[0.01])[&quot;yi&quot;].tolist()
[0.1]</pre>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.unregister_escalc_methods(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
