```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `update_formula`

```{raw} html
<p class="rd-title sig-summary">R: update.formula(old, new) -&gt; the simplified formula as R deparses it (e.g. &quot;~x1 + x2 - 1&quot;).</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.update_formula(old, new)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_rma_model_object_utilities.py#L387-L407">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">R: update.formula(old, new) -&gt; the simplified formula as R deparses it (e.g. &quot;~x1 + x2 - 1&quot;).</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="old" data-r=""><td><code>old</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="new" data-r=""><td><code>new</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>update.formula (compared with the base R function, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>16</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>16 of the 16 R cases matched, 0 did not; 0 of the 16 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local git local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder py-e2-16dec/suite/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local git local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>update.formula (the stats formula update used by update)</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 of the 12 R cases matched, 0 did not; 0 of the 12 are R errors, which Python also raised with the same text in 0 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; rerun again on 7 December 2026 in the same way: post-fix rerun, not blind; run again on 8 December 2026 after one repair of the comparison script with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-rarray-mv-update-r2-12dec/py-update-simulate-allclasses); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/us); post-fix rerun of 17 December 2026 on the committed source of the package (local git local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder py-e2-16dec/suite/us))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes and edge inputs (missing values, k = 1 and 2, zero variance, constant yi, ties); each case is counted for the R function its call exercises. Simulation is compared only with seeded draws (set.seed streams); unseeded draws are not compared. Not covered: rma_glmm beyond one 10-study odds-ratio table (UM.FS, UM.RS, CM.AL, CM.EL; no IRR, moderators only ~x1 or ~x2); rma_mv beyond ~1|slab, ~1|cl and a two-term list (no struct, R or V matrices); selmodel and robust objects; update of fits made through other call styles; plots, anova and predict on updated fits. Names are compared only where the Python result carries names. R was run again with one input moved by 1e-12: no failure is R numerical noise, but that check does not reach rma_glmm, rma_mh or rma_peto (their inputs are counts), and the rma_glmm failures rest on a separate check of R&#x27;s optimisers that is not part of the record. A second check on the first comparison re-counted every figure and re-ran failing cases by hand. The comparison script had six faults of its own, repaired after the first run (597 of 694 matched at first, no case changed from match to failure); one repair extended the rule for names after the results were seen. The first run is kept. Post-fix rerun, not blind: the first comparison gave 597 of 694 (619 after the repair of the comparison script), the rerun of 6 December 672 of 694, and the rerun of 7 December 2026 679 of 694, each of the Python side only against the same stored R results and tolerances, after fixes made knowing which cases failed. No case changed from matched to unmatched. The 7 cases that changed to matched on 7 December are rma_glmm with measure = &#x27;RR&#x27;, which Python now fits, and residuals and rstandard of rma_mv fits, which now read the na.action option when called. On 8 December 2026 the comparison script was repaired after the results were seen (not blind): in one error case of simulate the script gave R an integer vector and Python a decimal one; both now get integers, and 679 of 694 match. The reruns of 7 and 8 December have not been independently checked. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched and none to not matched; the comparison as a whole now matches 686 of its 694 compared cases (679 of 694 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local git local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 4 cases changed to matched (uni/args/uniX1/data_datC/print, uni/evalfalse/method, uni/evalfalse/mods, uni/evalfalse/none) and none to not matched; the comparison as a whole now matches 690 of its 694 compared cases (686 of 694 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_update_formula">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.update_formula(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
