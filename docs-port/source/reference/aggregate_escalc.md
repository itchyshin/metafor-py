```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `aggregate_escalc`

## Signature

```text
def aggregate_escalc(x, cluster=None, time=None, obs=None, V=None, struct='CS', rho=None, phi=None, weighted=True, checkpd=True, fun=None, na_rm=True, addk=False, subset=None, select=None, digits=<object object at 0x10aeb80e0>, var_names=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: aggregate.escalc(). See the module docstring for how <code>cluster</code>/<code>time</code>/<code>obs</code>/<code>V</code>/ <code>subset</code> are interpreted; <code>select</code> is a list of column names or 0-based positions.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>aggregate.escalc</code>.</p>
<p>Reference topic: <code>aggregate.escalc</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/aggregate.escalc.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the total number of R cases is not stated; no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>escalc methods (escalc methods suite)</dd>
<dt>R reference cases</dt><dd>not stated in the reports read</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>240 pass, 0 fail (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none reported</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">The report does not say which methods the 240 cases cover.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc_methods">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>aggregate_escalc</code>)</th><th>Julia (<code>aggregate</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>escalc methods (escalc methods suite)</td><td>escalc-class methods (cbind, rbind, aggregate, print, subsetting)</td></tr>
<tr><th>R reference cases</th><td>not stated in the reports read</td><td>no separate count in the project notes (overall summary) (these methods sit inside the escalc reference)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>240 pass, 0 fail (re-run when the comparison was recorded)</td><td>296 pass, 0 fail, plus 1 broken test (re-run, the project notes).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none reported</td><td></td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: not comparable by number (Python None, Julia None); read both texts. matched count DIFFERS: Python 240, Julia 296. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (overall summary): | escalc methods | 240 / 0 | 296 / 0 (+1 broken) |</pre>
```
