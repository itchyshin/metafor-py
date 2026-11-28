```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `permutest`

## Signature

```text
def permutest(x, exact=False, iter=1000, btt=None, permci=False, progbar=False, digits=None, control=None, rng=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: permutest() / permutest.rma.uni().</p><p>Extra arguments in <code>**ddd</code> (R&#x27;s <code>...</code>): <code>seed</code> (seeds the random version; see module docstring), <code>tol</code> (alias of control comptol), <code>fixed</code> (for btt strings). <code>rng</code> is a numpy Generator or an integer seed and is only used when the random-draw test is run. <code>exact=&quot;i&quot;</code> returns the number of iterations an exact test would need.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>permutest</code>, <code>permutest.rma.ls</code>, <code>permutest.rma.uni</code>.</p>
<p>Reference topic: <code>permutest</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/permutest.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>permutest.rma.uni (exact, random, permci)</dd>
<dt>R reference cases</dt><dd>50</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>50 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none recorded for the 50 cases</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">Random numbers: the random version uses the code&#x27;s own copy of R&#x27;s generator (set.seed, Mersenne-Twister, sample), so the same seed gives R&#x27;s permutations; only if you pass rng= does it use NumPy&#x27;s generator, and then the draws do not match R&#x27;s. The report counts the random case among the 50 matched cases.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#permutest">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>permutest</code>)</th><th>Julia (<code>permutest</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>permutest.rma.uni (exact, random, permci)</td><td>permutest.rma.uni</td></tr>
<tr><th>R reference cases</th><td>50</td><td>50</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>50 (re-run when the comparison was recorded)</td><td>50 matched (recorded test report). Random draws use R&#x27;s own generator.</td></tr>
<tr><th>Unmatched, measured gap</th><td>none recorded for the 50 cases</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 50 on both. matched count: 50 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | permutest.rma.uni (exact, random with R&#x27;s own RNG, permci) | 50 | 50 | 50 | none |</pre>
```
