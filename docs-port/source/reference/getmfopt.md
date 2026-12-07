```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `getmfopt`

```{raw} html
<p class="rd-title sig-summary">Getting and Setting Package Options</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.getmfopt(x, default=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L41-L84">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html"><code>mfopt</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Get one package option, or all of them.

R: ``getmfopt()``.

Parameters
----------
x : str, optional
    Name of an option (e.g. ``&quot;digits&quot;`` or ``&quot;space&quot;``). If omitted, all options are returned.
default : optional
    Value returned if the option is not set.

Returns
-------
object
    The value of the chosen option, or the dict with all options (in a fresh session: ``check`` True,
    ``silent`` False, ``space`` True, ``theme`` &quot;default&quot;, as R sets them when the package is attached), or
    ``default`` when the option is not set.

See Also
--------
setmfopt, get_digits, space_on

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.getmfopt(&quot;no_such_option&quot;, default=&quot;unset&quot;)
&#x27;unset&#x27;
&gt;&gt;&gt; mf.setmfopt(digits={&quot;est&quot;: 2})
&gt;&gt;&gt; mf.getmfopt(&quot;digits&quot;)
{&#x27;est&#x27;: 2}
&gt;&gt;&gt; mf.setmfopt(digits=None)    # restore: remove the option again
&gt;&gt;&gt; mf.getmfopt(&quot;digits&quot;) is None
True</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, the options are kept in a module-level dict for the session.</li><li>Not available in Python: the package does no version check when it is loaded.</li><li>Not available in Python: the package prints no startup message.</li><li>In Python, a dict such as <code>{&quot;est&quot;: 2, &quot;se&quot;: 3}</code>.</li><li>In Python the value is checked and stored, but output is not styled yet.</li><li>In Python the value is checked and stored, but plots do not apply the theme yet.</li><li>In this version, only some of the printing functions read the <code>space</code> and <code>digits</code> options.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Either the value for the chosen option or a dict with all options (<code>default</code> if nothing is set).</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: all options, the <code>space</code> option, <code>setmfopt(space=False)</code>, all options again, <code>setmfopt(space=True)</code> and all options once more.</p></div>
```

## Description

```{raw} html
<p>Functions for getting and setting package options.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

getmfopt(x, default=None)
setmfopt(*unnamed, **newopts)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>unset</code></td><td>The name of an option. If unspecified, all options are returned.<br><span class="small">Python: A string, e.g. <code>getmfopt(&quot;space&quot;)</code>.</span></td></tr><tr data-args="default" data-r="default"><td><code>default</code></td><td><code>default</code></td><td><code>None</code></td><td>value to return if the option name does not exist.</td></tr><tr data-args="" data-r="..."><td><em>not an argument of getmfopt</em></td><td><code>...</code></td><td><code>n/a</code></td><td>one or more option names and the corresponding values to which they should be set.<br><span class="small">Python: Keyword arguments, e.g. <code>setmfopt(space=False)</code>. Setting an option to <code>None</code> removes it. Positional arguments are ignored, as in R.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The R package stores some of its options as a list element called <code>&quot;metafor&quot;</code> in the system options. Hence, in R, <code>getmfopt()</code> is the same as <code>getOption(&quot;metafor&quot;)</code>. One can also set <code>x</code> to the name of an option to return. With <code>setmfopt()</code>, one can set one or more options to their desired values.</p><p><code>check</code>: logical to specify whether a version check should be carried out when loading the package (the default is <code>TRUE</code>).</p><p><code>silent</code>: logical to specify whether a startup message should be issued when loading the package (the default is <code>FALSE</code>).</p><p><code>space</code>: logical to specify whether an empty line should be added before and after the output (the default is <code>True</code>).</p><p><code>digits</code>: a named vector to specify how various aspects of the output should be rounded (unset by default). The names are <code>est</code>, <code>se</code>, <code>test</code>, <code>pval</code>, <code>ci</code>, <code>var</code>, <code>sevar</code>, <code>fit</code> and <code>het</code>.</p><p><code>style</code>: a list whose elements specify the styles for various parts of the output when a terminal is used that supports ANSI color/highlight codes (unset by default). Can also be a logical and set to <code>False</code> to switch off output styling.</p><p><code>theme</code>: character string to specify how plots created by the package should be themed. The default is <code>&quot;default&quot;</code>, which means that the default foreground and background colors of plotting devices are used. Alternative options are <code>&quot;light&quot;</code> and <code>&quot;dark&quot;</code>, which forces plots to be drawn with a light or dark background, respectively. RStudio users can also set this to <code>&quot;auto&quot;</code>, in which case plotting colors are chosen depending on the RStudio theme used (for some themes, using <code>&quot;auto2&quot;</code> might be visually more appealing). One can also use <code>setmfopt(theme=&quot;custom&quot;, fg=&lt;color&gt;, bg=&lt;color&gt;)</code> to set the foreground and background colors to custom choices (depending on the colors chosen, using <code>&quot;custom2&quot;</code> might be visually more appealing).</p>
```

## Value

```{raw} html
<p>Either a vector with the value for the chosen option or a list with all options.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/mfopt.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import getmfopt, setmfopt

print(getmfopt())
print(getmfopt("space"))
setmfopt(space=False)
print(getmfopt())
setmfopt(space=True)
print(getmfopt())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (4 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: True, &#x27;theme&#x27;: &#x27;default&#x27;}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt(&quot;space&quot;))</code></p><pre class="out">True</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: False, &#x27;theme&#x27;: &#x27;default&#x27;}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: True, &#x27;theme&#x27;: &#x27;default&#x27;}</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html#examples">the examples of the R help page <code>mfopt</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;getmfopt / setmfopt and option effects&quot;, matched: 58 of 61 recorded R cases, the record lists gaps (see the gap line) and no tolerance is recorded; for the group &quot;printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)&quot;, matched: 157 of 163 recorded R cases and the record lists gaps (see the gap line); for the group &quot;getmfopt (R: getmfopt)&quot;, matched: 33 of 33 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>getmfopt / setmfopt and option effects</dd>
<dt>R reference cases</dt><dd>61 (getmfopt / setmfopt); 11 (option effects)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>58 of 61 pass, 3 not run; option effects 11 of 11 (recorded test report (recorded comparison); the project notes (overall summary) quotes &#x27;7 pass, 0 fail (re-run)&#x27; for the utilities suite)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)</dd>
<dt>R reference cases</dt><dd>163</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>157 of the 163 compared R cases matched, 6 did not; 9 of the 163 are R errors, which Python also raised with the same text in 9; first comparison 104 of 163 (first comparison on 6 December 2026 (545 of 730); two post-fix reruns the same day of the Python side only (592, then 600 of 730) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4))</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match. 4 case(s) (eff/mv/s12-fit-under-2-print-unset, eff/anovaW/s13-fit-unset-print-under-2, eff/pred/s13-fit-unset-print-under-2, eff/ci/s13-fit-unset-print-under-2): implementation bug: when the digits option is applied: R&#x27;s predict(), confint() and anova() store the resolved digits in the object when it is made, <code>metafor</code> for Python resolves them when it is printed (reverse for rma_mv: R&#x27;s rma.mv stores 4 and applies the option at print time, <code>metafor</code> for Python stores the option value in the fit); 1 case(s) (eff/escalc/s1-space-FALSE): implementation bug: option space=FALSE has no effect on this printer: the empty line before and after the output stays (R drops it); only the rma_glmm printer and emmprep(verbose=True) honour the option; 1 case(s) (eff/escalc/s6-space-FALSE-digits-3): implementation bug: two causes: space=FALSE ignored, and the digits option applied to escalc print where R does not apply it</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again twice against the same stored R results and tolerances, first 592 of 730 and then, after a second round of fixes, 600 of 730 (130 did not). The failing cases of the earlier runs were known before each rerun. Since the first rerun 8 cases changed from not matched to matched (printed output of a fit made under one digits setting and printed under another, for rma_uni, rma_mh and the multi-model case, and the printed escalc table, which now uses the digits stored when it was made) and none changed from matched to not matched. Against the first comparison 56 cases changed to matched and 1 to not matched: setmfopt(space = an empty list), which R refuses and the package now accepts. That case is a limit of the comparison script, not a decision of the package: the script writes an R list and an R logical vector the same way, so the package cannot tell them apart; two other setmfopt cases (digits given as a list and as NA) fail for the same reason. Of the 130 that still differ, 49 are differences of the package (one of them the case just described), 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored), 6 are faults of R, and 2 are faults of the comparison script (the same kind: an R list and a named vector both written as a dict); they are counted as unmatched. Printed output still differs in 6 cases: a multi-model fit made under digits 2 and printed with the option unset (R applies the option when printing, the package keeps the fit-time value); the printed anova, predict and confint results made with the option unset and printed under digits 2 (R stores the digits in the object, the package prints with 2); and two escalc tables printed with space = FALSE, which the package ignores. The fixes were made while the comparison was being prepared, so it is not blind to them. Independently verified (first comparison, first rerun and second rerun), with caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the record&#x27;s class of the one regression (space = an empty list) is &#x27;difference of the package&#x27;, which this page reads as a limit of the comparison script; the record&#x27;s reference to the file that describes the state of the package points to a file that does not exist. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 104 of 163; the previous rerun matched 149 of 163; the post-fix rerun matched 157 of 163. The counts of changes that follow are against the last earlier run named. 8 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). These cases print fitted and derived objects under option settings, so they exercise setmfopt, getmfopt, get_digits, space_on, default_digits and fmtx through the printers; the record lists them under each of those names and does not add them to the name&#x27;s own cases, so they form one further group here. This group is attached to exactly these names: getmfopt, setmfopt, get_digits, space_on, default_digits, fmtx; the ids begin eff/, one per printed object and option setting. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<dl class="ev">
<dt>Group</dt><dd>getmfopt (R: getmfopt)</dd>
<dt>R reference cases</dt><dd>33</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>33 of the 33 compared R cases matched, 0 did not; 1 of the 33 are R errors, which Python also raised with the same text in 1; first comparison 33 of 33 (first comparison on 6 December 2026 (545 of 730); two post-fix reruns the same day of the Python side only (592, then 600 of 730) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again twice against the same stored R results and tolerances, first 592 of 730 and then, after a second round of fixes, 600 of 730 (130 did not). The failing cases of the earlier runs were known before each rerun. Since the first rerun 8 cases changed from not matched to matched (printed output of a fit made under one digits setting and printed under another, for rma_uni, rma_mh and the multi-model case, and the printed escalc table, which now uses the digits stored when it was made) and none changed from matched to not matched. Against the first comparison 56 cases changed to matched and 1 to not matched: setmfopt(space = an empty list), which R refuses and the package now accepts. That case is a limit of the comparison script, not a decision of the package: the script writes an R list and an R logical vector the same way, so the package cannot tell them apart; two other setmfopt cases (digits given as a list and as NA) fail for the same reason. Of the 130 that still differ, 49 are differences of the package (one of them the case just described), 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored), 6 are faults of R, and 2 are faults of the comparison script (the same kind: an R list and a named vector both written as a dict); they are counted as unmatched. Printed output still differs in 6 cases: a multi-model fit made under digits 2 and printed with the option unset (R applies the option when printing, the package keeps the fit-time value); the printed anova, predict and confint results made with the option unset and printed under digits 2 (R stores the digits in the object, the package prints with 2); and two escalc tables printed with space = FALSE, which the package ignores. The fixes were made while the comparison was being prepared, so it is not blind to them. Independently verified (first comparison, first rerun and second rerun), with caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the record&#x27;s class of the one regression (space = an empty list) is &#x27;difference of the package&#x27;, which this page reads as a limit of the comparison script; the record&#x27;s reference to the file that describes the state of the package points to a file that does not exist. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 33 of 33; the previous rerun matched 33 of 33; the post-fix rerun matched 33 of 33. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). Attached to this name as well: the record lists 163 printed-output cases under it (157 matched, 6 not), shown as the further group &#x27;printed output of 20 kinds of object under 14 option settings&#x27;. They are the cases whose ids begin eff/ (20 kinds of printed object, each printed under settings of the options digits, space, style, theme, check and silent, set before and after the object was made), and the record lists them under getmfopt, setmfopt, get_digits, space_on, default_digits and fmtx because each exercises the option through the printers. They are not added to this name&#x27;s own 33 cases, which are clean only for stored and returned values: 33 of 33 matched. Of the 6 unmatched printed cases, 1 (and 1 more with the escalc cause) are the printers ignoring space = FALSE, 0 a length-one named digits ignored by the printers, 4 the option applied at the wrong time (predict, confint, anova store the digits in the object; rma_mv applies the option when printing), and 0 the escalc print, which in R ignores the digits option. The attachment follows the record&#x27;s listing and is a wiring choice: removing the name from that group&#x27;s name list restores the label of the name&#x27;s own cases. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#util_opt">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.getmfopt(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html"><code>mfopt</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/mfopt.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/getmfopt.html"><code>getmfopt</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/mfopt.html"><code>mfopt</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>getmfopt</code>.</p>
<p>R help page: <a href="topics/mfopt.html"><code>mfopt</code></a> (translated for Python on this page). Also documented on: <a href="topics/misc-options.html"><code>misc-options</code></a>.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
