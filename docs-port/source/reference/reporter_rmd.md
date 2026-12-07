```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `reporter_rmd`

```{raw} html
<p class="rd-title sig-summary">Dynamically Generated Analysis Reports for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.reporter_rmd(</span><span class="sig-l">    x, dir_=&quot;&lt;DIR&gt;&quot;, filename=&quot;rep&quot;, format=&quot;html_document&quot;, digits=None,</span><span class="sig-l">    forest=None, funnel=None, footnotes=False, object_name=None, call=&quot;&quot;,</span><span class="sig-l">    r_version=&quot;4.6.0&quot;, metafor_version=&quot;5.3.4&quot;</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L721-L977">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/reporter.html"><code>reporter</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Build the R Markdown text of an analysis report, without writing any file.

This is the text that :func:`reporter` writes to its ``.rmd`` file: a header, a setup chunk, methods and results
sections, notes and references. Only the lines are returned, nothing is rendered or saved.

Parameters
----------
x : RmaUni
    A fitted intercept-only model from :func:`rma_uni` (weighted, ``test`` &quot;z&quot; or &quot;knha&quot;).
dir_ : str, default &quot;&lt;DIR&gt;&quot;
    Directory name written into the document. A directory that is given must exist, as in R.
filename : str, default &quot;rep&quot;
    File name (without extension) written into the document.
format : str, default &quot;html_document&quot;
    Output format: &quot;html_document&quot;, &quot;pdf_document&quot; or &quot;word_document&quot; (may be abbreviated).
digits : int, optional
    Digits for the reported numbers. If None, the value stored in ``x`` is used.
forest, funnel : bool or str, optional
    False leaves out the forest or funnel plot chunk; a string adds those arguments to the plot call.
footnotes : bool, default False
    Whether to add explanatory footnotes.
object_name : str, optional
    Name of the model object as shown in the code of the report. If None, the unnamed form is used.
call : str, default &quot;&quot;
    The model call as text, shown in the report.
r_version, metafor_version : str
    Version strings written into the report.

Returns
-------
list of str
    The lines of the R Markdown document.

Raises
------
ValueError
    For the model types and settings that :func:`reporter` refuses (moderators, custom weights, one study, ...).

See Also
--------
reporter

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; lines = mf.reporter_rmd(res)
&gt;&gt;&gt; lines[:3]
[&#x27;---&#x27;, &#x27;output:&#x27;, &#x27;  html_document:&#x27;]
&gt;&gt;&gt; isinstance(lines, list) and len(lines) &gt; 20
True</pre></details><h4 class="py-notes-h">Description: the Python version</h4><ul><li>In Python, the function writes the R Markdown (.rmd) source of the report and returns its path; rendering it to html, pdf or docx is not available yet.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python only the .rmd file is written; render it yourself with R&#x27;s rmarkdown if needed.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>The path (a string) to the generated R Markdown (.rmd) file. In R, the function generates either a html, pdf, or docx file and returns (invisibly) the path to the generated document; rendering is not available yet in Python.</p></div>
```

## Description

```{raw} html
<p>Function to dynamically generate an analysis report for a model fitted with rma_uni.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

reporter(
    x, dir=None, filename=None, format="html_document", open=False,
    digits=None, forest=None, funnel=None, footnotes=False, verbose=False,
    object_name=None, call=None, render=False
)
# S3 method for class 'rma.uni'
reporter(
    x, dir=None, filename=None, format="html_document", open=False,
    digits=None, forest=None, funnel=None, footnotes=False, verbose=False,
    object_name=None, call=None, render=False
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted intercept-only model from rma_uni (weighted, with test &quot;z&quot; or &quot;knha&quot;, and no custom weights).</td></tr><tr data-args="" data-r="dir"><td><em>not an argument of reporter_rmd</em></td><td><code>dir</code></td><td><code>n/a</code></td><td>optional string to specify the directory for creating the report. If unspecified, the system temporary directory is used.<br><span class="small">Python: taken by <a href="reporter.html"><code>reporter</code></a> (<code>dir</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="filename" data-r="filename"><td><code>filename</code></td><td><code>filename</code></td><td><code>&quot;rep&quot;</code></td><td>optional string to specify the filename (without file extension) for the report. If unspecified, the function sets a filename automatically (&quot;report_&quot; followed by object_name).</td></tr><tr data-args="format" data-r="format"><td><code>format</code></td><td><code>format</code></td><td><code>&quot;html_document&quot;</code></td><td>output format for the report (either &quot;html_document&quot;, &quot;pdf_document&quot;, or &quot;word_document&quot;). Can be abbreviated. See Note.</td></tr><tr data-args="" data-r="open"><td><em>not available</em></td><td><code>open</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the report should be opened after it has been generated (the default in R is TRUE). Accepted but ignored in Python, since the report is not rendered.<br><span class="small">Python: Opening the report is not available yet in Python.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="forest" data-r="forest"><td><code>forest</code></td><td><code>forest</code></td><td><code>None</code></td><td>either a logical which will suppress the drawing of the forest plot when set to false or a string with arguments to be added to the call to forest for generating the forest plot.</td></tr><tr data-args="funnel" data-r="funnel"><td><code>funnel</code></td><td><code>funnel</code></td><td><code>None</code></td><td>either a logical which will suppress the drawing of the funnel plot when set to false or a string with arguments to be added to the call to funnel for generating the funnel plot.</td></tr><tr data-args="footnotes" data-r="footnotes"><td><code>footnotes</code></td><td><code>footnotes</code></td><td><code>False</code></td><td>logical to specify whether additional explanatory footnotes should be added to the report (the default is false).</td></tr><tr data-args="" data-r="verbose"><td><em>not available</em></td><td><code>verbose</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether information on the progress of the report generation should be provided (the default in R is TRUE). Accepted but ignored in Python.<br><span class="small">Python: Progress messages are not available yet in Python.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: There is no catch-all argument in Python; see object_name and call below.</span></td></tr><tr data-args="dir_" data-r=""><td><code>dir_</code></td><td><em>not in R</em></td><td><code>&quot;&lt;DIR&gt;&quot;</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="object_name" data-r=""><td><code>object_name</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The name of the model object as it should appear in the report and in the default filename (R takes it from the name of the variable passed as x).</td></tr><tr data-args="call" data-r=""><td><code>call</code></td><td><em>not in R</em></td><td><code>&quot;&quot;</code></td><td><strong>Python only.</strong> The text of the model-fitting call to show in the report (R takes it from the stored call).</td></tr><tr data-args="r_version" data-r=""><td><code>r_version</code></td><td><em>not in R</em></td><td><code>&quot;4.6.0&quot;</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="metafor_version" data-r=""><td><code>metafor_version</code></td><td><em>not in R</em></td><td><code>&quot;5.3.4&quot;</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>render</code><br><em>not an argument of reporter_rmd</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="reporter.html"><code>reporter</code></a> (<code>render</code>, default <code>False</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function dynamically generates an analysis report based on the model object. The report includes information about the model that was fitted, the distribution of the effect size estimates, the pooled estimate based on the fitted model, tests and statistics that are informative about potential heterogeneity in the true effects, checks for outliers and/or influential studies, and tests for funnel plot asymmetry. By default, a forest plot and a funnel plot are also provided (these can be suppressed by setting forest=false and/or funnel=false).</p>
```

## Value

```{raw} html
<p>The function generates either a html, pdf, or docx file and returns (invisibly) the path to the generated document.</p>
```

## Note

```{raw} html
<p>Since the report is created based on an R Markdown document that is generated by the function, rendering it requires R with the rmarkdown package and pandoc. The files references.bib and apa.csl are not copied and the model is not saved, so these must be supplied for the references to render.</p><p>To render the report into a pdf document (i.e., using format=&quot;pdf_document&quot;) requires a LaTeX installation. If LaTeX is not already installed, you could try using the R package tinytex to install a lightweight LaTeX distribution based on TeX Live.</p><p>Once the report is generated, the function opens the output file (either a .html, .pdf, or .docx file) with an appropriate application (if open=TRUE). This will only work when an appropriate application for the file type is installed and associated with the extension.</p><p>If filename is unspecified, the default is to use report, followed by an underscore (i.e., _) and the name of the object (object_name). Both the R Markdown file (with extension .rmd) and the actual report (with extension .html, .pdf, or .docx) are named accordingly, the model object is also saved to a file (with the same filename, but with extension .rdata), and the files references.bib and apa.csl are copied to the same directory (these files are needed to generate the references in APA format).</p><p>Since the report is put together based on predefined text blocks, the writing is not very elegant. Also, using personal pronouns (&#x27;I&#x27; or &#x27;we&#x27;) does not make sense for such a report, so a lot of passive voice is used.</p><p>The generated report provides an illustration of how the results of the model can be reported, but is not a substitute for a careful examination of the results.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/reporter.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, reporter
import numpy as np
from metafor import escalc, rma

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")
slab = [f"{a}, {int(y)}" for a, y in zip(dat_bcg["author"], dat_bcg["year"])]
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, slab=slab)
### fit random-effects model
res = rma("yi", "vi", data=dat)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### generate report
reporter(res)
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/reporter.html#examples">the examples of the R help page <code>reporter</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;reporter() (the .rmd file it writes; 20 models, 12 argument variants, 8 error cases)&quot;, matched: 37 of 39 recorded R cases and the record lists gaps (see the gap line); for the group &quot;reporter_rmd (R: reporter_rmd)&quot;, matched: 107 of 109 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>reporter() (the .rmd file it writes; 20 models, 12 argument variants, 8 error cases)</dd>
<dt>R reference cases</dt><dd>39</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>37 of the 39 R cases matched, 2 did not; 8 of the 39 are R errors, which Python also raised with the same text in 8 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label)</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 2 case(s) (reporter/D3REML, reporter/D3FE): R&#x27;s reporter() itself stops here (&#x27;Model matrix no longer of full rank after addition of predictor. Cannot fit model.&#x27;) and Python stops with the same message; counted as not matched because the comparison script took an empty file left on disk as written output (a fault of the comparison script, not a difference in behaviour)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 656 matches and 8 not matched when a missing name is counted as a failure. reporter_rmd builds the text of the report only; the comparison hands R&#x27;s deparsed model call and the version strings to Python. Post-fix rerun, 6 December 2026, not blind: the first run on 5 December matched 660 of the 664 cases; after <code>metafor</code> for Python was fixed, the Python side was run again against the same stored R results and the same tolerances and matched 662 of the 664. No case changed from matched to unmatched. The two unmatched cases are read as a fault of the comparison script, not of <code>metafor</code> for Python: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file left on disk as written output. This page&#x27;s label rests on the rerun (662 of 664). In this group, 1 case(s) changed to matched in the rerun (reporter/err/dir-missing). </p>
<dl class="ev">
<dt>Group</dt><dd>reporter_rmd (R: reporter_rmd)</dd>
<dt>R reference cases</dt><dd>109</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>107 of the 109 compared R cases matched, 2 did not; 27 of the 109 are R errors, which Python also raised with the same text in 20; first comparison 107 of 109 (first comparison on 6 December 2026 (545 of 730); two post-fix reruns the same day of the Python side only (592, then 600 of 730) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 1 case(s) (rep/edge/const-yi/text): R fault: R&#x27;s reporter() stops with a base-R internal error (&#x27;missing value where TRUE/FALSE needed&#x27;) on constant yi and leaves a 0-byte .rmd; <code>metafor</code> for Python writes a report. Not stable under the 1e-12 jitter (the jitter removes the degeneracy and R then writes the report); 1 case(s) (rep/edge/zero-vi/text): R fault: both stop; R with a base-R internal error (&#x27;missing value where TRUE/FALSE needed&#x27;) inside reporter(), <code>metafor</code> for Python with &#x27;not enough finite observations&#x27;; the texts differ</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again twice against the same stored R results and tolerances, first 592 of 730 and then, after a second round of fixes, 600 of 730 (130 did not). The failing cases of the earlier runs were known before each rerun. Since the first rerun 8 cases changed from not matched to matched (printed output of a fit made under one digits setting and printed under another, for rma_uni, rma_mh and the multi-model case, and the printed escalc table, which now uses the digits stored when it was made) and none changed from matched to not matched. Against the first comparison 56 cases changed to matched and 1 to not matched: setmfopt(space = an empty list), which R refuses and the package now accepts. That case is a limit of the comparison script, not a decision of the package: the script writes an R list and an R logical vector the same way, so the package cannot tell them apart; two other setmfopt cases (digits given as a list and as NA) fail for the same reason. Of the 130 that still differ, 49 are differences of the package (one of them the case just described), 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored), 6 are faults of R, and 2 are faults of the comparison script (the same kind: an R list and a named vector both written as a dict); they are counted as unmatched. Printed output still differs in 6 cases: a multi-model fit made under digits 2 and printed with the option unset (R applies the option when printing, the package keeps the fit-time value); the printed anova, predict and confint results made with the option unset and printed under digits 2 (R stores the digits in the object, the package prints with 2); and two escalc tables printed with space = FALSE, which the package ignores. The fixes were made while the comparison was being prepared, so it is not blind to them. Independently verified (first comparison, first rerun and second rerun), with caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the record&#x27;s class of the one regression (space = an empty list) is &#x27;difference of the package&#x27;, which this page reads as a limit of the comparison script; the record&#x27;s reference to the file that describes the state of the package points to a file that does not exist. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 107 of 109; the previous rerun matched 107 of 109; the post-fix rerun matched 107 of 109. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ln_reporter_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.reporter_rmd(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/reporter.html"><code>reporter</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/reporter.html"><code>reporter</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/reporter.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>reporter.rma.uni</code>.</p>
<p>R help page: <a href="topics/reporter.html"><code>reporter</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>reporter</code> under Convenience Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
