```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `Matreg`

## Signature

```text
class Matreg(dict)
```

## Documentation

```{raw} html
<p class="note">This name has no docstring of its own in <code>metafor</code> for Python at build time.</p>
```

## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>matreg</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
```

## Measured against R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> NOT VERIFIED means this function's output has not yet been compared with R's, so treat its results as unchecked. No R comparison is on record for this name in the project's recorded comparison reports. It does not mean the function is wrong.</p><p>The name appears in project notes (multivariate-model comparison record): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>Matreg</code>)</th><th>Julia (<code>Matreg</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td></td><td>matreg</td></tr>
<tr><th>R reference cases</th><td></td><td>23</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>23 of 23 (1e-10; aggregate re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>None for the reference cases. print, summary, confint and predict for matreg objects are not implemented and are NOT VERIFIED.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Measured against R (group result). DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the project notes (multivariate-model comparison record)</pre>
```
