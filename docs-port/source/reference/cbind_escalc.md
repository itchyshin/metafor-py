```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `cbind_escalc`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;escalc&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.cbind_escalc(*args, **named)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L1072-L1161">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html"><code>methods.escalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Combine ``Escalc`` objects and variables column-wise.

R: ``cbind()`` applied to objects of class ``escalc``. The first positional argument sets the
class and attributes of the result (as in R, where dispatch is on the first argument).

Parameters
----------
*args : Escalc or dict
    Objects or dicts of columns to combine, in order. All must have the same number of rows.
**named : array_like or Escalc or dict
    Named arguments. A vector or scalar becomes a new column (recycled to the number of rows);
    a table is added with the argument name as a prefix (``name.column``) when it has more than
    one column.

Returns
-------
Escalc
    Object with the columns of all arguments side by side.

See Also
--------
rbind_escalc : Stack objects row-wise.
dollar_assign_escalc : Add a single column in place.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(&quot;GEN&quot;, yi=[0.1, 0.2], vi=[0.01, 0.02])
&gt;&gt;&gt; mf.cbind_escalc(dat, {&quot;year&quot;: [2000, 2001]}).keys()
[&#x27;yi&#x27;, &#x27;vi&#x27;, &#x27;year&#x27;]
&gt;&gt;&gt; mf.cbind_escalc(dat, extra=[1, 2]).keys()
[&#x27;yi&#x27;, &#x27;vi&#x27;, &#x27;extra&#x27;]</pre></details><h4 class="py-notes-h">Return value</h4><p>Each function returns an Escalc object (getitem_escalc can also return a single column as a vector, as in R). dollar_assign_escalc changes x in place and returns it.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="summary_escalc.html"><code>summary_escalc</code></a>: add standard errors, test statistics and confidence limits to the effect sizes</li></ul><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not an argument of cbind_escalc</em></td><td><code>x</code></td><td><code>n/a</code></td><td>an Escalc object (the result of escalc).<br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>x</code>, default <code>required</code>), <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> (<code>x</code>, default <code>required</code>), <a href="head_escalc.html"><code>head_escalc</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="args named" data-r="..."><td><code>*args</code>, <code>**named</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For getitem_escalc: j selects columns (names, 0-based integers, a boolean mask or a slice) and drop specifies whether a single selected column is returned as a vector (default True when only columns are selected and one remains, False otherwise). For cbind_escalc and rbind_escalc, the objects to combine are given positionally; cbind_escalc takes named vectors as keyword arguments (they become new columns).<br><span class="small">Python: also accepted here: <code>i</code> (Rows to keep (getitem_escalc): 0-based integers, a boolean mask (None entries are missing), a slice, a list of row names, or a function f(columns) that receives a dict of the columns and returns one of these (this replaces R&#x27;s evaluation of i inside the object, for example lambda c: c[&quot;alloc&quot;] == &quot;random&quot;). Negative-index exclusion as in R is not offered; use a mask.); <code>name</code> (dollar_assign_escalc: the name of the column to add, replace or remove.); <code>value</code> (dollar_assign_escalc: the new values (a scalar or a vector whose length divides the number of rows is recycled); None removes the column.); <code>deparse_level</code> (rbind_escalc: kept for compatibility with R&#x27;s rbind; it has no effect.); <code>list_style</code> (getitem_escalc: True mimics R&#x27;s x[j] (select columns only, never drop).)</span></td></tr><tr data-args="" data-r=""><td><code>i</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Rows to keep (getitem_escalc): 0-based integers, a boolean mask (None entries are missing), a slice, a list of row names, or a function f(columns) that receives a dict of the columns and returns one of these (this replaces R&#x27;s evaluation of i inside the object, for example lambda c: c[&quot;alloc&quot;] == &quot;random&quot;). Negative-index exclusion as in R is not offered; use a mask.<br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>i</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>j</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>j</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>drop</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>drop</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>list_style</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> getitem_escalc: True mimics R&#x27;s x[j] (select columns only, never drop).<br><span class="small">Python: taken by <a href="getitem_escalc.html"><code>getitem_escalc</code></a> (<code>list_style</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>name</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the name of the column to add, replace or remove.<br><span class="small">Python: taken by <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> (<code>name</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>value</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the new values (a scalar or a vector whose length divides the number of rows is recycled); None removes the column.<br><span class="small">Python: taken by <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> (<code>value</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>deparse_level</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> rbind_escalc: kept for compatibility with R&#x27;s rbind; it has no effect.<br><span class="small">Python: taken by <a href="rbind_escalc.html"><code>rbind_escalc</code></a> (<code>deparse_level</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>n</code><br><em>not an argument of cbind_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="head_escalc.html"><code>head_escalc</code></a> (<code>n</code>, default <code>6</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<p class="small own-example">A short example that calls <code>cbind_escalc</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import load_dataset, escalc, cbind_escalc

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

# put a new column next to the existing ones; yi and vi keep their effect size information
dat2 = cbind_escalc(dat, id=np.arange(1, 14))
print(dat2)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (29 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat2)</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi id 
1  -0.8893 0.3256  1 
2  -1.5854 0.1946  2 
3  -1.3481 0.4154  3 
4  -1.4416 0.0200  4 
5  -0.2175 0.0512  5 
6  -0.7861 0.0069  6 
7  -1.6209 0.2230  7 
8   0.0120 0.0040  8 
9  -0.4694 0.0564  9 
10 -1.3713 0.0730 10 
11 -0.3394 0.0124 11 
12  0.4459 0.5325 12 
13 -0.0173 0.0714 13 </pre></details>
```

```{raw} html
<p class="small">The example of the help page <code>methods.escalc</code>, which this function shares with other functions:</p>
```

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
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc_methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.cbind_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html"><code>methods.escalc</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.escalc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/cbind.html"><code>cbind</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.escalc.html"><code>methods.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>cbind.escalc</code>.</p>
<p>R help page: <a href="topics/methods.escalc.html"><code>methods.escalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
