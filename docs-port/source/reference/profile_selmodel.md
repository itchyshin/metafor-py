```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `profile_selmodel`

## Signature

```text
def profile_selmodel(fitted, tau2=None, delta=None, xlim=None, ylim=None, steps=20, lltol=0.001, progbar=True, parallel='no', ncpus=1, cl=None, plot=False, exp=False, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: profile.rma.uni.selmodel().</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>profile.rma.uni.selmodel</code>.</p>
<p>Reference topic: <code>profile.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/profile.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>profile.rma.uni.selmodel</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profile_sel">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>profile_selmodel</code>)</th><th>Julia (<code>profile_selmodel</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>profile.rma.uni.selmodel</td><td>profile.rma.uni.selmodel</td></tr>
<tr><th>R reference cases</th><td>17</td><td>17</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>17 (recorded test report only)</td><td>17 matched (recorded test report, the diagnostics suite table).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 17 on both. matched count: 17 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | profile.rma.uni.selmodel | 17 | 17 | 17 | none |</pre>
```
