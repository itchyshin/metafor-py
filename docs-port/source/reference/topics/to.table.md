---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `to.table`

```{raw} html
<p class="rd-title">Convert Data from Vector to Table Format</p><p class="small">R help page <a href="to.table.html"><code>to.table</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/to.table.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>to.table</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../to_table.html"><code>to_table</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An RArray of shape (nrow, ncol, k): $k$ tables, each with 1 or 2 rows and an appropriate number of columns, with the dimension names (rows, columns, study labels) in its dimnames attribute.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to convert summary data in vector format to the corresponding table format.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

to_table(
    measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None,
    x1i=None, x2i=None, t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None,
    sd2i=None, xi=None, mi=None, ri=None, ti=None, sdi=None, ni=None,
    data=None, slab=None, subset=None, add=0.5, to="none", drop00=False,
    rows=None, cols=None, **kwargs
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>None</code></td><td>String to specify the effect size measure corresponding to the summary data given. See Details and escalc for the options.</td></tr><tr data-args="ai" data-r="ai"><td><code>ai</code></td><td><code>ai</code></td><td><code>None</code></td><td>Vector with the 2x2 table frequencies (upper left cell) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="bi" data-r="bi"><td><code>bi</code></td><td><code>bi</code></td><td><code>None</code></td><td>Vector with the 2x2 table frequencies (upper right cell) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>None</code></td><td>Vector with the 2x2 table frequencies (lower left cell) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="di" data-r="di"><td><code>di</code></td><td><code>di</code></td><td><code>None</code></td><td>Vector with the 2x2 table frequencies (lower right cell) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>Vector with the group sizes or row totals (first group/row) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>Vector with the group sizes or row totals (second group/row) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="x1i" data-r="x1i"><td><code>x1i</code></td><td><code>x1i</code></td><td><code>None</code></td><td>Vector with the number of events (first group) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="x2i" data-r="x2i"><td><code>x2i</code></td><td><code>x2i</code></td><td><code>None</code></td><td>Vector with the number of events (second group) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="t1i" data-r="t1i"><td><code>t1i</code></td><td><code>t1i</code></td><td><code>None</code></td><td>Vector with the total person-times (first group) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="t2i" data-r="t2i"><td><code>t2i</code></td><td><code>t2i</code></td><td><code>None</code></td><td>Vector with the total person-times (second group) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="m1i" data-r="m1i"><td><code>m1i</code></td><td><code>m1i</code></td><td><code>None</code></td><td>Vector with the means (first group or time point) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="m2i" data-r="m2i"><td><code>m2i</code></td><td><code>m2i</code></td><td><code>None</code></td><td>Vector with the means (second group or time point) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="sd1i" data-r="sd1i"><td><code>sd1i</code></td><td><code>sd1i</code></td><td><code>None</code></td><td>Vector with the standard deviations (first group or time point) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="sd2i" data-r="sd2i"><td><code>sd2i</code></td><td><code>sd2i</code></td><td><code>None</code></td><td>Vector with the standard deviations (second group or time point) (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="xi" data-r="xi"><td><code>xi</code></td><td><code>xi</code></td><td><code>None</code></td><td>Vector with the frequencies of the event of interest (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="mi" data-r="mi"><td><code>mi</code></td><td><code>mi</code></td><td><code>None</code></td><td>Vector with the frequencies of the complement of the event of interest or the group means (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="ri" data-r="ri"><td><code>ri</code></td><td><code>ri</code></td><td><code>None</code></td><td>Vector with the raw correlation coefficients (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="ti" data-r="ti"><td><code>ti</code></td><td><code>ti</code></td><td><code>None</code></td><td>Vector with the total person-times (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="sdi" data-r="sdi"><td><code>sdi</code></td><td><code>sdi</code></td><td><code>None</code></td><td>Vector with the standard deviations (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>Vector with the sample/group sizes (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>Optional data frame containing the variables given to the arguments above.</td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>Optional vector with labels for the studies.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>Optional (logical or 1-based numeric) vector to specify the subset of studies that should be included in the returned array.</td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>0.5</code></td><td>See escalc.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>&quot;none&quot;</code></td><td>See escalc.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>False</code></td><td>See escalc.</td></tr><tr data-args="rows" data-r="rows"><td><code>rows</code></td><td><code>rows</code></td><td><code>None</code></td><td>Optional vector with row/group names.</td></tr><tr data-args="cols" data-r="cols"><td><code>cols</code></td><td><code>cols</code></td><td><code>None</code></td><td>Optional vector with column/outcome names.</td></tr><tr data-args="kwargs" data-r=""><td><code>**kwargs</code></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Collects further keyword arguments.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>escalc describes a wide variety of effect size measures that can be computed for a meta-analysis. The summary data used to compute them are usually held in vectors, each element corresponding to a study. to_table takes this information and builds an array of $k$ tables from these data.</p><p>For example, in various fields (such as the health and medical sciences), the response variable is often dichotomous (binary), so the data from a study comparing two groups can be expressed as a 2x2 table: rows group 1 and group 2; columns outcome 1, outcome 2 and total; group 1 has cells ai, bi and total n1i, group 2 has cells ci, di and total n2i. Here ai, bi, ci and di are the cell frequencies (the number of individuals falling into a category) and n1i and n2i the row totals (the group sizes).</p><p>The cell frequencies of $k$ such 2x2 tables can be given via ai, bi, ci and di (or via ai, ci, n1i and n2i). The function then creates the corresponding $2 \times 2 \times k$ array of tables. measure should be set to one of the effect size measures that can be computed from this type of data, such as &quot;RR&quot;, &quot;OR&quot; or &quot;RD&quot; (which one does not matter, as long as it fits the summary data). See escalc for the data formats available.</p><p>The examples illustrate the use of this function.</p>
```

## Value

```{raw} html
<p>An array with $k$ elements each consisting of either 1 or 2 rows and an appropriate number of columns.</p>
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
<ul class="see-also"><li><a href="../escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="../to_long.html"><code>to_long</code></a>: reshape a data set to one row per group</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/to.table.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import to_table
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### create tables
dat_bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(dat_bcg["author"], dat_bcg["year"])]
dat = to_table(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), slab=slab,
               rows=["Vaccinated", "Not Vaccinated"], cols=["TB+", "TB-"])
print(dat)

### create tables
dat_hart = load_dataset("dat.hart1999")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(dat_hart["study"], dat_hart["year"])]
dat = to_table(measure="IRR", x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=_cols(dat_hart), slab=slab,
               rows=["Warfarin Group", "Placebo/Control Group"])
print(dat)

### create tables
dat_normand = load_dataset("dat.normand1999")
dat = to_table(measure="MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
               data=_cols(dat_normand), slab=dat_normand["source"], rows=["Specialized Care", "Routine Care"])
print(dat)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (25 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">[[[4.0000e+00 6.0000e+00 3.0000e+00 6.2000e+01 3.3000e+01 1.8000e+02
   8.0000e+00 5.0500e+02 2.9000e+01 1.7000e+01 1.8600e+02 5.0000e+00
   2.7000e+01]
  [1.1900e+02 3.0000e+02 2.2800e+02 1.3536e+04 5.0360e+03 1.3610e+03
   2.5370e+03 8.7886e+04 7.4700e+03 1.6990e+03 5.0448e+04 2.4930e+03
   1.6886e+04]]

 [[1.1000e+01 2.9000e+01 1.1000e+01 2.4800e+02 4.7000e+01 3.7200e+02
   1.0000e+01 4.9900e+02 4.5000e+01 6.5000e+01 1.4100e+02 3.0000e+00
   2.9000e+01]
  [1.2800e+02 2.7400e+02 2.0900e+02 1.2619e+04 5.7610e+03 1.0790e+03
   6.1900e+02 8.7892e+04 7.2320e+03 1.6000e+03 2.7197e+04 2.3380e+03
   1.7825e+04]]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">[[[  9.   8.   3.   6.   7.  20.]
  [413. 263. 487. 237. 489. 507.]]

 [[ 19.  19.  13.   9.  23.  50.]
  [398. 245. 435. 241. 483. 405.]]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">[[[ 55.  27.  64.  66.  14.  19.  52.  21.  30.]
  [ 47.   7.  17.  20.   8.   7.  45.  16.  27.]
  [155.  31.  75.  18.   8.  57.  34. 110.  60.]]

 [[ 75.  29. 119. 137.  18.  18.  41.  31.  23.]
  [ 64.   4.  29.  48.  11.   4.  34.  27.  20.]
  [156.  32.  71.  18.  13.  52.  33. 183.  52.]]]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/to.table.html#examples">the examples of the R help page <code>to.table</code></a>.</p>
```
