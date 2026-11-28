```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `matreg`

## Signature

```text
def matreg(y, x=None, R=None, n=None, V=None, cov=False, means=None, ztor=False, nearpd=False, level=95, digits=None)
```

## Documentation

```{raw} html
<p class="note">This name has no docstring of its own in <code>metafor</code> for Python at build time.</p>
```

## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>matreg</code>.</p>
<p>Reference topic: <code>matreg</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/matreg.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>matreg (n and V branches, cov, means, ztor, nearpd, formula)</dd>
<dt>R reference cases</dt><dd>23</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>23 of 23 (1e-10) (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>none; print/summary/confint/predict NOT VERIFIED (not implemented).</dd>
<dt>Source</dt><dd><code>project notes (multivariate-model comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#matreg">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>matreg</code>)</th><th>Julia (<code>matreg</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>matreg (n and V branches, cov, means, ztor, nearpd, formula)</td><td>matreg</td></tr>
<tr><th>R reference cases</th><td>23</td><td>23</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>23 of 23 (1e-10) (recorded test report only)</td><td>23 of 23 (1e-10; aggregate re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none; print/summary/confint/predict NOT VERIFIED (not implemented).</td><td>None for the reference cases. print, summary, confint and predict for matreg objects are not implemented and are NOT VERIFIED.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 23 on both. matched count: 23 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (multivariate-model comparison record): | matreg (n and V branches, cov, means, ztor, nearpd, formula) | 23 | 23 of 23 (1e-10) | 23 of 23 (1e-10) | none; print/summary/confint/predict NOT VERIFIED (not implemented) |</pre>
```
