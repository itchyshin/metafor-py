---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `methods.escalc`

```{raw} html
<p class="rd-title">Methods for &#x27;escalc&#x27; Objects</p><p class="small">R help page <a href="methods.escalc.html"><code>methods.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>[.escalc</code>, <code>$&lt;-.escalc</code>, <code>cbind.escalc</code>, <code>rbind.escalc</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../getitem_escalc.html"><code>getitem_escalc</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../cbind_escalc.html"><code>cbind_escalc</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../rbind_escalc.html"><code>rbind_escalc</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../head_escalc.html"><code>head_escalc</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../cbind.html"><code>cbind</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../rbind.html"><code>rbind</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>Each function returns an Escalc object (getitem_escalc can also return a single column as a vector, as in R). dollar_assign_escalc changes x in place and returns it.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="../summary_escalc.html"><code>summary_escalc</code></a>: add standard errors, test statistics and confidence limits to the effect sizes</li></ul><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an Escalc object (the result of escalc).</td></tr><tr data-args="args named kw" data-r="..."><td><code>*args</code>, <code>**named</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For getitem_escalc: j selects columns (names, 0-based integers, a boolean mask or a slice) and drop specifies whether a single selected column is returned as a vector (default True when only columns are selected and one remains, False otherwise). For cbind_escalc and rbind_escalc, the objects to combine are given positionally; cbind_escalc takes named vectors as keyword arguments (they become new columns).</td></tr><tr data-args="i" data-r=""><td><code>i</code></td><td><em>not in R</em></td><td><code>unset</code></td><td><strong>Python only.</strong> Rows to keep (getitem_escalc): 0-based integers, a boolean mask (None entries are missing), a slice, a list of row names, or a function f(columns) that receives a dict of the columns and returns one of these (this replaces R&#x27;s evaluation of i inside the object, for example lambda c: c[&quot;alloc&quot;] == &quot;random&quot;). Negative-index exclusion as in R is not offered; use a mask.</td></tr><tr data-args="j" data-r=""><td><code>j</code></td><td><em>not in R</em></td><td><code>unset</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="drop" data-r=""><td><code>drop</code></td><td><em>not in R</em></td><td><code>unset</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="list_style" data-r=""><td><code>list_style</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> getitem_escalc: True mimics R&#x27;s x[j] (select columns only, never drop).</td></tr><tr data-args="name" data-r=""><td><code>name</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the name of the column to add, replace or remove.</td></tr><tr data-args="value" data-r=""><td><code>value</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> dollar_assign_escalc: the new values (a scalar or a vector whose length divides the number of rows is recycled); None removes the column.</td></tr><tr data-args="deparse_level" data-r=""><td><code>deparse_level</code></td><td><em>not in R</em></td><td><code>1</code></td><td><strong>Python only.</strong> rbind_escalc: kept for compatibility with R&#x27;s rbind; it has no effect. <span class="small">Not available in cbind_escalc, where any keyword argument becomes a new column.</span></td></tr><tr data-args="n" data-r=""><td><code>n</code></td><td><em>not in R</em></td><td><code>6</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html#examples">the examples of the R help page <code>methods.escalc</code></a>.</p>
```
