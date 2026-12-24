```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `copy_escalc`

```{raw} html
<p class="rd-title sig-summary">Return a deep copy of an ``Escalc`` object.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.copy_escalc(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L684-L715">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Return a deep copy of an ``Escalc`` object.

The functions that modify an object (:func:`dollar_assign_escalc` and item assignment) work in
place, so copy first when the original must stay unchanged.

Parameters
----------
x : Escalc
    Object to copy.

Returns
-------
Escalc
    Independent copy that includes all column and object attributes.

See Also
--------
dollar_assign_escalc : Add, replace or remove a column in place.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(&quot;GEN&quot;, yi=[0.1, 0.2], vi=[0.01, 0.02])
&gt;&gt;&gt; dat2 = mf.copy_escalc(dat)
&gt;&gt;&gt; dat2 = mf.dollar_assign_escalc(dat2, &quot;year&quot;, [2000, 2001])
&gt;&gt;&gt; dat2.keys()
[&#x27;yi&#x27;, &#x27;vi&#x27;, &#x27;year&#x27;]
&gt;&gt;&gt; dat.keys()
[&#x27;yi&#x27;, &#x27;vi&#x27;]</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r=""><td><code>x</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>copy_escalc (R: R value semantics (dat2 &lt;- dat); base R or Matrix, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>48</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>48 of the 48 compared R cases matched, 0 did not; 0 of the 48 are R errors; first comparison 48 of 48 (first comparison on 6 December 2026 (982 of 1088); reruns of the Python side only on 6 December (1006), 7 December (1019), twice on 8 December (1024, 1042), 9 December (1049), 10 December (1049), twice on 12 December 2026 (1050, then 1082 of 1088) against the same stored R results and tolerances (one line of the comparison script repaired before the 8 December rerun); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); second post-fix rerun of 12 December 2026 on the committed source of the package (local commit 721de9e7, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-rcontainers-r4-13dec/py-w2-r-containers); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The package&#x27;s R-style containers and escalc helpers against the base R or Matrix behaviour they emulate (factor, data.frame, list, matrix, character vector, named vector, NA, Matrix sparse matrices, and the attributes of an escalc object). Every R counterpart here is base R or Matrix, not a <code>metafor</code> function; whether a comparison with base R may change the label of a Python name is for the project to decide. Here the label follows the recorded counts, as for the other names without a <code>metafor</code> function. Names, dimension names and attributes are compared (a result that drops names R keeps is a failure), and the message text of an error is not compared. Post-fix rerun, not blind: the first comparison matched 982 of 1088 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 1006 of 1088 matched. In that rerun 24 cases changed from not matched to matched (printing of character vectors, 11; factors, 7; data-frame copy and row selection, 5; a list, 1) and none changed from matched to not matched. Several matches are thin by construction (RMatrix and NamedVector are storage round trips; 4 RDataFrame length matches are a coincidence of equal row and column counts). The R side is one locale (en_AU) on one machine (arm64). The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 1019 of 1088: 13 cases changed to matched (factor levels, names of vectors, a duplicated column name, and the row names and factor columns of escalc results). After further fixes, the rerun of 8 December 2026 (same conditions) matched 1024 of 1088: 5 more cases changed to matched (data frame columns with duplicated names or very small numbers, and the printing of an escalc object that is only a data frame). A second rerun on 8 December 2026 (post-fix, not blind) matched 1042 of 1088: 18 more cases changed to matched (the attributes that escalc vectors keep or drop, and head() not being one of the registered methods). The rerun of 9 December 2026 matched 1049 of 1088: 7 more cases changed to matched (a factor keeps a float NaN as a level, as R does). The rerun of 10 December 2026 matched 1049 of 1088 (no outcome changed), and that of 12 December 2026 1050 of 1088 (one case, the printing of a matrix with zero rows). A second rerun on 12 December 2026 (post-fix, not blind; run on the committed source of local commit 721de9e7, same stored R results, tolerances and script) matched 1082 of 1088 (6 did not): 32 more cases changed to matched and none changed the other way (comparisons of NA now give NA, as R does; NamedVec and RArray keep names and dimension names through slicing, comparison and arithmetic; NaN prints as NaN; len() of a data frame container is its number of columns). All 6 that still differ are of one cause, and none is classed in the record as a difference of the package (blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns for a diagonal V, which the record calls an R fault and the independent check reads as a deliberate argument check, not an R bug); all stay counted as unmatched. One line of the comparison script was repaired on 8 December 2026 after the results were seen (not blind): for the printed case of a plain data frame, R calls the generic print() and the script called the escalc printer, which R would also reject. The repair alone changed no outcome. Independently verified, with caveats, for the runs of 6 December only (the reruns of 7 December and later, up to the second one of 12 December, have not been independently verified): the verifier&#x27;s own comparator reproduces every outcome (982 before, 1006 after, 24 cases changed to matched, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the counts are of cases that match base R, Matrix or <code>metafor</code> behaviour on these inputs; not every name has an R counterpart (new_escalc, copy_escalc, escalc_info, register_escalc_methods and unregister_escalc_methods are Python-only helpers with an indirect counterpart, and the escalc-based groups and RSparse call <code>metafor</code>&#x27;s own escalc, summary, aggregate, vcalc, rcalc and blsplit on the R side); RMatrix 28 of 28, unregister_escalc_methods 11 of 11 and NamedVector 20 of 21 in the first comparison were storage round trips or near-constant checks, not behavioural parity; the 37 failures &#x27;by construction&#x27; are still failures and are counted as such; the 6 blsplit cases are one cause (R&#x27;s blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns, a deliberate argument check, not an internal R error), counted as plain failures and not presented as an R bug; the level order of RFactor depends on R&#x27;s collation (en_AU here); the comparison script and the Python runner were not fixed by checksum before the R results existed (the tolerance was); the factor-column cases of escalc_info, which differed then, matched in the rerun of 7 December; the review of the source changes was limited (821 changed files in the working copy). Post-fix rerun, not blind: the first comparison matched 48 of 48; the previous rerun matched 48 of 48; the rerun of 7 December matched 48 of 48; the rerun of 8 December matched 48 of 48; the second rerun of 8 December matched 48 of 48; the rerun of 9 December matched 48 of 48; the rerun of 10 December matched 48 of 48; the rerun of 12 December matched 48 of 48; the last run before 20 December matched 48 of 48; the post-fix rerun matched 48 of 48. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The R counterpart is a base R or Matrix object (factor, data frame, list, matrix, character vector, named vector, NA, sparse matrix, or the attributes of the data frame that R&#x27;s escalc returns), not a <code>metafor</code> function. Failures the record calls &#x27;by construction&#x27; or &#x27;by design&#x27; (numpy or pandas behaviour showing through, for example length of a data frame, dropped dimension names) are deliberate differences of the Python containers; they are still counted as not matched. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fix to the package of 12 December 2026 (local commit 721de9e7: the R container classes follow R): comparisons of NA give NA, NamedVec and RArray keep their names and dimension names through slicing, comparison and arithmetic, NaN prints as NaN, and len() of a data frame container is its number of columns. The comparison (cases, R results, tolerances, script) was not changed; no script fault was found. On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 1 to not matched (NA/na/print:as_character); the comparison as a whole now matches 1081 of its 1088 compared cases (1082 of 1088 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>copy_escalc (fits made from a copy of an escalc data set: by column name and by its columns)</dd>
<dt>R reference cases</dt><dd>28</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>28 of the 28 compared cases matched, 0 did not; first comparison 25 of 28; previous rerun 25 of 28 (first comparison on 6 December 2026 (256 of 283), blind as to the tolerances and the comparison script; first post-fix rerun the same day of the Python side only (258 of 283); second post-fix rerun the same day of the Python side only (283 of 283), against the same stored R results and tolerances, not blind to the fixes, which are the two changes the first comparison itself proposed (R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-measure-attr-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Post-fix rerun, not blind: the first comparison matched 256 of 283 cases (27 did not); a first rerun after two fixes (the width rule of the printed layout, and a copy of the data frame so that its attributes reach a column taken from it) matched 258 of 283 (the two printed-output cases that were known to fail); a second rerun, after two more fixes in the fit functions (the measure and the sample sizes are now read from the attributes of a pandas column, and the measure of the second to fourth outcome column of an escalc object is read from that column&#x27;s own attribute), matched 283 of 283. Each rerun was of the Python side alone, against the same stored R results and the same tolerances. 25 cases changed from not matched to matched in the second rerun (27 against the first comparison) and no case changed from matched to not matched, against either earlier run (regressions: none). The two fixes of the second rerun are the changes that the first comparison itself proposed, so a match after them is not independent evidence of agreement. R and Python numbers are compared from 15-digit text, so agreement is shown to about 1e-13 relative at best. Independent check, with caveats: the verifier&#x27;s own comparator gives 283 of 283 (258 and 256 for the earlier runs) and found no loosening. It could not confirm that the package source stayed unchanged while these runs were made: the runs ended about 05:59 on 6 December 2026, and the source files of rma_uni, rma_mv and rma_glmm had a later modification time (06:00) and checksums that differ from those recorded before the runs, so the result holds for the source as it stood at about 05:58 and cannot be reproduced byte for byte now (the working copy is shared and uncommitted, and was being edited by others). The fixes themselves read correctly against R, but the same two files carry unrelated edits of others, so the change cannot be attributed to these fixes alone; one possible side effect was not tested: in rma_mv a measure read from a pandas column&#x27;s attributes may override a measure the user passed. Fit-measure check: all 112 fit cases match in the second rerun; in the first comparison 25 did not (the measure that a fit takes from the data was not met for a pandas column passed on its own, 11 of 14 cases for rma and 11 of 14 for rma_mv, and for the second to fourth outcome column of an escalc object given as data, 3 of 14). Only dat.assink2016 has effect sizes large enough to trigger R&#x27;s size warning: R warns in four call forms and Python now matches all four. The cutoff argument is barely tested: 3 of its 4 cases hit a fault of R (&quot;object &#x27;addtxt&#x27; not found&quot;) that Python copies with the same text, and the fourth gives no warning. The four cases in which R stops (one with k = 0, three with that internal fault of R) are stopped by the package with the same text. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rcont_copy_escalc_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.copy_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
