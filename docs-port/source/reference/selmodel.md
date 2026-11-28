```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `selmodel`

## Signature

```text
def selmodel(x, type=None, alternative='greater', prec=None, subset=None, delta=None, steps=None, decreasing=False, verbose=False, digits=None, control=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: selmodel() / selmodel.rma.uni(). <code>type</code> is matched as R does (grep against the type names).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>selmodel</code>, <code>selmodel.rma.uni</code>.</p>
<p>Reference topic: <code>selmodel</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/selmodel.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>selmodel.rma.uni, all 17 BFGS types</dd>
<dt>R reference cases</dt><dd>212 (35 R errors)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>208 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>The 4 R cases not matched use optimisers that are not implemented (Nelder-Mead, nlminb, stepcon; Rsolnp/nloptr). The 4 counts cases, not optimisers.</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record)</code></dd>
</dl>
<p class="note">NOT VERIFIED (diagnostics record): confint.rma.uni.selmodel.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#selmodel">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>selmodel</code>)</th><th>Julia (<code>selmodel</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>selmodel.rma.uni, all 17 BFGS types</td><td>selmodel (17 BFGS types)</td></tr>
<tr><th>R reference cases</th><td>212 (35 R errors)</td><td>212 (35 are R errors)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>208 (re-run when the comparison was recorded)</td><td>208 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>The 4 R cases not matched use optimisers that are not implemented (Nelder-Mead, nlminb, stepcon; Rsolnp/nloptr). The 4 counts cases, not optimisers.</td><td>4 not implemented: Nelder-Mead, nlminb and stepcon (Rsolnp/nloptr) optimisers.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 212 on both. matched count: 208 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | selmodel.rma.uni, all 17 BFGS types | 212 (35 R errors) | 208 | 208 | 4 not implemented: Nelder-Mead, nlminb, stepcon (Rsolnp/nloptr) |</pre>
```
