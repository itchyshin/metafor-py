```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `setmfopt`

```{raw} html
<p class="rd-title sig-summary">Getting and Setting Package Options</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.setmfopt(*unnamed, **newopts)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L139-L221">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html"><code>mfopt</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Set one or more package options.

Options are global for the session. R: ``setmfopt()``.

Parameters
----------
*unnamed
    Ignored (as in R).
**newopts
    Option names and the values to set. A value of None removes the option. Supported options:

    ``space`` : bool
        Whether an empty line is added before and after printed output (default True).
    ``digits`` : dict or array_like of numbers
        How many digits to show for various parts of the output, e.g.
        ``{&quot;est&quot;: 2, &quot;se&quot;: 3, &quot;test&quot;: 2, &quot;pval&quot;: 3, &quot;ci&quot;: 2, &quot;var&quot;: 3, &quot;sevar&quot;: 3, &quot;fit&quot;: 3, &quot;het&quot;: 3}``.
        See :func:`get_digits`.
    ``style`` : dict or bool
        Styles for parts of the output on a terminal that supports ANSI colors; False switches styling off.
    ``theme`` : str
        Theme for plots: ``&quot;default&quot;``, ``&quot;light&quot;``, ``&quot;dark&quot;``, ``&quot;auto&quot;``, ``&quot;custom&quot;`` or the variants with
        a trailing 2 (e.g. ``&quot;dark2&quot;``). With ``&quot;custom&quot;``, set the colors via ``fg`` and ``bg``.
    ``fg``, ``bg`` : str
        Foreground and background color for ``theme=&quot;custom&quot;``.

Raises
------
ValueError
    If a value has the wrong type (for example ``space`` that is not a bool).

Notes
-----
Options changed with this function stay in effect for the session, so restore them (set to None) when you
only want a temporary change.

See Also
--------
getmfopt, get_digits, space_on

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.setmfopt(space=False)
&gt;&gt;&gt; mf.getmfopt(&quot;space&quot;)
False
&gt;&gt;&gt; mf.setmfopt(space=True)     # restore the default
&gt;&gt;&gt; mf.getmfopt(&quot;space&quot;)
True
&gt;&gt;&gt; mf.setmfopt(theme=&quot;dark&quot;)
&gt;&gt;&gt; mf.getmfopt(&quot;theme&quot;)
&#x27;dark&#x27;
&gt;&gt;&gt; mf.setmfopt(theme=None)     # restore: remove the option
&gt;&gt;&gt; mf.getmfopt(&quot;theme&quot;) is None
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not an argument of setmfopt</em></td><td><code>x</code></td><td><code>n/a</code></td><td>The name of an option. If unspecified, all options are returned.<br><span class="small">Python: A string, e.g. <code>getmfopt(&quot;space&quot;)</code>.</span><br><span class="small">Python: taken by <a href="getmfopt.html"><code>getmfopt</code></a> (<code>x</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="default"><td><em>not an argument of setmfopt</em></td><td><code>default</code></td><td><code>n/a</code></td><td>value to return if the option name does not exist.<br><span class="small">Python: taken by <a href="getmfopt.html"><code>getmfopt</code></a> (<code>default</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="unnamed newopts" data-r="..."><td><code>*unnamed</code>, <code>**newopts</code></td><td><code>...</code></td><td><code>n/a</code></td><td>one or more option names and the corresponding values to which they should be set.<br><span class="small">Python: Keyword arguments, e.g. <code>setmfopt(space=False)</code>. Setting an option to <code>None</code> removes it. Positional arguments are ignored, as in R.</span></td></tr></tbody></table>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>setmfopt (R: setmfopt)</dd>
<dt>R reference cases</dt><dd>113</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>113 of the 113 compared R cases matched, 0 did not; 26 of the 113 are R errors, which Python also raised with the same text in 26; first comparison 108 of 113 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen), and on 10 December 2026 (721 of 730, with the repaired script and nothing else changed); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/oe))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730. Run again on 10 December 2026, after further fixes to the package, with that repaired script and nothing else changed: 721 of 730 matched (9 do not match). So 721 is a repaired, not a blind count. Since the repaired run of 8 December, 112 cases changed from not matched to matched and none from matched to not matched. Of the 9 that still differ, 3 are differences of the package and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 724 of 730 cases (721 before). Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7, 8 and 10 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 108 of 113; the first rerun matched 110 of 113; the second rerun matched 110 of 113; the previous rerun matched 110 of 113; the rerun of 7 December matched 110 of 113; the rerun of 8 December matched 113 of 113; the post-fix rerun matched 113 of 113. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). Attached to this name as well: the record lists 163 printed-output cases under it, all matched, shown as the further group &#x27;printed output of 20 kinds of object under 14 option settings&#x27; (ids beginning eff/). They are not added to this name&#x27;s own 113 cases (113 of 113 matched). The attachment follows the record&#x27;s listing and is a wiring choice. State of the package at run time: the counts given here are from the rerun of 13 December 2026, on Python 3.13.2 and NumPy 2.3.3 and the committed source of local git commit 9c23b26f (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)</dd>
<dt>R reference cases</dt><dd>163</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>163 of the 163 compared R cases matched, 0 did not; 9 of the 163 are R errors, which Python also raised with the same text in 9; first comparison 104 of 163 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen), and on 10 December 2026 (721 of 730, with the repaired script and nothing else changed); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/oe))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730. Run again on 10 December 2026, after further fixes to the package, with that repaired script and nothing else changed: 721 of 730 matched (9 do not match). So 721 is a repaired, not a blind count. Since the repaired run of 8 December, 112 cases changed from not matched to matched and none from matched to not matched. Of the 9 that still differ, 3 are differences of the package and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 724 of 730 cases (721 before). Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7, 8 and 10 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 104 of 163; the first rerun matched 149 of 163; the second rerun matched 157 of 163; the previous rerun matched 163 of 163; the rerun of 7 December matched 163 of 163; the rerun of 8 December matched 163 of 163; the post-fix rerun matched 163 of 163. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). These cases print fitted and derived objects under option settings, so they exercise setmfopt, getmfopt, get_digits, space_on, default_digits and fmtx through the printers; the record lists them under each of those names and does not add them to the name&#x27;s own cases, so they form one further group here. This group is attached to exactly these names: getmfopt, setmfopt, get_digits, space_on, default_digits, fmtx; the ids begin eff/, one per printed object and option setting. State of the package at run time: the counts given here are from the rerun of 13 December 2026, on Python 3.13.2 and NumPy 2.3.3 and the committed source of local git commit 9c23b26f (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#optemm_setmfopt_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.setmfopt(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html"><code>mfopt</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/mfopt.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/setmfopt.html"><code>setmfopt</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/mfopt.html"><code>mfopt</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>setmfopt</code>.</p>
<p>R help page: <a href="topics/mfopt.html"><code>mfopt</code></a> (translated for Python on this page). Also documented on: <a href="topics/misc-options.html"><code>misc-options</code></a>.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
