```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `RmaMv`

## Signature

```text
class RmaMv()
```

## Documentation

```{raw} html
<div class="docstring"><p>Fitted model of class c(&quot;rma.mv&quot;, &quot;rma&quot;); attribute names follow R (&#x27;.&#x27; -&gt; &#x27;_&#x27;).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>rma.mv</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
```

## Measured against R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> NOT VERIFIED means this function's output has not yet been compared with R's, so treat its results as unchecked. No R comparison is on record for this name in the project's recorded comparison reports. It does not mean the function is wrong.</p><p>The name appears in project notes (diagnostics comparison record): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>RmaMv</code>)</th><th>Julia (<code>RmaMv</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td></td><td>rma.mv</td></tr>
<tr><th>R reference cases</th><td></td><td>101 full fits (without R error); 94 likelihood checks at R&#x27;s estimates that can be fixed</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>Full fits: 97 of 101 matched (recorded test report). Likelihood at R&#x27;s estimates: 93 of 94 (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>R&#x27;s nlminb stops short: 1e-6 to 1e-4 in p-values and tau2 (berkey and kon optimizer cases up to 9e-4 in p-values). sp-SPGAU and two-UN-HCS differ because R stops at a worse optimum; two-UN-HCS makes the <code>metafor</code> for Julia raise a convergence error; sp-SPLIN: R&#x27;s nlminb fails and Julia errors like R; ucminf is not implemented. Likelihood check two-UN-HCS QM 3.6e-7.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Measured against R (group result). DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the project notes (multivariate-model comparison record)</pre>
```
