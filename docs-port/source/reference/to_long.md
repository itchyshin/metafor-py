```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `to_long`

## Signature

```text
def to_long(measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None, sd2i=None, xi=None, mi=None, ri=None, ti=None, sdi=None, ni=None, data=None, slab=None, subset=None, add=0.5, to='none', drop00=False, vlong=False, append=True, var_names=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>Convert summary data to the long format (R: to.long()).</p><p>Returns an <code>RFrame</code>. <code>ai</code>, <code>bi</code>, ... (and <code>slab</code>) are arrays or names of columns of <code>data</code>; <code>subset</code> is a logical mask or 1-based positions (R semantics); <code>append</code> is True/False, 1-based column positions or (partial) column names; <code>var_names</code> replaces R&#x27;s <code>var.names</code>. The na.action is read from <code>OPTIONS</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>to.long</code>.</p>
<p>Reference topic: <code>to.long</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/to.long.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded. Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>reshape (to.long, to.wide, to.table, rcalc, bldiag)</dd>
<dt>R reference cases</dt><dd>978</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 979 (re-run) (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count.</strong></p>
<p class="note">The pass count (979) is one above the R case count (978) and the reports do not explain this.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>to_long</code>)</th><th>Julia (<code>to_long</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>reshape (to.long, to.wide, to.table, rcalc, bldiag)</td><td>to.long, to.wide, to.table, rcalc, bldiag, blsplit</td></tr>
<tr><th>R reference cases</th><td>978</td><td>978 (to.long 389, to.table 364, to.wide 59, rcalc 87, blsplit 32, bldiag 47)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): 979 (re-run) (re-run when the comparison was recorded)</td><td>978 pass (own re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 978 on both. matched count DIFFERS: Python 979, Julia 978. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (overall summary): | reshape (to.long, to.wide, to.table, rcalc, bldiag) | 978 | 979 (re-run) | 978 (re-run) | none |

The project notes (overall summary): | reshape | 979 / 0 | 978 / 0 |</pre>
```
