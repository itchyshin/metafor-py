```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `Escalc`

```{raw} html
<p class="rd-title sig-summary">Result of escalc(): an ordered set of named numpy columns including the &#x27;yi&#x27; and &#x27;vi&#x27; columns.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.Escalc(</span><span class="sig-l">    columns, measure=None, ni=None, yi_name=&#x27;yi&#x27;, vi_name=&#x27;vi&#x27;, row_names=None,</span><span class="sig-l">    attrs=None, col_attrs=None, slab=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc.py#L493-L644">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Result of escalc(): an ordered set of named numpy columns including the &#x27;yi&#x27; and &#x27;vi&#x27; columns.

R&#x27;s ``data.frame`` of class ``escalc`` is modelled as:
  * ``_cols``: ordered mapping column name -&gt; numpy array (``obj[name]``, ``obj.keys()``);
  * ``row_names``: list of str;
  * ``col_attrs``: per-column attributes (the yi column carries ``ni``, ``measure`` and optionally ``slab``);
  * ``attrs``: object attributes (``digits`` (dict), ``yi.names``, ``vi.names`` and, if present, ``sei.names``,
    ``zi.names``, ``pval.names``, ``ci.lb.names``, ``ci.ub.names``).
Not a DataFrame subclass; ``pandas.DataFrame(obj.to_dict())`` converts.</pre>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>escalc</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 225 of 243 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>the escalc object: class, columns, attributes (digits, yi.names, vi.names; measure, ni, slab of the yi column)</dd>
<dt>R reference cases</dt><dd>243</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>225 of the 243 compared R cases matched, 18 did not; 3 of the 243 are R errors, which Python also raised with the same text in 3; largest relative gap among passing value cases 1.4e-14; first comparison 208 of 243 (first comparison on 6 December 2026 (3054 of 3349); reruns of the Python side only on 6 December (3166) and 7 December 2026 (3181) against the same stored R results, tolerances and comparison script (post-fix, not blind); on 8 December 2026 the comparison script was repaired after the results were seen (3218 of 3349), and after further fixes to the package and one more repair of the script it gave 3292 of 3349, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-result-types-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>18 case(s) did not match. 18 case(s) (d/es_or/class, d/es_rr0/class, d/es_rd/class and 15 more of the same kind): implementation deviation (design): Escalc is not a data frame class; R&#x27;s class is c(&#x27;escalc&#x27;, &#x27;data.frame&#x27;)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Python result classes and conditions (class chain, elements, call, warnings, error classes, IMPLEMENTED) against the R behaviour they stand for; every element of an R object is its own case. Post-fix rerun, not blind: the first comparison matched 3054 of 3349 cases, the rerun of 6 December 3166, and the rerun of 7 December 2026 3181 (168 did not), each of the Python side only against the same stored R results, tolerances and comparison script. 15 cases changed to matched on 7 December (PredictMatreg: its class and access by R name; IMPLEMENTED: the measures HR and HD are now listed). On 8 December 2026 the comparison script was repaired after the results were seen (not blind): it now gives Python the same dimension names that it gives R, and counts an attribute that is NULL in R and absent in Python as a match; 3218 of 3349 matched. Later the same day the package gained classes that stand for R&#x27;s classes rma, predict.rma and cumul.rma, and fixes to outdat of rma_uni and rma_mh and to update of a call with a formula. The comparison script&#x27;s table of class names was given lines for the three new classes, again after the results were seen (not blind); 74 cases changed to matched and 3292 of 3349 match (57 do not). 15 of the 19 names now match in every case (RmaUni, RmaMh, RmaPeto, ListRma, Matreg, SummaryMatreg, ConfintMatreg, PredictMatreg, DeltaMethod, EmmGrid, RmaCall, ConfintMvError, SelmodelCIError, MetaforWarning, IMPLEMENTED). Of the 57 that still differ, 18 are a design difference of the class chain (Escalc is not a data frame in Python), 8 are classed as faults of the comparison script (left unrepaired and counted as not matched), 7 are other differences of the package (internals of rma_mv), 2 are an element the package does not carry (mf.r of rma_mv), 8 are R numerical noise by the rule fixed before the run, 8 are location-scale fits at a boundary where R&#x27;s own result is sensitive, and 6 are numeric gaps just above the tolerance that R&#x27;s own movement does not explain. Names and dimension names are recorded but not compared. In the first comparison 142 of the matches compared nothing but &#x27;absent on both sides&#x27; (an R NULL against a Python None, 101; positions of missing values only, 41), and 13 matches at kind B rest on the absolute tolerance near zero; these were not recounted for the reruns. Cases that the record classes as faults of the comparison are stated for each name and stay counted as not matched. Independently verified, with caveats, for the runs of 6 December only (the reruns of 7 and 8 December have not been independently verified): the verifier&#x27;s own recount agrees with the record (3054 and 295 before, 3166 and 183 after, the 112 changed cases the same ones), found no loosening (the written rules, stored R results, runner and comparison script are byte-identical to the first comparison), and found the package source unchanged during the run. Caveats: say &#x27;post-fix rerun, not blind&#x27;, and do not say that the package now agrees with R: 183 of 3349 still failed in that rerun; &#x27;fixed&#x27; means only the 112 changed cases; the 44 warning cases show only the category and equal text; the comparison script ran twice on the same output, with identical results; the review of the source changes was partial (about 70 changed source files from several sessions, so the fixes could not be separated from other work). Of the first comparison&#x27;s caveats: the tolerance file was written 2 seconds before the first R output of the preliminary probes; the class map is the comparison&#x27;s own table; the source was an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 208 of 243; the rerun of 6 December matched 208 of 243; the rerun of 7 December matched 208 of 243; the script repair of 8 December matched 225 of 243; the post-fix rerun matched 225 of 243. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). R <code>metafor</code> has no function of this name: the R counterpart is an object of an R class (what an R function returns), a set of names or a warning, not a <code>metafor</code> function, and the comparison is of the object&#x27;s class, elements and conditions. Where the class chain differs from R&#x27;s, that is a deliberate design difference of the Python package (for example an Escalc object is not a data frame); these cases are still counted as not matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): the table that translates class names now reads three new result classes under R&#x27;s names; R&#x27;s class vector must still equal the Python class chain. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rtype_escalc_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.Escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
