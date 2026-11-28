```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `RmaUni`

## Signature

```text
class RmaUni()
```

## Documentation

```{raw} html
<div class="docstring"><p>Fitted model of class c(&quot;rma.uni&quot;, &quot;rma&quot;); attribute names follow R (&#x27;.&#x27; -&gt; &#x27;_&#x27;).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>rma.uni</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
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
<table class="ref"><thead><tr><th></th><th>Python (<code>RmaUni</code>)</th><th>Julia (<code>RmaUni</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td></td><td>rma.uni and rma.ls</td></tr>
<tr><th>R reference cases</th><td></td><td>409</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>403 matched (own re-run: 403 pass, 6 fail).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>ls-norm flat likelihood: alpha2 -37.2 vs R -24.2 (relative 0.54), because R&#x27;s nlminb stops on a flat likelihood. measure=GEN (R reads a yi attribute JSON cannot carry). rma.ls link=identity, optbeta and randhet are not implemented. GENQM needs CompQuadForm farebrother, which is not implemented.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Measured against R (group result). DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the project notes (univariate-model comparison record)</pre>
```
