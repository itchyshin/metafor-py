```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `Escalc`

## Signature

```text
class Escalc(columns, measure=None, ni=None, yi_name='yi', vi_name='vi', row_names=None, attrs=None, col_attrs=None, slab=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>Result of escalc(): an ordered set of named numpy columns including the &#x27;yi&#x27; and &#x27;vi&#x27; columns.</p><p>R&#x27;s <code>data.frame</code> of class <code>escalc</code> is modelled as: * <code>_cols</code>: ordered mapping column name -&gt; numpy array (<code>obj[name]</code>, <code>obj.keys()</code>); * <code>row_names</code>: list of str; * <code>col_attrs</code>: per-column attributes (the yi column carries <code>ni</code>, <code>measure</code> and optionally <code>slab</code>); * <code>attrs</code>: object attributes (<code>digits</code> (dict), <code>yi.names</code>, <code>vi.names</code> and, if present, <code>sei.names</code>, <code>zi.names</code>, <code>pval.names</code>, <code>ci.lb.names</code>, <code>ci.ub.names</code>). Not a DataFrame subclass; <code>pandas.DataFrame(obj.to_dict())</code> converts.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>escalc</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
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
<table class="ref"><thead><tr><th></th><th>Python (<code>Escalc</code>)</th><th>Julia (<code>Escalc</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td></td><td>escalc: effect sizes and sampling variances</td></tr>
<tr><th>R reference cases</th><td></td><td>2491 (R reference cases, the coverage record)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>2253 pass, 0 fail (own re-run, the project notes).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>RTET agrees to 2e-9 on the same arm64 machine only. R on arm64 uses fused multiply-adds; the tetrachoric and conv_2x2 implementations mirror them and match R on arm64 only (the project notes). conv.fivenum is listed separately.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Measured against R (group result). DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the coverage record</pre>
```
