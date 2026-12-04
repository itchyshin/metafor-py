```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `load_dataset`

```{raw} html
<p class="rd-title sig-summary">Load a bundled metadat dataset as a ``pandas.DataFrame``.  ``name`` may be &#x27;dat.bcg&#x27; or &#x27;bcg&#x27;.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.load_dataset(name, element=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/datasets.py#L265-L288">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Load a bundled metadat dataset as a ``pandas.DataFrame``.  ``name`` may be &#x27;dat.bcg&#x27; or &#x27;bcg&#x27;.

Column types come from the codebook (see the module docstring); factors are ``pandas.Categorical`` with R&#x27;s level
order.  A dataset that is a list in R (dat.lim2014, dat.maire2019, dat.metap, dat.moura2021) comes back as a dict
of its elements, or only the element ``element``: data frames as DataFrames, matrices as DataFrames with row and
column names, numeric vectors as float64 arrays, phylogenetic trees as Newick strings (see ``vcv_phylo()``).</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="name" data-r=""><td><code>name</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="element" data-r=""><td><code>element</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.load_dataset(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
