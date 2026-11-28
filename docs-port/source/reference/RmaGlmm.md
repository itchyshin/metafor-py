```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `RmaGlmm`

## Signature

```text
class RmaGlmm()
```

## Documentation

```{raw} html
<div class="docstring"><p>Result of rma_glmm() (class c(&quot;rma.glmm&quot;, &quot;rma&quot;)); attribute names follow R (&#x27;.&#x27; -&gt; &#x27;_&#x27;).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>rma.glmm</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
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
<table class="ref"><thead><tr><th></th><th>Python (<code>RmaGlmm</code>)</th><th>Julia (<code>RmaGlmm</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td></td><td>rma.glmm fits</td></tr>
<tr><th>R reference cases</th><td></td><td>336 of 339</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>241 match, 35 unmatched, 49 R errors reproduced with R&#x27;s exact message (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>UM.RS se 0.4 to 3.7% (exact Hessian vs lme4 finite differences), one cor case 21%; CM.EL optimizer sweeps; 3 non-converged CM.EL cases; RR, RD, PR and PLN are not implemented.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Measured against R (group result). DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the coverage record</pre>
```
