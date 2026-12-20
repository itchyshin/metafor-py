```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `model_matrix_rhs`

```{raw} html
<p class="rd-title sig-summary">Design matrix of a right-hand-side formula string evaluated in ``data`` (``k`` rows): returns (X, names).</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.model_matrix_rhs(rhs, data, k)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/formula_utils.py#L453-L507">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Design matrix of a right-hand-side formula string evaluated in ``data`` (``k`` rows): returns (X, names).

Internal helper used by the fitters; R&#x27;s ``model.matrix()`` of a fitted model is ``metafor.model_matrix``.</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="rhs" data-r=""><td><code>rhs</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="data" data-r=""><td><code>data</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="k" data-r=""><td><code>k</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma(mods = ~ formula)$X (values and column names; 30 formulas, two errors)</dd>
<dt>R reference cases</dt><dd>32</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>32 of the 32 R cases matched, 0 did not; 2 of the 32 are R errors, which Python also raised with the same text in 1 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-lastnames-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 658 matches and 6 not matched when a missing name is counted as a failure. 2 of the 32 cases are held only to &#x27;both sides stop&#x27; (kind T); the message texts are equal in 1 and differ in 1. With one input moved by 1e-12, R&#x27;s own result moves beyond the tolerance in 1 case(s) (mm/29/abs(x1 - 1.2)); all of them are counted as matched. Reruns, not blind: the first run on 5 December matched 660 of the 664 cases; after the package was fixed, the Python side was run again on 6 December against the same stored R results and the same tolerances and matched 662 of the 664. The two cases left (reporter, D3REML and D3FE) were then traced to the comparison script, not to the package: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file that R leaves behind as written output. On 9 December the script was repaired after the results were seen (it also now maps the working-folder name in the report text back to R&#x27;s), with no change to a tolerance or an R result, and the Python side was run again on the package of 10 December 2026: 664 of 664 matched, reporter 39 of 39. This page&#x27;s label rests on that last run. In this group: 32 of 32 cases matched. Script repair of 9 December 2026, made after the results were seen (not blind): the comparison script now maps the working-folder name that appears in the text of reporter() back to R&#x27;s, and reads R&#x27;s stop in its render step as an error case instead of an empty file; no tolerance or R result changed. Reporter 39 of 39 after the repair (37 of 39 on 6 December), and 664 of 664 for the 16 names. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ln_rma_x_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.model_matrix_rhs(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
