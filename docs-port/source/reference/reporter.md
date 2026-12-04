```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `reporter`

```{raw} html
<p class="rd-title sig-summary">Dynamically Generated Analysis Reports for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.reporter(</span><span class="sig-l">    x, dir=None, filename=None, format=&quot;html_document&quot;, open=False,</span><span class="sig-l">    digits=None, forest=None, funnel=None, footnotes=False, verbose=False,</span><span class="sig-l">    object_name=None, call=None, render=False</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L969-L1108">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/reporter.html"><code>reporter</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Write an R Markdown analysis report for a fitted model.

The report describes the fitted model, the distribution of the estimates, the pooled estimate, heterogeneity
tests and statistics, outlier and influence checks, and tests for funnel plot asymmetry, with a forest plot and
a funnel plot by default. R: ``reporter()``.

By default this function writes the ``.rmd`` file and returns its path. If R is installed (``Rscript`` on the
path), ``references.bib`` and ``apa.csl`` are copied from R&#x27;s metafor installation into the directory, as R does.
The report loads the saved model and draws the plots with R code, so rendering needs R. With ``render=True`` the
model is refitted in R from the same data (a warning is given if the refit does not reproduce the estimates), saved as
``.rdata``, and ``rmarkdown::render()`` turns the file into html, pdf or docx. The text of the report is always the
text built here. The saved model is not the Python object and the figures are drawn by R.

Parameters
----------
x : RmaUni
    A fitted intercept-only model from :func:`rma_uni`, weighted, with ``test`` &quot;z&quot; or &quot;knha&quot; and no custom
    weights.
dir : str, optional
    Directory for the report; it must exist. If None, the system temporary directory is used.
filename : str, optional
    File name without extension. If None, &quot;report_&quot; followed by ``object_name`` is used.
format : str, default &quot;html_document&quot;
    &quot;html_document&quot;, &quot;pdf_document&quot; or &quot;word_document&quot; (may be abbreviated).
open : bool, default False
    Open the rendered report with the system viewer. Needs ``render=True``; otherwise a warning is given.
digits : int, optional
    Digits for the reported numbers. If None, the value stored in ``x`` is used.
forest, funnel : bool or str, optional
    False leaves out the plot chunk; a string adds those arguments to the plot call.
footnotes : bool, default False
    Whether to add explanatory footnotes.
verbose : bool, default False
    Write the progress messages of R&#x27;s reporter() to standard error.
object_name : str, optional
    Name of the model object used in the report and in the default file name.
call : str, optional
    The model call as text, shown in the report.
render : bool, default False
    Save the model and render the report with R (needs Rscript with the rmarkdown and metafor packages, plus
    pandoc; pdf also needs LaTeX).

Returns
-------
str
    Path of the ``.rmd`` file, or of the rendered file if ``render=True``.

Raises
------
ValueError
    If the model has moderators, custom weights, a single study, ``test`` other than &quot;z&quot; or &quot;knha&quot;, or if
    ``dir`` does not exist.
TypeError
    If ``x`` is not an :func:`rma_uni` fit.

Notes
-----
The report is built from fixed text blocks. It illustrates how to report results and does not replace a
careful look at them. Use :func:`reporter_rmd` to get the text without writing a file.

See Also
--------
reporter_rmd

Examples
--------
The call below would write ``report_res.rmd`` into the directory given by ``dir``, so only the argument
checks (which stop before anything is written) are run here:

&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28, 0.10]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04, 0.05]
&gt;&gt;&gt; dat = {&quot;yi&quot;: yi, &quot;vi&quot;: vi, &quot;g&quot;: [&quot;a&quot;, &quot;a&quot;, &quot;b&quot;, &quot;b&quot;, &quot;c&quot;, &quot;c&quot;, &quot;a&quot;, &quot;b&quot;]}
&gt;&gt;&gt; res_mod = mf.rma(yi, vi, mods=&quot;~ g&quot;, data=dat)
&gt;&gt;&gt; try:
...     mf.reporter(res_mod)
... except ValueError as err:
...     print(str(err)[:46])
Cannot currently use reporter function for mod</pre></details><h4 class="py-notes-h">Description: the Python version</h4><ul><li>In Python, the function writes the R Markdown (.rmd) source of the report and returns its path; rendering it to html, pdf or docx is not available yet.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python only the .rmd file is written; render it yourself with R&#x27;s rmarkdown if needed.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>The path (a string) to the generated R Markdown (.rmd) file. In R, the function generates either a html, pdf, or docx file and returns (invisibly) the path to the generated document; rendering is not available yet in Python.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted intercept-only model from rma_uni (weighted, with test &quot;z&quot; or &quot;knha&quot;, and no custom weights).</td></tr><tr data-args="dir" data-r="dir"><td><code>dir</code></td><td><code>dir</code></td><td><code>None</code></td><td>optional string to specify the directory for creating the report. If unspecified, the system temporary directory is used.</td></tr><tr data-args="filename" data-r="filename"><td><code>filename</code></td><td><code>filename</code></td><td><code>None</code></td><td>optional string to specify the filename (without file extension) for the report. If unspecified, the function sets a filename automatically (&quot;report_&quot; followed by object_name).</td></tr><tr data-args="format" data-r="format"><td><code>format</code></td><td><code>format</code></td><td><code>&quot;html_document&quot;</code></td><td>output format for the report (either &quot;html_document&quot;, &quot;pdf_document&quot;, or &quot;word_document&quot;). Can be abbreviated. See Note.</td></tr><tr data-args="open" data-r="open"><td><code>open</code></td><td><code>open</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether the report should be opened after it has been generated (the default in R is TRUE). Accepted but ignored in Python, since the report is not rendered.<br><span class="small">Python: Opening the report is not available yet in Python.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="forest" data-r="forest"><td><code>forest</code></td><td><code>forest</code></td><td><code>None</code></td><td>either a logical which will suppress the drawing of the forest plot when set to false or a string with arguments to be added to the call to forest for generating the forest plot.</td></tr><tr data-args="funnel" data-r="funnel"><td><code>funnel</code></td><td><code>funnel</code></td><td><code>None</code></td><td>either a logical which will suppress the drawing of the funnel plot when set to false or a string with arguments to be added to the call to funnel for generating the funnel plot.</td></tr><tr data-args="footnotes" data-r="footnotes"><td><code>footnotes</code></td><td><code>footnotes</code></td><td><code>False</code></td><td>logical to specify whether additional explanatory footnotes should be added to the report (the default is false).</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether information on the progress of the report generation should be provided (the default in R is TRUE). Accepted but ignored in Python.<br><span class="small">Python: Progress messages are not available yet in Python.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: There is no catch-all argument in Python; see object_name and call below.</span></td></tr><tr data-args="object_name" data-r=""><td><code>object_name</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The name of the model object as it should appear in the report and in the default filename (R takes it from the name of the variable passed as x).</td></tr><tr data-args="call" data-r=""><td><code>call</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The text of the model-fitting call to show in the report (R takes it from the stored call).</td></tr><tr data-args="render" data-r=""><td><code>render</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>dir_</code><br><em>not an argument of reporter</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="reporter_rmd.html"><code>reporter_rmd</code></a> (<code>dir_</code>, default <code>&quot;&lt;DIR&gt;&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>r_version</code><br><em>not an argument of reporter</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="reporter_rmd.html"><code>reporter_rmd</code></a> (<code>r_version</code>, default <code>&quot;4.6.0&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>metafor_version</code><br><em>not an argument of reporter</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="reporter_rmd.html"><code>reporter_rmd</code></a> (<code>metafor_version</code>, default <code>&quot;5.3.4&quot;</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 24 of 24 recorded R cases; the record lists gaps (see the gap line); no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>reporter (R Markdown text and error messages)</dd>
<dt>R reference cases</dt><dd>11 (Rmd text, line by line); 13 (error messages)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of 11 and 13 of 13 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>reporter to PDF needs pdflatex and is not verified.</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reporter">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.reporter(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/reporter.html"><code>reporter</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/reporter.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/reporter.html"><code>reporter</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/reporter.html"><code>reporter</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/reporter.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>reporter</code>, <code>reporter.rma.uni</code>.</p>
<p>R help page: <a href="topics/reporter.html"><code>reporter</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
