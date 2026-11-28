```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vif`

## Signature

```text
def vif(x, btt=None, att=None, table=False, reestimate=False, sim=False, progbar=True, seed=None, digits=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: vif.rma(). The simulation option (<code>sim</code>, random permutations of the model matrix) is not implemented.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>vif</code>, <code>vif.rma</code>.</p>
<p>Reference topic: <code>vif</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/vif.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>publication-bias and diagnostic tests (trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</dd>
<dt>R reference cases</dt><dd>603 (51 are R errors)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>603 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none for Python.</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">vif(sim) and vif(reestimate) on rma.mv are listed under NOT VERIFIED in the diagnostics record.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>vif</code>)</th><th>Julia (<code>vif</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>publication-bias and diagnostic tests (trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</td><td>Publication bias and related tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif</td></tr>
<tr><th>R reference cases</th><td>603 (51 are R errors)</td><td>603 (51 are R errors)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>603 (re-run when the comparison was recorded)</td><td>597 matched (recorded test report; the aggregate suite passes in the run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none for Python.</td><td>5 vif reestimate=TRUE cases on rma.mv are not implemented in Julia and are NOT VERIFIED.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 603 on both. matched count DIFFERS: Python 603, Julia 597. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif | 603 (51 R errors) | 603 | 597 | 5 vif reestimate=TRUE on rma.mv NOT IMPLEMENTED (counted as skipped, NOT VERIFIED) |

The project notes (overall summary): | bias: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif | 603 | 603 (re-run) | 597 (suite's own report) | 5 vif reestimate on rma.mv not implemented in Julia, NOT VERIFIED |</pre>
```
