```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `permutest_ls`

## Signature

```text
def permutest_ls(x, exact=False, iter=1000, btt=None, att=None, progbar=False, digits=None, control=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: permutest.rma.ls(). R&#x27;s <code>...</code> names skip.beta / skip.alpha may be given as skip_beta / skip_alpha.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>permutest.rma.ls</code>.</p>
<p>Reference topic: <code>permutest</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/permutest.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line); the group &quot;permutest.rma.uni (exact, random, permci)&quot;, which shares an exported name with it, records &quot;Recorded as matching R (details below)&quot;.</p></div>
<dl class="ev">
<dt>Group</dt><dd>permutest.rma.ls</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>18 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>LSA6 x4: rma.ls refits fail at different permutations (the univariate-model suite rma.ls); p-values differ up to 14%.</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#permutest_ls">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>permutest_ls</code>)</th><th>Julia (<code>permutest_ls</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>permutest.rma.ls</td><td>permutest.rma.ls</td></tr>
<tr><th>R reference cases</th><td>22</td><td>22</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>18 (recorded test report only)</td><td>18 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>LSA6 x4: rma.ls refits fail at different permutations (the univariate-model suite rma.ls); p-values differ up to 14%.</td><td>LSA6 x4: the rma.ls refits fail at different permutations (the univariate-model suite rma.ls implementation); p-values differ by up to 14%.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 22 on both. matched count: 18 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | permutest.rma.ls | 22 | 18 | 18 | LSA6 x4: rma.ls refits fail at different permutations (the univariate-model suite rma.ls implementation); p-values differ up to 14% |</pre>
```
