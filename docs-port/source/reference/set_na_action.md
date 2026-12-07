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
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;options(na.action) handling: fits, fitted, residuals, weights, update under na.omit / na.exclude / na.pass / na.fail; get / set of the option&quot;, matched: 73 of 78 recorded R cases and the record lists gaps (see the gap line); for the group &quot;options(na.action = ) (returned old value; effect on rma() with NA in yi, vi or a moderator)&quot;, matched: 22 of 22 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>options(na.action) handling: fits, fitted, residuals, weights, update under na.omit / na.exclude / na.pass / na.fail; get / set of the option</dd>
<dt>R reference cases</dt><dd>78</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>73 of the 78 R cases matched, 5 did not; 17 of the 78 are R errors, which Python also raised with the same text in 16 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4)</dd>
<dt>Unmatched, measured gap</dt><dd>5 case(s) did not match. 5 case(s) (na/resid/na.exclude/mvNA, na/resid/na.pass/mvNA, na/resid/na.fail/mvNA, na/rstandard_len/na.exclude, na/rstandard_len/na.pass): for residuals and rstandard of an rma_mv fit the option na.action is still read when the model is fitted, not when the extractor is called: after set_na_action(&#x27;na.exclude&#x27;) R returns NA-padded results of 10 values where Python returns 7, and under na.fail R stops where Python returns numbers</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes and edge inputs (missing values, k = 1 and 2, zero variance, constant yi, ties); each case is counted for the R function its call exercises. Simulation is compared only with seeded draws (set.seed streams); unseeded draws are not compared. Not covered: rma_glmm beyond one 10-study odds-ratio table (UM.FS, UM.RS, CM.AL, CM.EL; no IRR, moderators only ~x1 or ~x2); rma_mv beyond ~1|slab, ~1|cl and a two-term list (no struct, R or V matrices); selmodel and robust objects; update of fits made through other call styles; plots, anova and predict on updated fits. Names are compared only where the Python result carries names. R was run again with one input moved by 1e-12: no failure is R numerical noise, but that check does not reach rma_glmm, rma_mh or rma_peto (their inputs are counts), and the rma_glmm failures rest on a separate check of R&#x27;s optimisers that is not part of the record. A second check on the first comparison re-counted every figure and re-ran failing cases by hand. The comparison script had six faults of its own, repaired after the first run (597 of 694 matched at first, no case changed from match to failure); one repair extended the rule for names after the results were seen. The first run is kept. 30 of the 78 cases are not checked for names (R has names, the Python result has none). Post-fix rerun, 6 December 2026: the first comparison gave 597 of 694 (619 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 672 of 694, and no case changed from matched to unmatched. Of the 53 cases that changed to matched, 15 are error-text matches and most of the rest have one cause (the na.action setting is now read when the extractor is called). One unmatched case (sim/err/notrma) is read as a fault of the comparison script, which gives R an integer vector and Python a decimal one so that the two messages differ in one word; it is still counted as not matched. </p>
<dl class="ev">
<dt>Group</dt><dd>options(na.action = ) (returned old value; effect on rma() with NA in yi, vi or a moderator)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 4 of the 22 are R errors, which Python also raised with the same text in 4 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 656 matches and 8 not matched when a missing name is counted as a failure. Post-fix rerun, 6 December 2026, not blind: the first run on 5 December matched 660 of the 664 cases; after <code>metafor</code> for Python was fixed, the Python side was run again against the same stored R results and the same tolerances and matched 662 of the 664. No case changed from matched to unmatched. The two unmatched cases are read as a fault of the comparison script, not of <code>metafor</code> for Python: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file left on disk as written output. This page&#x27;s label rests on the rerun (662 of 664). No case of this group changed in the rerun. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#usa_na_action_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.set_na_action(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
