```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fitstats`

## Signature

```text
def fitstats(x, *others, REML=None, names=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: fitstats.rma(): a (5 x n) matrix with rows logLik, deviance, AIC, BIC, AICc; returned as {column name: {row name: value}} (columns are &#x27;ML&#x27;/&#x27;REML&#x27; for one model).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>fitstats</code>, <code>fitstats.rma</code>.</p>
<p>Reference topic: <code>fitstats</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/fitstats.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line); the Compared with R entry for weights.rma.uni / .rma.mh / .rma.peto / .rma.mv / .rma.glmm records &quot;Recorded as matching R (details below)&quot;. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence)</dd>
<dt>R reference cases</dt><dd>1295</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1293 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper 2.3535 vs 2.3114, rel 1.8e-2).</dd>
<dt>Source</dt><dd><code>project notes (univariate-model comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
```

```{raw} html
<div class="notice"><p><strong>Caution.</strong> logLik and AIC were checked against R in one worked example only (the REML example on the Examples pages), not in the recorded test reports; in that example the printed block (logLik, deviance, AIC, BIC, AICc) was compared with R as printed text and matches; nobs and df_residual were not checked.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>fitstats</code>)</th><th>Julia (<code>fitstats</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence)</td><td>Result methods: predict, confint, anova, coef, vcov, residuals, influence, blup, ranef, fitstats, weights</td></tr>
<tr><th>R reference cases</th><td>1295</td><td>1295</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>1293 (re-run when the comparison was recorded)</td><td>1291 matched (recorded test report; the univariate-model suite reports its re-run, it could not be itemised the Julia suite, which prints aggregate failures).</td></tr>
<tr><th>Unmatched, measured gap</th><td>confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper 2.3535 vs 2.3114, rel 1.8e-2).</td><td>confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper bound 2.3535 vs 2.3114, relative 1.8e-2).</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 1295 on both. matched count DIFFERS: Python 1293, Julia 1291. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (univariate-model comparison record): | methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence) | 1295 | 1293 | 1291 | confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper 2.3535 vs 2.3114, rel 1.8e-2) |

The project notes (overall summary): | methods: predict, confint, anova, coef, vcov, residuals, influence, blup, ranef | 1295 | 1293 (re-run) | 1291 (suite's own report) | confint ls REML upper bound 2.3535 vs 2.3114 (rel 1.8e-2) |</pre>
```
