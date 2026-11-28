```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_mv`

## Signature

```text
def rma_mv(yi=None, V=None, W=None, mods=None, data=None, slab=None, subset=None, random=None, struct=None, intercept=True, method='REML', test='z', dfs='residual', level=95, btt=None, R=None, Rscale='cor', sigma2=None, tau2=None, rho=None, gamma2=None, phi=None, cvvc=False, sparse=False, verbose=False, control=None, digits=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>Fit a multilevel/multivariate meta-analytic model (R: rma.mv).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>rma.mv</code>.</p>
<p>Reference topic: <code>rma.mv</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/rma.mv.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the record lists gaps (see the gap line); no tolerance is recorded; the group &quot;rma_mv: full fits (struct, test, dfs, R, sparse, cvvc, fixed)&quot;, which shares an exported name with it, records &quot;Recorded as matching R (details below)&quot;. Counts not reconciled: 2 of 101 cases are unmatched, but the gap text names 3 structures that differ (sp-SPGAU, two-UN-HCS, sp-SPLIN) plus ucminf. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma_mv: likelihood at R&#x27;s estimates (rtol 1e-8)</dd>
<dt>R reference cases</dt><dd>96 (Python)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>96 of 96 (1 override: two-UN-HCS QM 3.7e-7) (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>two-UN-HCS QM 3.7e-7 (Python, overridden). The 96 of 96 counts this case as a match only through the override: its difference (3.7e-7) is above the stated rtol of 1e-8, so against the stated tolerance it is 95 matching and 1 with a measured gap.</dd>
<dt>Source</dt><dd><code>project notes (multivariate-model comparison record)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>rma_mv: full fits (struct, test, dfs, R, sparse, cvvc, fixed)</dd>
<dt>R reference cases</dt><dd>101 without R error</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 99 of 101 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>R&#x27;s nlminb stops short: about 1e-6 to 1e-4 relative in p-values and tau2 (163 per-case overrides in the tests data folder). sp-SPGAU: R stops on a flat spot, Python reaches a better optimum, so it does not reproduce R. two-UN-HCS: R&#x27;s near-singular fit differs from Python&#x27;s. sp-SPLIN: R&#x27;s nlminb fails, Python returns a fit.</dd>
<dt>Source</dt><dd><code>project notes (multivariate-model comparison record)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 2 of 101 cases are unmatched, but the gap text names 3 structures that differ (sp-SPGAU, two-UN-HCS, sp-SPLIN) plus ucminf. These numbers are not a match count.</strong></p>
<p class="note">The report says 99 of 101 matched, but its gap text names three structures that differ (sp-SPGAU, two-UN-HCS, sp-SPLIN) and ucminf among the R-error cases, so the counts are not reconciled. The 163 override entries are entries in a tolerance file; the report does not say how they relate to the 101 cases. The reports record that the nlminb (nlminb&#x27;s own optimiser) library is not implemented; the user accepted the documented gaps for now (the project notes (multivariate-model comparison record)).</p>
<dl class="ev">
<dt>Group</dt><dd>rma_mv: R errors reproduced as errors</dd>
<dt>R reference cases</dt><dd>11 (7 need missing R packages, skipped)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of 4 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>ucminf (both implementations), sp-SPLIN (Python only).</dd>
<dt>Source</dt><dd><code>project notes (multivariate-model comparison record)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#mv_ll">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>rma_mv</code>)</th><th>Julia (<code>rma_mv</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>rma_mv: likelihood at R&#x27;s estimates (rtol 1e-8)</td><td>rma.mv</td></tr>
<tr><th>R reference cases</th><td>96 (Python)</td><td>101 full fits (without R error); 94 likelihood checks at R&#x27;s estimates that can be fixed</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>96 of 96 (1 override: two-UN-HCS QM 3.7e-7) (recorded test report only)</td><td>Full fits: 97 of 101 matched (recorded test report). Likelihood at R&#x27;s estimates: 93 of 94 (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>two-UN-HCS QM 3.7e-7 (Python, overridden). The 96 of 96 counts this case as a match only through the override: its difference (3.7e-7) is above the stated rtol of 1e-8, so against the stated tolerance it is 95 matching and 1 with a measured gap.</td><td>R&#x27;s nlminb stops short: 1e-6 to 1e-4 in p-values and tau2 (berkey and kon optimizer cases up to 9e-4 in p-values). sp-SPGAU and two-UN-HCS differ because R stops at a worse optimum; two-UN-HCS makes the <code>metafor</code> for Julia raise a convergence error; sp-SPLIN: R&#x27;s nlminb fails and Julia errors like R; ucminf is not implemented. Likelihood check two-UN-HCS QM 3.6e-7.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count DIFFERS: Python 96, Julia 101. matched count: not comparable by number (Python 96, Julia None); read both texts. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (multivariate-model comparison record): | rma_mv, likelihood at R&#x27;s estimates (rtol 1e-8) | 96 py / 94 jl fixable | 96 of 96 (1 override: two-UN-HCS QM 3.7e-7) | 93 of 94 | two-UN-HCS QM 3.6e-7 (Julia) |</pre>
```
