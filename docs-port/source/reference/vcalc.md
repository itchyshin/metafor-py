```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcalc`

## Signature

```text
def vcalc(vi, cluster, subgroup=None, obs=None, type=None, time1=None, time2=None, grp1=None, grp2=None, w1=None, w2=None, data=None, rho=None, phi=None, rvars=None, checkpd=True, nearpd=False, sparse=False, retdat=False)
```

## Documentation

```{raw} html
<div class="docstring"><p>Dense (k x k) matrix V (R: vcalc()). <code>rvars</code> is a list of column names of <code>data</code> (or a string &#x27;first:last&#x27; naming a range of columns in the column order of <code>data</code>).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>vcalc</code>.</p>
<p>Reference topic: <code>vcalc</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/vcalc.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>vcalc (matrix/list rho, nearpd, sparse, rvars, time/grp)</dd>
<dt>R reference cases</dt><dd>32</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>32 of 32 (1e-10) (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (multivariate-model comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#vcalc">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>vcalc</code>)</th><th>Julia (<code>vcalc</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>vcalc (matrix/list rho, nearpd, sparse, rvars, time/grp)</td><td>vcalc</td></tr>
<tr><th>R reference cases</th><td>32</td><td>32</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>32 of 32 (1e-10) (recorded test report only)</td><td>32 of 32 (1e-10; aggregate re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 32 on both. matched count: 32 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (multivariate-model comparison record): | vcalc (matrix/list rho, nearpd, sparse, rvars, time/grp) | 32 | 32 of 32 (1e-10) | 32 of 32 (1e-10) | none |</pre>
```
