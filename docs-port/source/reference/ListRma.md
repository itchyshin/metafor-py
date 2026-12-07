```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `ListRma`

```{raw} html
<p class="rd-title sig-summary">Result container (R: &#x27;list.rma&#x27; / &#x27;predict.rma&#x27; / &#x27;confint.rma&#x27; / &#x27;anova.rma&#x27;).</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.ListRma(**kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L101-L162">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Result container (R: &#x27;list.rma&#x27; / &#x27;predict.rma&#x27; / &#x27;confint.rma&#x27; / &#x27;anova.rma&#x27;).

Attributes follow R names with &#x27;.&#x27; -&gt; &#x27;_&#x27;; ``obj[&#x27;ci.lb&#x27;]`` also works; ``to_dict()``.</pre>
```


## R <code>metafor</code>

```{raw} html
<p>Python type for the R class <code>list.rma</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 557 of 579 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>list.rma results of predict, blup, ranef, rstandard, rstudent, cumul, leave1out: class, elements, $ / [[ / [</dd>
<dt>R reference cases</dt><dd>579</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>557 of the 579 compared R cases matched, 22 did not; 7 of the 579 are R errors, which Python also raised with the same text in 6; largest relative gap among passing value cases 5.6e-06; first comparison 540 of 579 (first comparison on 6 December 2026 (3054 of 3349); post-fix rerun the same day of the Python side only (3166 of 3349) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4))</dd>
<dt>Unmatched, measured gap</dt><dd>22 case(s) did not match. 13 case(s) (b/u_reml.predict/class, b/u_reml_m.predict/class, b/u_fe.predict/class and 10 more of the same kind): implementation deviation (design): the result is a plain ListRma; R adds the class [&#x27;predict.rma&#x27;]; 7 case(s) (b/u_reml.cumul/class, b/u_fe.cumul/class, b/u_nay.cumul/class and 4 more of the same kind): implementation deviation (design): the result is a plain ListRma; R adds the class [&#x27;cumul.rma&#x27;]; 2 case(s) (b/m_nest.ranef/class, b/m_cs.ranef/class): implementation deviation (design): ranef() of an rma.mv fit returns the Python class RanefList; R returns a plain list without class attribute</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Python result classes and conditions (class chain, elements, call, warnings, error classes, IMPLEMENTED) against the R behaviour they stand for; every element of an R object is its own case. Post-fix rerun, not blind: the first comparison matched 3054 of 3349 cases; after fixes to the package, the Python side alone was run again against the same stored R results, the same tolerances and the same comparison script, and 3166 of 3349 matched (183 did not). 112 cases changed from not matched to matched and none changed from matched to not matched. The 112 are 44 warning cases (the warning category is now a MetaforWarning, a kind of UserWarning; the texts were already equal, so this is not agreement on where a warning comes from), 35 stored elements (the checksums of the data, 22; the version, 8; the digits of four fit classes, 5), 17 returned elements (the digits of predict results, 10; the data of cumul results, 7), 9 digits of Matreg results and 7 error-class cases of confint. 7 of the 19 names now match in every case (SummaryMatreg, ConfintMatreg, DeltaMethod, EmmGrid, ConfintMvError, SelmodelCIError, MetaforWarning). The class chain is held strictly (R&#x27;s class vector must equal the Python class chain), so every fitted object still fails on the class for one design reason: Python has no class for R&#x27;s virtual class &#x27;rma&#x27;. Of the 183 that still differ, 93 are such design differences of the class chain (also the class of predict and cumul results, of PredictMatreg and of Escalc, which is not a data frame in Python; RmaPeto inherits RmaMh), 48 are classed as faults of the comparison script (37 where it passes matrices without dimension names or reads a slab that R lacks, 11 where R&#x27;s single NA is compared with Python&#x27;s None), left unrepaired and counted as not matched, 18 are other differences of the package (internals of rma_mv, 7; access to PredictMatreg by name, 6; the outdat of rma_mh, 1; update of a call with a formula, 1; the IMPLEMENTED list, 3), 2 are an element the package does not carry (mf.r of rma_mv), 8 are R numerical noise by the rule fixed before the run, 8 are location-scale fits at a boundary where R&#x27;s own result is sensitive, and 6 are numeric gaps just above the tolerance that R&#x27;s own movement does not explain. Names and dimension names are recorded but not compared. In the first comparison 142 of the matches compared nothing but &#x27;absent on both sides&#x27; (an R NULL against a Python None, 101; positions of missing values only, 41), and 13 matches at kind B rest on the absolute tolerance near zero; these were not recounted for the rerun. Cases that the record classes as faults of the comparison are stated for each name and stay counted as not matched. Independently verified, with caveats: the verifier&#x27;s own recount agrees with the record (3054 and 295 before, 3166 and 183 after, the 112 changed cases the same ones), found no loosening (the written rules, stored R results, runner and comparison script are byte-identical to the first comparison), and found the package source unchanged during the run. Caveats: say &#x27;post-fix rerun, not blind&#x27;, and do not say that the package now agrees with R: 183 of 3349 still fail; &#x27;fixed&#x27; means only the 112 changed cases; the 44 warning cases show only the category and equal text; the comparison script ran twice on the same output, with identical results; the review of the source changes was partial (about 70 changed source files from several sessions, so the fixes could not be separated from other work). Of the first comparison&#x27;s caveats: the tolerance file was written 2 seconds before the first R output of the preliminary probes; the class map is the comparison&#x27;s own table; the source was an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 540 of 579; the post-fix rerun matched 557 of 579. 17 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). R <code>metafor</code> has no function of this name: the R counterpart is an object of an R class (what an R function returns), a set of names or a warning, not a <code>metafor</code> function, and the comparison is of the object&#x27;s class, elements and conditions. Where the class chain differs from R&#x27;s, that is a deliberate design difference of the Python package (for example Python has no class for R&#x27;s virtual class &#x27;rma&#x27;, and an Escalc object is not a data frame); these cases are still counted as not matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rtype_list_rma_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.ListRma(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
