```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `profile_rma_ls`

## Signature

```text
def profile_rma_ls(fitted, alpha=None, xlim=None, ylim=None, steps=20, lltol=0.001, progbar=True, parallel='no', ncpus=1, cl=None, plot=False, exp=False, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: profile.rma.ls().</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>profile.rma.ls</code>.</p>
<p>Reference topic: <code>profile.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/profile.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>profile.rma.ls</dd>
<dt>R reference cases</dt><dd>16</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>14 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>The univariate-model suite rma.ls optimum worse at extreme alpha (the ll figures -70.2 vs R -22.5 quoted in the report are Julia&#x27;s); LS_fix, LS_mods.</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profile_ls">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>profile_rma_ls</code>)</th><th>Julia (<code>profile_rma_ls</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>profile.rma.ls</td><td>profile.rma.ls</td></tr>
<tr><th>R reference cases</th><td>16</td><td>16</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>14 (recorded test report only)</td><td>10 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>The univariate-model suite rma.ls optimum worse at extreme alpha (the ll figures -70.2 vs R -22.5 quoted in the report are Julia&#x27;s); LS_fix, LS_mods.</td><td>Follows the univariate-model suite rma.ls gap: <code>metafor</code> for Python&#x27;s optimum is worse at extreme alpha (Julia log-likelihood -70.2 vs R -22.5); LS_fix and LS_mods cases also differ.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 16 on both. matched count DIFFERS: Python 14, Julia 10. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | profile.rma.ls | 16 | 14 | 10 | the univariate-model suite rma.ls optimum worse at extreme alpha (Julia ll -70.2 vs R -22.5); LS_fix, LS_mods |</pre>
```
