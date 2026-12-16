```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `load_dataset`

```{raw} html
<p class="rd-title sig-summary">Load a bundled metadat dataset as a ``pandas.DataFrame``.  ``name`` may be &#x27;dat.bcg&#x27; or &#x27;bcg&#x27;.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.load_dataset(name, element=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/datasets.py#L293-L318">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Load a bundled metadat dataset as a ``pandas.DataFrame``.  ``name`` may be &#x27;dat.bcg&#x27; or &#x27;bcg&#x27;.

Column types come from the codebook (see the module docstring); factors are ``pandas.Categorical`` with R&#x27;s level
order.  A dataset that is a list in R (dat.lim2014, dat.maire2019, dat.metap, dat.moura2021) comes back as a dict
of its elements, or only the element ``element``: data frames as DataFrames, matrices as DataFrames with row and
column names, numeric vectors as float64 arrays, phylogenetic trees as Newick strings (see ``vcv_phylo()``).</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="name" data-r=""><td><code>name</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="element" data-r=""><td><code>element</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>metadat dat.* objects (all 110 bundled datasets: values, names, factor levels, list elements, trees)</dd>
<dt>R reference cases</dt><dd>113</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>113 of the 113 R cases matched, 0 did not; 0 of the 113 are R errors, which Python also raised with the same text in 0 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-lastnames-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 658 matches and 6 not matched when a missing name is counted as a failure. 6 of the 113 cases are not checked for names (R has names, the Python result has none). Row names of 6 datasets (bassler2004, curtin2002, dagostino1998, konstantopoulos2011, mccurdy2020, obrien2003) are not compared: R stores non-automatic row names and Python returns none. Reruns, not blind: the first run on 5 December matched 660 of the 664 cases; after the package was fixed, the Python side was run again on 6 December against the same stored R results and the same tolerances and matched 662 of the 664. The two cases left (reporter, D3REML and D3FE) were then traced to the comparison script, not to the package: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file that R leaves behind as written output. On 9 December the script was repaired after the results were seen (it also now maps the working-folder name in the report text back to R&#x27;s), with no change to a tolerance or an R result, and the Python side was run again on the package of 10 December 2026: 664 of 664 matched, reporter 39 of 39. This page&#x27;s label rests on that last run. In this group: 113 of 113 cases matched. Script repair of 9 December 2026, made after the results were seen (not blind): the comparison script now maps the working-folder name that appears in the text of reporter() back to R&#x27;s, and reads R&#x27;s stop in its render step as an error case instead of an empty file; no tolerance or R result changed. Reporter 39 of 39 after the repair (37 of 39 on 6 December), and 664 of 664 for the 16 names. </p>
<dl class="ev">
<dt>Group</dt><dd>load_dataset (the attributes of every bundled data frame: class, yi.names, vi.names, digits, measure, ni, names and row names)</dd>
<dt>R reference cases</dt><dd>118</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>118 of the 118 compared cases matched, 0 did not; first comparison 118 of 118; previous rerun 118 of 118 (first comparison on 6 December 2026 (256 of 283), blind as to the tolerances and the comparison script; first post-fix rerun the same day of the Python side only (258 of 283); second post-fix rerun the same day of the Python side only (283 of 283), against the same stored R results and tolerances, not blind to the fixes, which are the two changes the first comparison itself proposed (R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-measure-attr-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Post-fix rerun, not blind: the first comparison matched 256 of 283 cases (27 did not); a first rerun after two fixes (the width rule of the printed layout, and a copy of the data frame so that its attributes reach a column taken from it) matched 258 of 283 (the two printed-output cases that were known to fail); a second rerun, after two more fixes in the fit functions (the measure and the sample sizes are now read from the attributes of a pandas column, and the measure of the second to fourth outcome column of an escalc object is read from that column&#x27;s own attribute), matched 283 of 283. Each rerun was of the Python side alone, against the same stored R results and the same tolerances. 25 cases changed from not matched to matched in the second rerun (27 against the first comparison) and no case changed from matched to not matched, against either earlier run (regressions: none). The two fixes of the second rerun are the changes that the first comparison itself proposed, so a match after them is not independent evidence of agreement. R and Python numbers are compared from 15-digit text, so agreement is shown to about 1e-13 relative at best. Independent check, with caveats: the verifier&#x27;s own comparator gives 283 of 283 (258 and 256 for the earlier runs) and found no loosening. It could not confirm that the package source stayed unchanged while these runs were made: the runs ended about 05:59 on 6 December 2026, and the source files of rma_uni, rma_mv and rma_glmm had a later modification time (06:00) and checksums that differ from those recorded before the runs, so the result holds for the source as it stood at about 05:58 and cannot be reproduced byte for byte now (the working copy is shared and uncommitted, and was being edited by others). The fixes themselves read correctly against R, but the same two files carry unrelated edits of others, so the change cannot be attributed to these fixes alone; one possible side effect was not tested: in rma_mv a measure read from a pandas column&#x27;s attributes may override a measure the user passed. Attribute check: all 118 data frames that the package bundles match R&#x27;s attributes (R&#x27;s metadat 1.6.0 has 122 data frames; dat.crede2010, dat.hannum2020, dat.landenberger2005 and dat.lopez2019 are not bundled and not compared). Only 11 of the 118 are escalc objects with a measure attribute (12 with dat.metap$cholest); for the other 106 the check covers class, names, row names and the row count only. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ln_metadat_data_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.load_dataset(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
