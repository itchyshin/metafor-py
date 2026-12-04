```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcv_phylo`

```{raw} html
<p class="rd-title sig-summary">Brownian-motion covariance matrix of the tips of a tree, as ape::vcv.phylo(): element (i, j) is the length of the path that tips i and j share from the root (a root edge is ignored).  ``tree`` is a Newick string (for example ``load_dataset(&quot;dat.moura2021&quot;, &quot;tree&quot;)``).  With ``corr=True`` the correlation matrix is returned.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcv_phylo(tree, corr=False)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/datasets.py#L375-L406">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Brownian-motion covariance matrix of the tips of a tree, as ape::vcv.phylo(): element (i, j) is the length of
the path that tips i and j share from the root (a root edge is ignored).  ``tree`` is a Newick string (for example
``load_dataset(&quot;dat.moura2021&quot;, &quot;tree&quot;)``).  With ``corr=True`` the correlation matrix is returned.

Returns ``(matrix, tip_labels)``, tips in the order they appear in the Newick string (ape&#x27;s order); the tuple can
be passed as an element of ``R=`` in ``rma_mv()``.  A tree without branch lengths raises an error (in R, give it
lengths first, e.g. ``ape::compute.brlen()``).</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="tree" data-r=""><td><code>tree</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="corr" data-r=""><td><code>corr</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name appears in project notes (rma.glmm and utilities comparison record): 2 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcv_phylo(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
