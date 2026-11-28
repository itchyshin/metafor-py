```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `AIC`

## Signature

```text
def AIC(x, *others, k=2, correct=False, names=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: AIC.rma(); with several models returns data.frame-like dict(df, AIC).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>AIC.matreg</code>, <code>AIC.rma</code>.</p>
<p>Reference topic: <code>methods.matreg</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/methods.matreg.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> NOT VERIFIED means this function's output has not yet been compared with R's, so treat its results as unchecked. No R comparison is on record for this name in the project's recorded comparison reports. It does not mean the function is wrong.</p><p>The name does not appear in any of the recorded test reports.</p></div>
```

```{raw} html
<div class="notice"><p><strong>Caution.</strong> AIC was checked against R in one worked example only (the REML example on the Examples pages), not in the recorded test reports. It stays NOT VERIFIED here because the test reports do not name it.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>AIC</code>)</th><th>Julia (<code>AIC, matreg_AIC</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>NOT VERIFIED against R</td><td>Julia site wording: Group member, not itemised</td></tr>
<tr><th>Group</th><td></td><td>Result methods: predict, confint, anova, coef, vcov, residuals, influence, blup, ranef, fitstats, weights</td></tr>
<tr><th>R reference cases</th><td></td><td>1295</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td></td><td>1291 matched (recorded test report; the univariate-model suite reports its re-run, it could not be itemised the Julia suite, which prints aggregate failures).</td></tr>
<tr><th>Unmatched, measured gap</th><td></td><td>confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper bound 2.3535 vs 2.3114, relative 1.8e-2).</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> Status differs: Python is NOT VERIFIED against R, Julia is Group member, not itemised. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">Julia report source tag (no verbatim line recorded on the Julia side): The project notes (overall summary); the project notes (univariate-model comparison record)</pre>
```
