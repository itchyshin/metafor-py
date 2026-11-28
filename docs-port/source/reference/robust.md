```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `robust`

## Signature

```text
def robust(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: robust() for rma_uni and rma_mv fits (robust.rma.uni / robust.rma.mv), all options.</p><p><code>cluster</code>: a column name of <code>x.data</code> or a vector with one value per row of the original data. <code>adjust</code>: True (CR1, factor n/(n-p)), False (CR0), or &#x27;Stata&#x27;/&#x27;Stata1&#x27;/&#x27;Stata2&#x27;. <code>clubSandwich=True</code>: CR2 (or <code>vcov=</code> CR0/CR1/CR1p/CR1S/CR3) with Satterthwaite (or <code>coef_test=</code>, <code>conf_test=</code>, <code>wald_test=</code>) small-sample tests, computed as the R package clubSandwich does. Implemented in w4_robust.py (the diagnostics suite); the earlier rma.mv-only version is kept as <code>_pilot_robust_mv</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>robust</code>, <code>robust.rma.mv</code>, <code>robust.rma.uni</code>.</p>
<p>Reference topic: <code>robust</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/robust.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>robust (rma.uni and rma.mv, including clubSandwich CR2 + Satterthwaite)</dd>
<dt>R reference cases</dt><dd>192 (9 R errors)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>191 (recorded test report). Suite: 385 pass under SciPy 1.18; 341 pass / 44 fail (about 1.4e-10 vs a 1e-10 tolerance) under SciPy 1.16. (recorded test report for the case count; the suite counts were re-run)</dd>
<dt>Unmatched, measured gap</dt><dd>M_assmod/CS/vcov=CR3: R errors on rcond 1.25e-16, Python gets 2.9e-16 (rounding tie on a singular matrix).</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#robust">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>robust</code>)</th><th>Julia (<code>robust</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>robust (rma.uni and rma.mv, including clubSandwich CR2 + Satterthwaite)</td><td>robust (including clubSandwich CR2 and Satterthwaite)</td></tr>
<tr><th>R reference cases</th><td>192 (9 R errors)</td><td>192 (9 are R errors)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>191 (recorded test report). Suite: 385 pass under SciPy 1.18; 341 pass / 44 fail (about 1.4e-10 vs a 1e-10 tolerance) under SciPy 1.16. (recorded test report for the case count; the suite counts were re-run)</td><td>191 matched (recorded test report); end-to-end suite 183 of 183 compared (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>M_assmod/CS/vcov=CR3: R errors on rcond 1.25e-16, Python gets 2.9e-16 (rounding tie on a singular matrix).</td><td>One case: M_assmod/CS/vcov=CR3 is an R error on rcond 1.25e-16, <code>metafor</code> for Python gets 2.9e-16 (a rounding tie on a singular matrix).</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME.</strong> R reference case count: 192 on both. matched count: 191 on both.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | robust rma.uni + rma.mv, incl. clubSandwich CR2 + Satterthwaite (coef/conf/Wald tests) | 192 (9 R errors) | 191 | 191 | M_assmod/CS/vcov=CR3: R errors on rcond 1.25e-16, implementation gets 2.9e-16 (rounding tie on a singular matrix) |

The project notes (overall summary): | the diagnostics suite robust | 341 / 44 (SciPy rounding, below) | end to end 183 / 183 |

The project notes (overall summary): | robust (incl. clubSandwich CR2) | 192 | 191 (suite's own report); 385 pass under the venv | 191 (suite's own report); e2e 183 (re-run) | one rcond tie on a singular matrix |</pre>
```
