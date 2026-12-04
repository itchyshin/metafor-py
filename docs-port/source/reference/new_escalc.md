```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `new_escalc`

```{raw} html
<p class="rd-title sig-summary">Build an ``Escalc`` object with the full set of attributes.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.new_escalc(</span><span class="sig-l">    columns, kinds=None, colattrs=None, attrs=None, row_names=None, auto=None,</span><span class="sig-l">    levels=None, cls=(&#x27;escalc&#x27;, &#x27;data.frame&#x27;), digits</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L467-L557">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Build an ``Escalc`` object with the full set of attributes.

Use this to turn ordinary columns into an object that behaves like the output of
:func:`~metafor.escalc`, with control over column types, per-column attributes (such as ``ni``,
``slab``, ``measure``), row names and object attributes such as ``yi.names`` and ``digits``.
Most users get such objects from :func:`~metafor.escalc` and do not need this function.

Parameters
----------
columns : dict or list of tuple
    Ordered mapping of column name to array_like, or a list of ``(name, array)`` pairs (so that
    names may repeat).
kinds : dict, optional
    Column name to storage type: ``&quot;double&quot;``, ``&quot;integer&quot;``, ``&quot;logical&quot;``, ``&quot;character&quot;``
    or ``&quot;factor&quot;``. The default is to infer the type from the values.
colattrs : dict, optional
    Column name to a dict of column attributes, for example
    ``{&quot;yi&quot;: {&quot;ni&quot;: [...], &quot;slab&quot;: [...], &quot;measure&quot;: [&quot;RR&quot;]}}``.
attrs : dict, optional
    Object attributes, for example ``yi.names``, ``vi.names``, ``sei.names``, ``zi.names``,
    ``pval.names``, ``ci.lb.names``, ``ci.ub.names`` (lists of the column names that hold these
    quantities) and ``digits``.
row_names : list, optional
    Row names (int or str). Default is 1, 2, ... (automatic).
auto : bool, optional
    Whether the row names are automatic. Inferred from ``row_names`` when None.
levels : dict, optional
    Column name to the levels of a ``&quot;factor&quot;`` column.
cls : tuple of str, default (&quot;escalc&quot;, &quot;data.frame&quot;)
    Class labels stored on the object.
digits : int or dict or None, optional
    Value of the ``digits`` attribute. If not given, all groups use 4 decimals; None stores no
    ``digits`` attribute.

Returns
-------
Escalc
    The new object.

See Also
--------
escalc : Compute effect sizes and sampling variances.
escalc_info : Inspect the attributes of an object.
copy_escalc : Deep copy of an object.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.new_escalc({&quot;yi&quot;: [0.1, 0.2], &quot;vi&quot;: [0.01, 0.02]},
...                     attrs={&quot;yi.names&quot;: [&quot;yi&quot;], &quot;vi.names&quot;: [&quot;vi&quot;]},
...                     row_names=[&quot;s1&quot;, &quot;s2&quot;], digits=2)
&gt;&gt;&gt; mf.escalc_info(dat)[&quot;row_names&quot;]
[&#x27;s1&#x27;, &#x27;s2&#x27;]
&gt;&gt;&gt; len(dat)
2</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="columns" data-r=""><td><code>columns</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="kinds" data-r=""><td><code>kinds</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="colattrs" data-r=""><td><code>colattrs</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="attrs" data-r=""><td><code>attrs</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="row_names" data-r=""><td><code>row_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="auto" data-r=""><td><code>auto</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="levels" data-r=""><td><code>levels</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="cls" data-r=""><td><code>cls</code></td><td><em>not in R</em></td><td><code>(&#x27;escalc&#x27;, &#x27;data.frame&#x27;)</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="digits" data-r=""><td><code>digits</code></td><td><em>not in R</em></td><td><code>unset</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.new_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
