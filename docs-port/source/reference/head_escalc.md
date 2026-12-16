```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `head_escalc`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;escalc&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.head_escalc(x, n=6)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L1720-L1752">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html"><code>methods.escalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">First rows of an ``Escalc`` object.

Parameters
----------
x : Escalc
    Object to subset.
n : int, default 6
    Number of rows. A negative value drops that many rows from the end.

Returns
-------
Escalc
    Object with the selected rows and all columns and attributes. Also available as the
    ``head`` method of an ``Escalc`` object.

See Also
--------
getitem_escalc : General row and column selection.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(&quot;GEN&quot;, yi=[0.1, 0.2, 0.3], vi=[0.01, 0.02, 0.03])
&gt;&gt;&gt; len(mf.head_escalc(dat, 2))
2
&gt;&gt;&gt; len(mf.head_escalc(dat, -1))
2</pre></details><h4 class="py-notes-h">Return value</h4><p>Each function returns an Escalc object (getitem_escalc can also return a single column as a vector, as in R). dollar_assign_escalc changes x in place and returns it.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="summary_escalc.html"><code>summary_escalc</code></a>: add standard errors, test statistics and confidence limits to the effect sizes</li></ul><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Methods for escalc results (objects of R class &quot;escalc&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'escalc'
getitem_escalc(x, i, j, drop, list_style=False)
# S3 method for class 'escalc'
dollar_assign_escalc(x, name, value)
# S3 method for class 'escalc'
cbind_escalc(*args, **named)
# S3 method for class 'escalc'
rbind_escalc(*args, deparse_level=1)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an Escalc object (the result of escalc).</td></tr><tr data-args="" data-r="..."><td><em>not an argument of head_escalc</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For getitem_escalc: j selects columns (names, 0-based integers, a boolean mask or a slice) and drop specifies whether a single selected column is returned as a vector (default True when only columns are selected and one remains, False otherwise). For cbind_escalc and rbind_escalc, the objects to combine are given positionally; cbind_escalc takes named vectors as keyword arguments (they become new columns).</td></tr><tr data-args="n" data-r=""><td><code>n</code></td><td><em>not in R</em></td><td><code>6</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>i</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Rows to keep (getitem_escalc): 0-based integers, a boolean mask (None entries are missing), a slice, a list of row names, or a function f(columns) that receives a dict of the columns and returns one of these (this replaces R&#x27;s evaluation of i inside the object, for example lambda c: c[&quot;alloc&quot;] == &quot;random&quot;). Negative-index exclusion as in R is not offered; use a mask.<br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>i</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>j</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>j</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>drop</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>drop</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>list_style</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> getitem_escalc: True mimics R&#x27;s x[j] (select columns only, never drop).<br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>list_style</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>name</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the name of the column to add, replace or remove.<br><span class="small">Python: taken by <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> (<code>name</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>value</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the new values (a scalar or a vector whose length divides the number of rows is recycled); None removes the column.<br><span class="small">Python: taken by <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> (<code>value</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>deparse_level</code><br><em>not an argument of head_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> rbind_escalc: kept for compatibility with R&#x27;s rbind; it has no effect.<br><span class="small">Python: taken by <a href="rbind_escalc.html"><code>rbind_escalc</code></a> (<code>deparse_level</code>, default <code>1</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Note

```{raw} html
<p>For getitem_escalc, any variables used in the i argument are searched for within object x first when i is given as a function of the columns (see Examples). This happens automatically for an expression such as dat[alloc == &quot;random&quot;,].</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.escalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, getitem_escalc

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### select rows where variable 'alloc' is equal to 'random'
print(getitem_escalc(dat, np.asarray(dat["alloc"]) == "random"))

### variables specified are automatically searched for within the object itself
print(getitem_escalc(dat, lambda c: np.asarray(c["alloc"]) == "random"))
### note: this behavior is specific to 'escalc' objects; this doesn't work for regular data frames
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (19 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(getitem_escalc(dat, np.asarray(dat[&quot;alloc&quot;]) == &quot;random&quot;))</code></p><pre class="out">  trial            author year tpos  tneg cpos  cneg ablat  alloc      yi     vi 
1     1           Aronson 1948    4   119   11   128    44 random -0.8893 0.3256 
2     2  Ferguson &amp; Simes 1949    6   300   29   274    55 random -1.5854 0.1946 
3     3   Rosenthal et al 1960    3   228   11   209    42 random -1.3481 0.4154 
4     4 Hart &amp; Sutherland 1977   62 13536  248 12619    52 random -1.4416 0.0200 
7     7  Vandiviere et al 1973    8  2537   10   619    19 random -1.6209 0.2230 
8     8        TPT Madras 1980  505 87886  499 87892    13 random  0.0120 0.0040 
9     9  Coetzee &amp; Berjak 1968   29  7470   45  7232    27 random -0.4694 0.0564 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getitem_escalc(dat, lambda c: np.asarray(c[&quot;alloc&quot;]) == &quot;random&quot;))</code></p><pre class="out">  trial            author year tpos  tneg cpos  cneg ablat  alloc      yi     vi 
1     1           Aronson 1948    4   119   11   128    44 random -0.8893 0.3256 
2     2  Ferguson &amp; Simes 1949    6   300   29   274    55 random -1.5854 0.1946 
3     3   Rosenthal et al 1960    3   228   11   209    42 random -1.3481 0.4154 
4     4 Hart &amp; Sutherland 1977   62 13536  248 12619    52 random -1.4416 0.0200 
7     7  Vandiviere et al 1973    8  2537   10   619    19 random -1.6209 0.2230 
8     8        TPT Madras 1980  505 87886  499 87892    13 random  0.0120 0.0040 
9     9  Coetzee &amp; Berjak 1968   29  7470   45  7232    27 random -0.4694 0.0564 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>escalc methods (summary, aggregate, head, [, $, $&lt;-, rbind, cbind, print, format)</dd>
<dt>R reference cases</dt><dd>46</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>46 of the 46 R cases matched, 0 did not; 3 of the 46 are R errors, which Python also raised with the same text in 3 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<dl class="ev">
<dt>Group</dt><dd>head_escalc (the head of the escalc data sets)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 compared cases matched, 0 did not; first comparison 22 of 22; previous rerun 22 of 22 (first comparison on 6 December 2026 (256 of 283), blind as to the tolerances and the comparison script; first post-fix rerun the same day of the Python side only (258 of 283); second post-fix rerun the same day of the Python side only (283 of 283), against the same stored R results and tolerances, not blind to the fixes, which are the two changes the first comparison itself proposed (R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-measure-attr-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Post-fix rerun, not blind: the first comparison matched 256 of 283 cases (27 did not); a first rerun after two fixes (the width rule of the printed layout, and a copy of the data frame so that its attributes reach a column taken from it) matched 258 of 283 (the two printed-output cases that were known to fail); a second rerun, after two more fixes in the fit functions (the measure and the sample sizes are now read from the attributes of a pandas column, and the measure of the second to fourth outcome column of an escalc object is read from that column&#x27;s own attribute), matched 283 of 283. Each rerun was of the Python side alone, against the same stored R results and the same tolerances. 25 cases changed from not matched to matched in the second rerun (27 against the first comparison) and no case changed from matched to not matched, against either earlier run (regressions: none). The two fixes of the second rerun are the changes that the first comparison itself proposed, so a match after them is not independent evidence of agreement. R and Python numbers are compared from 15-digit text, so agreement is shown to about 1e-13 relative at best. Independent check, with caveats: the verifier&#x27;s own comparator gives 283 of 283 (258 and 256 for the earlier runs) and found no loosening. It could not confirm that the package source stayed unchanged while these runs were made: the runs ended about 05:59 on 6 December 2026, and the source files of rma_uni, rma_mv and rma_glmm had a later modification time (06:00) and checksums that differ from those recorded before the runs, so the result holds for the source as it stood at about 05:58 and cannot be reproduced byte for byte now (the working copy is shared and uncommitted, and was being edited by others). The fixes themselves read correctly against R, but the same two files carry unrelated edits of others, so the change cannot be attributed to these fixes alone; one possible side effect was not tested: in rma_mv a measure read from a pandas column&#x27;s attributes may override a measure the user passed. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc_methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.head_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html"><code>methods.escalc</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.escalc.html"><code>methods.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>head.escalc</code>.</p>
<p>R help page: <a href="topics/methods.escalc.html"><code>methods.escalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
