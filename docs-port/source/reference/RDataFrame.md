```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `RDataFrame`

```{raw} html
<p class="rd-title sig-summary">Small data-frame container: ordered numpy columns plus R-style attributes.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.RDataFrame(</span><span class="sig-l">    columns=None, row_names=None, attrs=None, col_attrs=None, cls=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/_rhelp.py#L191-L259">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Small data-frame container: ordered numpy columns plus R-style attributes.

``col_attrs`` maps a column name to its attribute dict (e.g. ``{&quot;ni&quot;: ..., &quot;measure&quot;: ...}``),
``attrs`` holds the frame attributes (``digits``, ``yi.names``, ``vi.names``) and ``cls`` the
class vector (``[&quot;data.frame&quot;]`` or ``[&quot;escalc&quot;, &quot;data.frame&quot;]``).  ``row_names`` is ``None``
for automatic row names ``1..n``.</pre>
```


## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 68 of 74 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>RDataFrame (R: data.frame(); base R or Matrix, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>74</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>68 of the 74 compared R cases matched, 6 did not; 0 of the 74 are R errors; first comparison 68 of 74 (first comparison on 6 December 2026 (982 of 1088); reruns of the Python side only on 6 December (1006), 7 December (1019) and twice on 8 December 2026 (1024, then 1049 of 1088) against the same stored R results and tolerances (one line of the comparison script repaired before the last run); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-r-containers-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match. 6 case(s) (RDataFrame/df_zero/len, RDataFrame/df_one/len, RDataFrame/df_chr/len, RDataFrame/df_fac/len, RDataFrame/df_rn/len, RDataFrame/df_nocol/len): implementation bug: by design: len(RDataFrame) is the number of rows; R length(df) is the number of columns (RFrame follows R)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The package&#x27;s R-style containers and escalc helpers against the base R or Matrix behaviour they emulate (factor, data.frame, list, matrix, character vector, named vector, NA, Matrix sparse matrices, and the attributes of an escalc object). Every R counterpart here is base R or Matrix, not a <code>metafor</code> function; whether a comparison with base R may change the label of a Python name is for the project to decide. Here the label follows the recorded counts, as for the other names without a <code>metafor</code> function. Names, dimension names and attributes are compared (a result that drops names R keeps is a failure), and the message text of an error is not compared. Post-fix rerun, not blind: the first comparison matched 982 of 1088 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 1006 of 1088 matched. In that rerun 24 cases changed from not matched to matched (printing of character vectors, 11; factors, 7; data-frame copy and row selection, 5; a list, 1) and none changed from matched to not matched. Several matches are thin by construction (RMatrix and NamedVector are storage round trips; 4 RDataFrame length matches are a coincidence of equal row and column counts). The R side is one locale (en_AU) on one machine (arm64). The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 1019 of 1088: 13 cases changed to matched (factor levels, names of vectors, a duplicated column name, and the row names and factor columns of escalc results). After further fixes, the rerun of 8 December 2026 (same conditions) matched 1024 of 1088: 5 more cases changed to matched (data frame columns with duplicated names or very small numbers, and the printing of an escalc object that is only a data frame). A second rerun on 8 December 2026 (post-fix, not blind) matched 1049 of 1088 (39 did not): 25 more cases changed to matched (the attributes that escalc vectors keep or drop, and head() not being one of the registered methods). The 39 that still differ are 33 differences of the package (25 of them by construction, because numpy or pandas behaviour shows through) and 6 of one cause (blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns for a diagonal V, which the record calls an R fault and the independent check reads as a deliberate argument check, not an R bug); all stay counted as unmatched. One line of the comparison script was repaired on 8 December 2026 after the results were seen (not blind): for the printed case of a plain data frame, R calls the generic print() and the script called the escalc printer, which R would also reject. The repair alone changed no outcome. Independently verified, with caveats, for the runs of 6 December only (the reruns of 7 and 8 December have not been independently verified): the verifier&#x27;s own comparator reproduces every outcome (982 before, 1006 after, 24 cases changed to matched, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the counts are of cases that match base R, Matrix or <code>metafor</code> behaviour on these inputs; not every name has an R counterpart (new_escalc, copy_escalc, escalc_info, register_escalc_methods and unregister_escalc_methods are Python-only helpers with an indirect counterpart, and the escalc-based groups and RSparse call <code>metafor</code>&#x27;s own escalc, summary, aggregate, vcalc, rcalc and blsplit on the R side); RMatrix 28 of 28, unregister_escalc_methods 11 of 11 and NamedVector 20 of 21 in the first comparison were storage round trips or near-constant checks, not behavioural parity; the 37 failures &#x27;by construction&#x27; are still failures and are counted as such; the 6 blsplit cases are one cause (R&#x27;s blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns, a deliberate argument check, not an internal R error), counted as plain failures and not presented as an R bug; the level order of RFactor depends on R&#x27;s collation (en_AU here); the comparison script and the Python runner were not fixed by checksum before the R results existed (the tolerance was); the factor-column cases of escalc_info, which differed then, matched in the rerun of 7 December; the review of the source changes was limited (821 changed files in the working copy). Post-fix rerun, not blind: the first comparison matched 68 of 74; the previous rerun matched 68 of 74; the rerun of 7 December matched 68 of 74; the rerun of 8 December matched 68 of 74; the post-fix rerun matched 68 of 74. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The R counterpart is a base R or Matrix object (factor, data frame, list, matrix, character vector, named vector, NA, sparse matrix, or the attributes of the data frame that R&#x27;s escalc returns), not a <code>metafor</code> function. Failures the record calls &#x27;by construction&#x27; or &#x27;by design&#x27; (numpy or pandas behaviour showing through, for example length of a data frame, dropped dimension names) are deliberate differences of the Python containers; they are still counted as not matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Port fix of 9 December 2026: Factor and RFactor keep NaN as a level sorted last, and only None means missing, as in R; the comparison was not changed. Behaviour change: a float NaN passed as missing is now a level. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rcont_rdataframe_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.RDataFrame(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
