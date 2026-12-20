```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `new_escalc`

```{raw} html
<p class="rd-title sig-summary">Build an ``Escalc`` object with the full set of attributes.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.new_escalc(</span><span class="sig-l">    columns, kinds=None, colattrs=None, attrs=None, row_names=None, auto=None,</span><span class="sig-l">    levels=None, cls=(&#x27;escalc&#x27;, &#x27;data.frame&#x27;), digits</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L591-L681">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Build an ``Escalc`` object with the full set of attributes.

Use this to turn ordinary columns into an object that behaves like the output of
:func:`~metafor.escalc`, with control over column types, per-column attributes (such as ``ni``,
``slab``, ``measure``), row names and object attributes such as ``yi.names`` and ``digits``.
Most users get such objects from :func:`~metafor.escalc` and do not need this function.

Parameters
----------
columns : dict or list of tuple
    Ordered mapping of column name to array_like, or a list of ``(name, array)`` pairs (so that
    names may repeat).
kinds : dict, optional
    Column name to storage type: ``&quot;double&quot;``, ``&quot;integer&quot;``, ``&quot;logical&quot;``, ``&quot;character&quot;``
    or ``&quot;factor&quot;``. The default is to infer the type from the values.
colattrs : dict, optional
    Column name to a dict of column attributes, for example
    ``{&quot;yi&quot;: {&quot;ni&quot;: [...], &quot;slab&quot;: [...], &quot;measure&quot;: [&quot;RR&quot;]}}``.
attrs : dict, optional
    Object attributes, for example ``yi.names``, ``vi.names``, ``sei.names``, ``zi.names``,
    ``pval.names``, ``ci.lb.names``, ``ci.ub.names`` (lists of the column names that hold these
    quantities) and ``digits``.
row_names : list, optional
    Row names (int or str). Default is 1, 2, ... (automatic).
auto : bool, optional
    Whether the row names are automatic. Inferred from ``row_names`` when None.
levels : dict, optional
    Column name to the levels of a ``&quot;factor&quot;`` column.
cls : tuple of str, default (&quot;escalc&quot;, &quot;data.frame&quot;)
    Class labels stored on the object.
digits : int or dict or None, optional
    Value of the ``digits`` attribute. If not given, all groups use 4 decimals; None stores no
    ``digits`` attribute.

Returns
-------
Escalc
    The new object.

See Also
--------
escalc : Compute effect sizes and sampling variances.
escalc_info : Inspect the attributes of an object.
copy_escalc : Deep copy of an object.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.new_escalc({&quot;yi&quot;: [0.1, 0.2], &quot;vi&quot;: [0.01, 0.02]},
...                     attrs={&quot;yi.names&quot;: [&quot;yi&quot;], &quot;vi.names&quot;: [&quot;vi&quot;]},
...                     row_names=[&quot;s1&quot;, &quot;s2&quot;], digits=2)
&gt;&gt;&gt; mf.escalc_info(dat)[&quot;row_names&quot;]
[&#x27;s1&#x27;, &#x27;s2&#x27;]
&gt;&gt;&gt; len(dat)
2</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="columns" data-r=""><td><code>columns</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="kinds" data-r=""><td><code>kinds</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="colattrs" data-r=""><td><code>colattrs</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="attrs" data-r=""><td><code>attrs</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="row_names" data-r=""><td><code>row_names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="auto" data-r=""><td><code>auto</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="levels" data-r=""><td><code>levels</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="cls" data-r=""><td><code>cls</code></td><td><em>not in R</em></td><td><code>(&#x27;escalc&#x27;, &#x27;data.frame&#x27;)</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="digits" data-r=""><td><code>digits</code></td><td><em>not in R</em></td><td><code>unset</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>new_escalc (R: structure() / escalc() by hand; base R or Matrix, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>65</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>65 of the 65 compared R cases matched, 0 did not; 0 of the 65 are R errors; first comparison 63 of 65 (first comparison on 6 December 2026 (982 of 1088); reruns of the Python side only on 6 December (1006), 7 December (1019), twice on 8 December (1024, 1042), 9 December (1049), 10 December (1049), twice on 12 December 2026 (1050, then 1082 of 1088) against the same stored R results and tolerances (one line of the comparison script repaired before the 8 December rerun); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); second post-fix rerun of 12 December 2026 on the committed source of the package (local commit 721de9e7, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-rcontainers-r4-13dec/py-w2-r-containers); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The package&#x27;s R-style containers and escalc helpers against the base R or Matrix behaviour they emulate (factor, data.frame, list, matrix, character vector, named vector, NA, Matrix sparse matrices, and the attributes of an escalc object). Every R counterpart here is base R or Matrix, not a <code>metafor</code> function; whether a comparison with base R may change the label of a Python name is for the project to decide. Here the label follows the recorded counts, as for the other names without a <code>metafor</code> function. Names, dimension names and attributes are compared (a result that drops names R keeps is a failure), and the message text of an error is not compared. Post-fix rerun, not blind: the first comparison matched 982 of 1088 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 1006 of 1088 matched. In that rerun 24 cases changed from not matched to matched (printing of character vectors, 11; factors, 7; data-frame copy and row selection, 5; a list, 1) and none changed from matched to not matched. Several matches are thin by construction (RMatrix and NamedVector are storage round trips; 4 RDataFrame length matches are a coincidence of equal row and column counts). The R side is one locale (en_AU) on one machine (arm64). The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 1019 of 1088: 13 cases changed to matched (factor levels, names of vectors, a duplicated column name, and the row names and factor columns of escalc results). After further fixes, the rerun of 8 December 2026 (same conditions) matched 1024 of 1088: 5 more cases changed to matched (data frame columns with duplicated names or very small numbers, and the printing of an escalc object that is only a data frame). A second rerun on 8 December 2026 (post-fix, not blind) matched 1042 of 1088: 18 more cases changed to matched (the attributes that escalc vectors keep or drop, and head() not being one of the registered methods). The rerun of 9 December 2026 matched 1049 of 1088: 7 more cases changed to matched (a factor keeps a float NaN as a level, as R does). The rerun of 10 December 2026 matched 1049 of 1088 (no outcome changed), and that of 12 December 2026 1050 of 1088 (one case, the printing of a matrix with zero rows). A second rerun on 12 December 2026 (post-fix, not blind; run on the committed source of local commit 721de9e7, same stored R results, tolerances and script) matched 1082 of 1088 (6 did not): 32 more cases changed to matched and none changed the other way (comparisons of NA now give NA, as R does; NamedVec and RArray keep names and dimension names through slicing, comparison and arithmetic; NaN prints as NaN; len() of a data frame container is its number of columns). All 6 that still differ are of one cause, and none is classed in the record as a difference of the package (blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns for a diagonal V, which the record calls an R fault and the independent check reads as a deliberate argument check, not an R bug); all stay counted as unmatched. One line of the comparison script was repaired on 8 December 2026 after the results were seen (not blind): for the printed case of a plain data frame, R calls the generic print() and the script called the escalc printer, which R would also reject. The repair alone changed no outcome. Independently verified, with caveats, for the runs of 6 December only (the reruns of 7 December and later, up to the second one of 12 December, have not been independently verified): the verifier&#x27;s own comparator reproduces every outcome (982 before, 1006 after, 24 cases changed to matched, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the counts are of cases that match base R, Matrix or <code>metafor</code> behaviour on these inputs; not every name has an R counterpart (new_escalc, copy_escalc, escalc_info, register_escalc_methods and unregister_escalc_methods are Python-only helpers with an indirect counterpart, and the escalc-based groups and RSparse call <code>metafor</code>&#x27;s own escalc, summary, aggregate, vcalc, rcalc and blsplit on the R side); RMatrix 28 of 28, unregister_escalc_methods 11 of 11 and NamedVector 20 of 21 in the first comparison were storage round trips or near-constant checks, not behavioural parity; the 37 failures &#x27;by construction&#x27; are still failures and are counted as such; the 6 blsplit cases are one cause (R&#x27;s blsplit stops on the ddiMatrix that vcalc(sparse = TRUE) returns, a deliberate argument check, not an internal R error), counted as plain failures and not presented as an R bug; the level order of RFactor depends on R&#x27;s collation (en_AU here); the comparison script and the Python runner were not fixed by checksum before the R results existed (the tolerance was); the factor-column cases of escalc_info, which differed then, matched in the rerun of 7 December; the review of the source changes was limited (821 changed files in the working copy). Post-fix rerun, not blind: the first comparison matched 63 of 65; the previous rerun matched 63 of 65; the rerun of 7 December matched 64 of 65; the rerun of 8 December matched 65 of 65; the second rerun of 8 December matched 65 of 65; the rerun of 9 December matched 65 of 65; the rerun of 10 December matched 65 of 65; the rerun of 12 December matched 65 of 65; the last run before 20 December matched 65 of 65; the post-fix rerun matched 65 of 65. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The R counterpart is a base R or Matrix object (factor, data frame, list, matrix, character vector, named vector, NA, sparse matrix, or the attributes of the data frame that R&#x27;s escalc returns), not a <code>metafor</code> function. Failures the record calls &#x27;by construction&#x27; or &#x27;by design&#x27; (numpy or pandas behaviour showing through, for example length of a data frame, dropped dimension names) are deliberate differences of the Python containers; they are still counted as not matched. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fix to the package of 12 December 2026 (local commit 721de9e7: the R container classes follow R): comparisons of NA give NA, NamedVec and RArray keep their names and dimension names through slicing, comparison and arithmetic, NaN prints as NaN, and len() of a data frame container is its number of columns. The comparison (cases, R results, tolerances, script) was not changed; no script fault was found. On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 1 to not matched (NA/na/print:as_character); the comparison as a whole now matches 1081 of its 1088 compared cases (1082 of 1088 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rcont_new_escalc_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.new_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
