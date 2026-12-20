```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `set_na_action`

```{raw} html
<p class="rd-title sig-summary">R: options(na.action = value); returns the previous value (the new one is not checked: R checks it when a model is fitted, with &quot;Unknown &#x27;na.action&#x27; specified under options().&quot;).</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.set_na_action(value=&quot;na.omit&quot;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/rma_util.py#L19-L24">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">R: options(na.action = value); returns the previous value (the new one is not checked: R checks it when a model is
fitted, with &quot;Unknown &#x27;na.action&#x27; specified under options().&quot;).</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="value" data-r=""><td><code>value</code></td><td><em>not in R</em></td><td><code>&quot;na.omit&quot;</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>options(na.action) handling: fits, fitted, residuals, weights, update under na.omit / na.exclude / na.pass / na.fail; get / set of the option</dd>
<dt>R reference cases</dt><dd>78</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>78 of the 78 R cases matched, 0 did not; 17 of the 78 are R errors, which Python also raised with the same text in 17 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; rerun again on 7 December 2026 in the same way: post-fix rerun, not blind; run again on 8 December 2026 after one repair of the comparison script with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-rarray-mv-update-r2-12dec/py-update-simulate-allclasses); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/us); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/us); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/us))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes and edge inputs (missing values, k = 1 and 2, zero variance, constant yi, ties); each case is counted for the R function its call exercises. Simulation is compared only with seeded draws (set.seed streams); unseeded draws are not compared. Not covered: rma_glmm beyond one 10-study odds-ratio table (UM.FS, UM.RS, CM.AL, CM.EL; no IRR, moderators only ~x1 or ~x2); rma_mv beyond ~1|slab, ~1|cl and a two-term list (no struct, R or V matrices); selmodel and robust objects; update of fits made through other call styles; plots, anova and predict on updated fits. Names are compared only where the Python result carries names. R was run again with one input moved by 1e-12: no failure is R numerical noise, but that check does not reach rma_glmm, rma_mh or rma_peto (their inputs are counts), and the rma_glmm failures rest on a separate check of R&#x27;s optimisers that is not part of the record. A second check on the first comparison re-counted every figure and re-ran failing cases by hand. The comparison script had six faults of its own, repaired after the first run (597 of 694 matched at first, no case changed from match to failure); one repair extended the rule for names after the results were seen. The first run is kept. Post-fix rerun, not blind: the first comparison gave 597 of 694 (619 after the repair of the comparison script), the rerun of 6 December 672 of 694, and the rerun of 7 December 2026 679 of 694, each of the Python side only against the same stored R results and tolerances, after fixes made knowing which cases failed. No case changed from matched to unmatched. The 7 cases that changed to matched on 7 December are rma_glmm with measure = &#x27;RR&#x27;, which Python now fits, and residuals and rstandard of rma_mv fits, which now read the na.action option when called. On 8 December 2026 the comparison script was repaired after the results were seen (not blind): in one error case of simulate the script gave R an integer vector and Python a decimal one; both now get integers, and 679 of 694 match. The reruns of 7 and 8 December have not been independently checked. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched and none to not matched; the comparison as a whole now matches 686 of its 694 compared cases (679 of 694 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 4 cases changed to matched (uni/args/uniX1/data_datC/print, uni/evalfalse/method, uni/evalfalse/mods, uni/evalfalse/none) and none to not matched; the comparison as a whole now matches 690 of its 694 compared cases (686 of 694 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 690 of its 694 compared cases (690 of 694 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>options(na.action = ) (returned old value; effect on rma() with NA in yi, vi or a moderator)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 4 of the 22 are R errors, which Python also raised with the same text in 4 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-lastnames-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 658 matches and 6 not matched when a missing name is counted as a failure. Reruns, not blind: the first run on 5 December matched 660 of the 664 cases; after the package was fixed, the Python side was run again on 6 December against the same stored R results and the same tolerances and matched 662 of the 664. The two cases left (reporter, D3REML and D3FE) were then traced to the comparison script, not to the package: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file that R leaves behind as written output. On 9 December the script was repaired after the results were seen (it also now maps the working-folder name in the report text back to R&#x27;s), with no change to a tolerance or an R result, and the Python side was run again on the package of 10 December 2026: 664 of 664 matched, reporter 39 of 39. This page&#x27;s label rests on that last run. In this group: 22 of 22 cases matched. Script repair of 9 December 2026, made after the results were seen (not blind): the comparison script now maps the working-folder name that appears in the text of reporter() back to R&#x27;s, and reads R&#x27;s stop in its render step as an error case instead of an empty file; no tolerance or R result changed. Reporter 39 of 39 after the repair (37 of 39 on 6 December), and 664 of 664 for the 16 names. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#usa_na_action_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.set_na_action(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
