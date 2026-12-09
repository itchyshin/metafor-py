```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `default_digits`

```{raw} html
<p class="rd-title sig-summary">Default ``digits`` setting stored in an ``Escalc`` object.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.default_digits(v=4)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L226-L256">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Default ``digits`` setting stored in an ``Escalc`` object.

Parameters
----------
v : int, default 4
    Number of decimal places.

Returns
-------
dict
    Dictionary with the entries ``est``, ``se``, ``test``, ``pval``, ``ci``, ``var``, ``sevar``,
    ``fit`` and ``het`` (the groups of quantities that are printed), all set to ``v``.

See Also
--------
escalc : The ``digits`` argument sets these values.
format_escalc : Uses them when formatting an ``Escalc`` object.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.default_digits(3)[&quot;est&quot;]
3
&gt;&gt;&gt; sorted(mf.default_digits())
[&#x27;ci&#x27;, &#x27;est&#x27;, &#x27;fit&#x27;, &#x27;het&#x27;, &#x27;pval&#x27;, &#x27;se&#x27;, &#x27;sevar&#x27;, &#x27;test&#x27;, &#x27;var&#x27;]</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="v" data-r=""><td><code>v</code></td><td><em>not in R</em></td><td><code>4</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;attr(escalc(digits = v), &#x27;digits&#x27;)&quot;, matched: 9 of 9 recorded R cases; for the group &quot;default_digits (R: escalc.digits)&quot;, matched: 4 of 4 recorded R cases; for the group &quot;printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)&quot;, matched: 163 of 163 recorded R cases; the group &quot;getmfopt / setmfopt and option effects&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the Compared with R entry for getmfopt records &quot;Partly matches R&quot;; the Compared with R entry for setmfopt records &quot;Partly matches R&quot;.</p></div>
<dl class="ev">
<dt>Group</dt><dd>attr(escalc(digits = v), &#x27;digits&#x27;)</dd>
<dt>R reference cases</dt><dd>9</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>9 of the 9 R cases matched, 0 did not; 0 of the 9 are R errors, which Python also raised with the same text in 0 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label; a rerun of 9 December 2026 exists but is not used here, because the stored R output of this comparison names an old working folder that no longer exists, so the post-fix rerun of 6 December 2026 stays the basis)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 656 matches and 8 not matched when a missing name is counted as a failure. Post-fix rerun, 6 December 2026, not blind: the first run on 5 December matched 660 of the 664 cases; after <code>metafor</code> for Python was fixed, the Python side was run again against the same stored R results and the same tolerances and matched 662 of the 664. No case changed from matched to unmatched. The two unmatched cases are read as a fault of the comparison script, not of <code>metafor</code> for Python: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file left on disk as written output. This page&#x27;s label rests on the rerun (662 of 664). No case of this group changed in the rerun. </p>
<dl class="ev">
<dt>Group</dt><dd>default_digits (R: escalc.digits)</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 compared R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0; first comparison 4 of 4 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730 (121 do not match). So 609 is a repaired, not a blind count. Since the rerun of 7 December, 3 cases changed from not matched to matched and none from matched to not matched. Of the 121 that still differ, 42 are differences of the package, 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored) and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7 and 8 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 4 of 4; the first rerun matched 4 of 4; the second rerun matched 4 of 4; the previous rerun matched 4 of 4; the rerun of 7 December matched 4 of 4; the post-fix rerun matched 4 of 4. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). Attached to this name as well: the record lists 163 printed-output cases under it, all matched, shown as the further group &#x27;printed output of 20 kinds of object under 14 option settings&#x27; (ids beginning eff/). They are not added to this name&#x27;s own 4 cases (4 of 4 matched). The attachment follows the record&#x27;s listing and is a wiring choice. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)</dd>
<dt>R reference cases</dt><dd>163</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>163 of the 163 compared R cases matched, 0 did not; 9 of the 163 are R errors, which Python also raised with the same text in 9; first comparison 104 of 163 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730 (121 do not match). So 609 is a repaired, not a blind count. Since the rerun of 7 December, 3 cases changed from not matched to matched and none from matched to not matched. Of the 121 that still differ, 42 are differences of the package, 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored) and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7 and 8 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 104 of 163; the first rerun matched 149 of 163; the second rerun matched 157 of 163; the previous rerun matched 163 of 163; the rerun of 7 December matched 163 of 163; the post-fix rerun matched 163 of 163. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). These cases print fitted and derived objects under option settings, so they exercise setmfopt, getmfopt, get_digits, space_on, default_digits and fmtx through the printers; the record lists them under each of those names and does not add them to the name&#x27;s own cases, so they form one further group here. This group is attached to exactly these names: getmfopt, setmfopt, get_digits, space_on, default_digits, fmtx; the ids begin eff/, one per printed object and option setting. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ln_escalc_digits_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.default_digits(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
