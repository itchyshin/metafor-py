```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_mh`

## Signature

```text
def rma_mh(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None, measure='OR', data=None, slab=None, subset=None, add=0.5, to='only0', drop00=True, correct=True, level=95, verbose=False, digits=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: rma.mh() (OR, RR, RD, IRR, IRD).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>rma.mh</code>.</p>
<p>Reference topic: <code>rma.mh</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/rma.mh.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma.mh, rma.peto and their methods</dd>
<dt>R reference cases</dt><dd>137</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>137 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (univariate-model comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#mhpeto">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>rma_mh</code>)</th><th>Julia (<code>rma_mh</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>rma.mh, rma.peto and their methods</td><td>rma.mh and rma.peto</td></tr>
<tr><th>R reference cases</th><td>137</td><td>137 (with their methods)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>137 (re-run when the comparison was recorded)</td><td>137 matched (recorded test report; the aggregate suite passes in the run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 137 on both. matched count: 137 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (univariate-model comparison record): | rma.mh, rma.peto and methods | 137 | 137 | 137 | none |

The project notes (overall summary): | rma.mh, rma.peto and methods | 137 | 137 (re-run) | 137 (suite's own report) | none |</pre>
```
