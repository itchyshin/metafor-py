```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_bias_result`

```{raw} html
<p class="rd-title sig-summary">Text that R&#x27;s print() writes for an fsn / regtest / ranktest / tes / hc / hettest / vif / influence result.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_bias_result(x, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py#L588-L595">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Text that R&#x27;s print() writes for an fsn / regtest / ranktest / tes / hc / hettest / vif / influence result.</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r=""><td><code>x</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="kw" data-r=""><td><code>**kw</code></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Collects further keyword arguments.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;render_bias_result (every model class and edge inputs; values, draws, printed text and plot outcome)&quot;, matched: 321 of 327 recorded R cases and the record lists gaps (see the gap line); for the group &quot;print() of fsn, regtest, ranktest, tes, hc, hettest, vif and influence results through the dispatcher (printed text)&quot;, matched: 41 of 41 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>render_bias_result (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>327</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>321 of the 327 compared R cases matched, 6 did not; 0 of the 327 are R errors, which Python also raised with the same text in 0; first comparison 321 of 327; 1 regression (matched in the first comparison, not matched now) (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-bias-tests-allclasses-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match. 3 case(s) (uzy_FE/regtest/default/printd, uzy_REML/regtest/default/printd, VZY/regtest/vi/printd): R numerical noise: all yi equal: printed sign of a statistic that is a rounding error (R 4.9e-15, implementation -4.5e-16; the value case passes; jitter moves R by 1.3e-12); 2 case(s) (uk2_DL/fsn/default/printd, uk2_DL/hc/default/printd): R numerical noise: printed last digit: the value sits on a decimal rounding tie and R and <code>metafor</code> for Python differ in the last bits (value case passes); 1 case(s) (uk2_REML/hettest/boot=False/printd): REGRESSION (matched in the first comparison, not matched now): hettest on the two-study model uk2_REML with boot = FALSE. R returns a statistic of about 1e-15 and p = 0.99999997; the package now returns a missing value for both. Cause: a new rule that returns a missing value when the residual degrees of freedom are 0, which is right for regtest and was applied too widely to hettest. A difference of the package (the record&#x27;s own class text states the direction the wrong way round: R gives numbers, the package a missing value)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 321 of 327; the post-fix rerun matched 321 of 327. 1 case changed from not matched to matched; 1 case changed from matched to not matched (REGRESSIONS, stated in the line on what differed): uk2_REML/hettest/boot=False/printd. 379 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. Port fix of 9 December 2026: tes() with a zero sampling variance now stops with R&#x27;s own message; the comparison was not changed. A knife-edge case of hettest with few studies was looked at and left as it is. </p>
<dl class="ev">
<dt>Group</dt><dd>print() of fsn, regtest, ranktest, tes, hc, hettest, vif and influence results through the dispatcher (printed text)</dd>
<dt>R reference cases</dt><dd>41</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>41 of the 41 R cases matched, 0 did not; 0 of the 41 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-printers-selperm-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun, second: the first comparison gave 191 of 210 (printers); <code>metafor</code> for Python was then fixed (class-check texts, number formatting in format_real) and only the Python side was rerun, which gave 200 of 210; after further fixes elsewhere in the package it was rerun once more on 6 December 2026 and gave 200 of 210, with no case changed in either direction. Each rerun used the same stored R results and the same tolerances. The comparison is not blind to these results. Of the 200 matches in this comparison, 11 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#biasall_render_bias_result">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_bias_result(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
