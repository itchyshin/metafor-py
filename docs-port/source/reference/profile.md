```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `profile`

## Signature

```text
def profile(fitted, *args, **kw)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: profile() generic for rma.uni and rma.mv fits (dispatch on the class).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>profile.rma.uni</code>, <code>profile.rma.mv</code>.</p>
<p>Reference topic: <code>profile.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/profile.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>profile.rma.uni, profile.rma.mv</dd>
<dt>R reference cases</dt><dd>30</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>30 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>mv override rtol 1e-5 (ll gap 1.3e-6).</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">NOT VERIFIED (diagnostics record): profile options pred/blup/time and plots.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profile">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>profile</code>)</th><th>Julia (<code>profile_rma_mv, profile_rma_uni</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>profile.rma.uni, profile.rma.mv</td><td>profile.rma.uni and profile.rma.mv</td></tr>
<tr><th>R reference cases</th><td>30</td><td>30</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>30 (re-run when the comparison was recorded)</td><td>30 matched (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>mv override rtol 1e-5 (ll gap 1.3e-6).</td><td>rma.mv: log-likelihood gap 1.3e-6 (override rtol 1e-5).</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 30 on both. matched count: 30 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | profile.rma.uni, profile.rma.mv | 30 | 30 | 30 | mv override rtol 1e-5 (ll gap 1.3e-6) |</pre>
```
