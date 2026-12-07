```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `to_long`

```{raw} html
<p class="rd-title sig-summary">Convert Data from Vector to Long Format</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.to_long(</span><span class="sig-l">    measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None,</span><span class="sig-l">    x1i=None, x2i=None, t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None,</span><span class="sig-l">    sd2i=None, xi=None, mi=None, ri=None, ti=None, sdi=None, ni=None,</span><span class="sig-l">    data=None, slab=None, subset=None, add=0.5, to=&quot;none&quot;, drop00=False,</span><span class="sig-l">    vlong=False, append=True, var_names=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L875-L1111">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/to.long.html"><code>to.long</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Convert summary data from vector format to long format.

Takes summary data held in vectors (one element per study), as used by
``escalc``, and builds the corresponding long-format data set (R:
``to.long()``).

For 2x2 table data (``ai``, ``bi``, ``ci``, ``di``, or ``ai``, ``ci``,
``n1i``, ``n2i``), the long format has two rows per study: a factor
``study``, a group indicator ``group`` (coded 1 and 2) and the counts
``out1`` and ``out2`` of the two outcomes. With ``vlong=True`` there
are four rows per study: ``study``, ``group``, an outcome indicator
``outcome`` (1 and 2) and the frequency ``freq``.

Parameters
----------
measure : str
    Effect size measure matching the supplied summary data (for example
    ``&quot;OR&quot;``, ``&quot;RR&quot;`` or ``&quot;RD&quot;`` for 2x2 tables). Which specific measure
    is chosen does not matter, as long as it corresponds to the type of
    summary data given. See ``escalc`` for the data types.
ai, bi, ci, di : array_like or str, optional
    Cell frequencies of 2x2 tables (upper left, upper right, lower left,
    lower right).
n1i, n2i : array_like or str, optional
    Group sizes or row totals (first and second group/row).
x1i, x2i : array_like or str, optional
    Numbers of events in the first and second group.
t1i, t2i : array_like or str, optional
    Total person-times in the first and second group.
m1i, m2i : array_like or str, optional
    Means in the first and second group (or at the first and second time
    point).
sd1i, sd2i : array_like or str, optional
    Standard deviations in the first and second group (or time point).
xi : array_like or str, optional
    Frequencies of the event of interest.
mi : array_like or str, optional
    Frequencies of the complement of the event of interest, or group
    means.
ri : array_like or str, optional
    Raw correlation coefficients.
ti : array_like or str, optional
    Total person-times.
sdi : array_like or str, optional
    Standard deviations.
ni : array_like or str, optional
    Sample or group sizes.
data : data frame, dict or None, optional
    Data containing the variables named in the arguments above.
slab : array_like or str, optional
    Study labels.
subset : array_like, optional
    Logical vector or 1-based positions selecting the studies to keep.
add, to, drop00 :
    As in ``escalc`` (continuity correction amount, when to apply it, and
    whether to drop studies with two zero cells). Defaults 0.5, &quot;none&quot;,
    False.
vlong : bool, default False
    Whether to use a very long format (only for 2x2 or 1x2 table data).
append : bool, int, str or array_like, default True
    If True and ``data`` is given, the long-format data are appended to
    ``data`` (rows repeated as needed). A vector of 1-based column
    positions or (partial) column names selects which variables of
    ``data`` to append. False appends nothing.
var_names : sequence of str, optional
    Variable names for the long-format data (the length depends on the
    data type). If None, defaults are used.

Returns
-------
RFrame
    A data frame with ``k``, ``2 * k`` or ``4 * k`` rows (``k`` studies)
    and a number of columns that depends on the data type. Use
    ``.to_dict()`` to get the columns.

See Also
--------
to_table : Convert summary data to an array of tables.
to_wide : Convert arm-level data from long to wide format.
escalc : Compute effect sizes from the same inputs.

References
----------
Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
package. *Journal of Statistical Software*, 36(3), 1-48.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; out = mf.to_long(measure=&quot;OR&quot;, ai=[10, 12], bi=[90, 88],
...                  ci=[20, 25], di=[80, 75])
&gt;&gt;&gt; out.nrow
4
&gt;&gt;&gt; list(out.to_dict())
[&#x27;study&#x27;, &#x27;group&#x27;, &#x27;out1&#x27;, &#x27;out2&#x27;]
&gt;&gt;&gt; out[&quot;out1&quot;].tolist()
[10.0, 20.0, 12.0, 25.0]

The very long format:

&gt;&gt;&gt; out = mf.to_long(measure=&quot;OR&quot;, ai=[10, 12], bi=[90, 88],
...                  ci=[20, 25], di=[80, 75], vlong=True)
&gt;&gt;&gt; out.nrow
8
&gt;&gt;&gt; out[&quot;freq&quot;].tolist()
[10.0, 90.0, 20.0, 80.0, 12.0, 88.0, 25.0, 75.0]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A data frame (an RFrame) with either $k$, $2 \times k$, or $4 \times k$ rows and an appropriate number of columns (depending on the data type) with the data in long format. If append=True and a data frame was specified via the data argument, then the data in long format are appended to the original data frame (with rows repeated an appropriate number of times).</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to convert summary data in vector format to the corresponding long format.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

to_long(
    measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None,
    x1i=None, x2i=None, t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None,
    sd2i=None, xi=None, mi=None, ri=None, ti=None, sdi=None, ni=None,
    data=None, slab=None, subset=None, add=0.5, to="none", drop00=False,
    vlong=False, append=True, var_names=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>None</code></td><td>a character string to specify the effect size measure corresponding to the summary data supplied. See Details and the documentation of the escalc function for possible options.</td></tr><tr data-args="ai" data-r="ai"><td><code>ai</code></td><td><code>ai</code></td><td><code>None</code></td><td>vector with the 2×2 table frequencies (upper left cell). (array_like, or a column name (str) when data is given)</td></tr><tr data-args="bi" data-r="bi"><td><code>bi</code></td><td><code>bi</code></td><td><code>None</code></td><td>vector with the 2×2 table frequencies (upper right cell).</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>None</code></td><td>vector with the 2×2 table frequencies (lower left cell).</td></tr><tr data-args="di" data-r="di"><td><code>di</code></td><td><code>di</code></td><td><code>None</code></td><td>vector with the 2×2 table frequencies (lower right cell).</td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>vector with the group sizes or row totals (first group/row).</td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>vector with the group sizes or row totals (second group/row).</td></tr><tr data-args="x1i" data-r="x1i"><td><code>x1i</code></td><td><code>x1i</code></td><td><code>None</code></td><td>vector with the number of events (first group).</td></tr><tr data-args="x2i" data-r="x2i"><td><code>x2i</code></td><td><code>x2i</code></td><td><code>None</code></td><td>vector with the number of events (second group).</td></tr><tr data-args="t1i" data-r="t1i"><td><code>t1i</code></td><td><code>t1i</code></td><td><code>None</code></td><td>vector with the total person-times (first group).</td></tr><tr data-args="t2i" data-r="t2i"><td><code>t2i</code></td><td><code>t2i</code></td><td><code>None</code></td><td>vector with the total person-times (second group).</td></tr><tr data-args="m1i" data-r="m1i"><td><code>m1i</code></td><td><code>m1i</code></td><td><code>None</code></td><td>vector with the means (first group or time point).</td></tr><tr data-args="m2i" data-r="m2i"><td><code>m2i</code></td><td><code>m2i</code></td><td><code>None</code></td><td>vector with the means (second group or time point).</td></tr><tr data-args="sd1i" data-r="sd1i"><td><code>sd1i</code></td><td><code>sd1i</code></td><td><code>None</code></td><td>vector with the standard deviations (first group or time point).</td></tr><tr data-args="sd2i" data-r="sd2i"><td><code>sd2i</code></td><td><code>sd2i</code></td><td><code>None</code></td><td>vector with the standard deviations (second group or time point).</td></tr><tr data-args="xi" data-r="xi"><td><code>xi</code></td><td><code>xi</code></td><td><code>None</code></td><td>vector with the frequencies of the event of interest.</td></tr><tr data-args="mi" data-r="mi"><td><code>mi</code></td><td><code>mi</code></td><td><code>None</code></td><td>vector with the frequencies of the complement of the event of interest or the group means.</td></tr><tr data-args="ri" data-r="ri"><td><code>ri</code></td><td><code>ri</code></td><td><code>None</code></td><td>vector with the raw correlation coefficients.</td></tr><tr data-args="ti" data-r="ti"><td><code>ti</code></td><td><code>ti</code></td><td><code>None</code></td><td>vector with the total person-times.</td></tr><tr data-args="sdi" data-r="sdi"><td><code>sdi</code></td><td><code>sdi</code></td><td><code>None</code></td><td>vector with the standard deviations.</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>vector with the sample/group sizes.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the variables given to the arguments above (a pandas DataFrame, an RFrame or a dict of columns).</td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>optional vector with labels for the studies.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>optional (logical or numeric) vector to specify the subset of studies that should included in the data frame returned by the function (numeric positions are 1-based, as in R).</td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>0.5</code></td><td>see the documentation of the escalc function.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>&quot;none&quot;</code></td><td>see the documentation of the escalc function.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>False</code></td><td>see the documentation of the escalc function.</td></tr><tr data-args="vlong" data-r="vlong"><td><code>vlong</code></td><td><code>vlong</code></td><td><code>False</code></td><td>optional logical whether a very long format should be used (only relevant for 2×2 or 1×2 table data).</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>logical to specify whether the data frame specified via the data argument (if one has been specified) should be returned together with the long format data (the default is True). Can also be a character or numeric vector to specify which variables from data to append (numeric positions are 1-based).</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>None</code></td><td>optional character vector with variable names (the length depends on the data type). If unspecified, the function sets appropriate variable names by default.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The escalc function describes a wide variety of effect size measures that can be computed for a meta-analysis. The summary data used to compute those measures are typically contained in vectors, each element corresponding to a study. The to_long function takes this information and constructs a long format dataset from these data.</p><p>For example, in various fields (such as the health and medical sciences), the response variable measured is often dichotomous (binary), so that the data from a study comparing two different groups can be expressed in terms of a 2×2 table, such as:</p><p>|         | outcome 1 | outcome 2 | total |<br>
|---------|-----------|-----------|-------|<br>
| group 1 | ai | bi | n1i |<br>
| group 2 | ci | di | n2i |</p><p>where ai, bi, ci, and di denote the cell frequencies (i.e., the number of individuals falling into a particular category) and n1i and n2i the row totals (i.e., the group sizes).</p><p>The cell frequencies in $k$ such 2×2 tables can be specified via the ai, bi, ci, and di arguments (or alternatively, via the ai, ci, n1i, and n2i arguments). The function then creates the corresponding long format dataset. The measure argument should then be set equal to one of the effect size measures that can be computed based on this type of data, such as &quot;RR&quot;, &quot;OR&quot;, &quot;RD&quot; (it is not relevant which specific measure is chosen, as long as it corresponds to the specified summary data). See the documentation of the escalc function for more details on the types of data formats available.</p><p>The long format for data of this type consists of two rows per study, a factor indicating the study (default name study), a dummy variable indicating the group (default name group, coded as 1 and 2), and two variables indicating the number of individuals experiencing outcome 1 or outcome 2 (default names out1 and out2). Alternatively, if vlong=True, then the long format consists of four rows per study, a factor indicating the study (default name study), a dummy variable indicating the group (default name group, coded as 1 and 2), a dummy variable indicating the outcome (default name outcome, coded as 1 and 2), and a variable indicating the frequency of the respective outcome (default name freq).</p><p>The default variable names can be changed via the var_names argument (must be of the appropriate length, depending on the data type).</p><p>The examples below illustrate the use of this function.</p>
```

## Value

```{raw} html
<p>A data frame with either $k$, $2 \times k$, or $4 \times k$ rows and an appropriate number of columns (depending on the data type) with the data in long format. If <code>append=TRUE</code> and a data frame was specified via the <code>data</code> argument, then the data in long format are appended to the original data frame (with rows repeated an appropriate number of times).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="to_table.html"><code>to_table</code></a>: turn a data set into an array of 2x2 or similar tables</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/to.long.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import to_long
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

dat_bcg = load_dataset("dat.bcg")
### convert data to long format
print(dat_bcg)
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg))
print(dat_long.format())

### extra long format
dat = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), vlong=True)
print(dat.format())

### select variables to append
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), append=["author", "year"])
print(dat_long.format())
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), append=[2, 3])
print(dat_long.format())

### convert data to long format
dat_hart = load_dataset("dat.hart1999")
dat_long = to_long(measure="IRR", x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=_cols(dat_hart),
                   var_names=["id", "group", "events", "ptime"])
print(dat_long.format())

### convert data to long format
dat_normand = load_dataset("dat.normand1999")
dat_long = to_long(measure="MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                   data=_cols(dat_normand), var_names=["id", "group", "mean", "sd", "n"])
print(dat_long.format())
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (275 lines, click to show)</summary><pre class="out">    trial                author  year  ...   cneg  ablat       alloc
0       1               Aronson  1948  ...    128     44      random
1       2      Ferguson &amp; Simes  1949  ...    274     55      random
2       3       Rosenthal et al  1960  ...    209     42      random
3       4     Hart &amp; Sutherland  1977  ...  12619     52      random
4       5  Frimodt-Moller et al  1973  ...   5761     13   alternate
5       6       Stein &amp; Aronson  1953  ...   1079     44   alternate
6       7      Vandiviere et al  1973  ...    619     19      random
7       8            TPT Madras  1980  ...  87892     13      random
8       9      Coetzee &amp; Berjak  1968  ...   7232     27      random
9      10       Rosenthal et al  1961  ...   1600     42  systematic
10     11        Comstock et al  1974  ...  27197     18  systematic
11     12    Comstock &amp; Webster  1969  ...   2338     33  systematic
12     13        Comstock et al  1976  ...  17825     33  systematic

[13 rows x 9 columns]
   trial               author year tpos  tneg cpos  cneg ablat      alloc study
1      1              Aronson 1948    4   119   11   128    44     random     1
2      1              Aronson 1948    4   119   11   128    44     random     1
3      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
4      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
5      3      Rosenthal et al 1960    3   228   11   209    42     random     3
6      3      Rosenthal et al 1960    3   228   11   209    42     random     3
7      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
8      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
9      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
10     5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
11     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
12     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
13     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
14     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
15     8           TPT Madras 1980  505 87886  499 87892    13     random     8
16     8           TPT Madras 1980  505 87886  499 87892    13     random     8
17     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
18     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
19    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
20    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
21    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
22    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
23    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
24    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
25    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
26    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
   group out1  out2
1      1    4   119
2      2   11   128
3      1    6   300
4      2   29   274
5      1    3   228
6      2   11   209
7      1   62 13536
8      2  248 12619
9      1   33  5036
10     2   47  5761
11     1  180  1361
12     2  372  1079
13     1    8  2537
14     2   10   619
15     1  505 87886
16     2  499 87892
17     1   29  7470
18     2   45  7232
19     1   17  1699
20     2   65  1600
21     1  186 50448
22     2  141 27197
23     1    5  2493
24     2    3  2338
25     1   27 16886
26     2   29 17825
   trial               author year tpos  tneg cpos  cneg ablat      alloc study
1      1              Aronson 1948    4   119   11   128    44     random     1
2      1              Aronson 1948    4   119   11   128    44     random     1
3      1              Aronson 1948    4   119   11   128    44     random     1
4      1              Aronson 1948    4   119   11   128    44     random     1
5      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
6      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
7      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
8      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random     2
9      3      Rosenthal et al 1960    3   228   11   209    42     random     3
10     3      Rosenthal et al 1960    3   228   11   209    42     random     3
11     3      Rosenthal et al 1960    3   228   11   209    42     random     3
12     3      Rosenthal et al 1960    3   228   11   209    42     random     3
13     4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
14     4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
15     4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
16     4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random     4
17     5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
18     5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
19     5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
20     5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate     5
21     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
22     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
23     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
24     6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate     6
25     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
26     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
27     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
28     7     Vandiviere et al 1973    8  2537   10   619    19     random     7
29     8           TPT Madras 1980  505 87886  499 87892    13     random     8
30     8           TPT Madras 1980  505 87886  499 87892    13     random     8
31     8           TPT Madras 1980  505 87886  499 87892    13     random     8
32     8           TPT Madras 1980  505 87886  499 87892    13     random     8
33     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
34     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
35     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
36     9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random     9
37    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
38    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
39    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
40    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic    10
41    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
42    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
43    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
44    11       Comstock et al 1974  186 50448  141 27197    18 systematic    11
45    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
46    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
47    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
48    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic    12
49    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
50    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
51    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
52    13       Comstock et al 1976   27 16886   29 17825    33 systematic    13
   group outcome  freq
1      1       1     4
2      1       2   119
3      2       1    11
4      2       2   128
5      1       1     6
6      1       2   300
7      2       1    29
8      2       2   274
9      1       1     3
10     1       2   228
11     2       1    11
12     2       2   209
13     1       1    62
14     1       2 13536
15     2       1   248
16     2       2 12619
17     1       1    33
18     1       2  5036
19     2       1    47
20     2       2  5761
21     1       1   180
22     1       2  1361
23     2       1   372
24     2       2  1079
25     1       1     8
26     1       2  2537
27     2       1    10
28     2       2   619
29     1       1   505
30     1       2 87886
31     2       1   499
32     2       2 87892
33     1       1    29
34     1       2  7470
35     2       1    45
36     2       2  7232
37     1       1    17
38     1       2  1699
39     2       1    65
40     2       2  1600
41     1       1   186
42     1       2 50448
43     2       1   141
44     2       2 27197
45     1       1     5
46     1       2  2493
47     2       1     3
48     2       2  2338
49     1       1    27
50     1       2 16886
51     2       1    29
52     2       2 17825
                 author year study group out1  out2
1               Aronson 1948     1     1    4   119
2               Aronson 1948     1     2   11   128
3      Ferguson &amp; Simes 1949     2     1    6   300
4      Ferguson &amp; Simes 1949     2     2   29   274
5       Rosenthal et al 1960     3     1    3   228
6       Rosenthal et al 1960     3     2   11   209
7     Hart &amp; Sutherland 1977     4     1   62 13536
8     Hart &amp; Sutherland 1977     4     2  248 12619
9  Frimodt-Moller et al 1973     5     1   33  5036
10 Frimodt-Moller et al 1973     5     2   47  5761
11      Stein &amp; Aronson 1953     6     1  180  1361
12      Stein &amp; Aronson 1953     6     2  372  1079
13     Vandiviere et al 1973     7     1    8  2537
14     Vandiviere et al 1973     7     2   10   619
15           TPT Madras 1980     8     1  505 87886
16           TPT Madras 1980     8     2  499 87892
17     Coetzee &amp; Berjak 1968     9     1   29  7470
18     Coetzee &amp; Berjak 1968     9     2   45  7232
19      Rosenthal et al 1961    10     1   17  1699
20      Rosenthal et al 1961    10     2   65  1600
21       Comstock et al 1974    11     1  186 50448
22       Comstock et al 1974    11     2  141 27197
23   Comstock &amp; Webster 1969    12     1    5  2493
24   Comstock &amp; Webster 1969    12     2    3  2338
25       Comstock et al 1976    13     1   27 16886
26       Comstock et al 1976    13     2   29 17825
                 author year study group out1  out2
1               Aronson 1948     1     1    4   119
2               Aronson 1948     1     2   11   128
3      Ferguson &amp; Simes 1949     2     1    6   300
4      Ferguson &amp; Simes 1949     2     2   29   274
5       Rosenthal et al 1960     3     1    3   228
6       Rosenthal et al 1960     3     2   11   209
7     Hart &amp; Sutherland 1977     4     1   62 13536
8     Hart &amp; Sutherland 1977     4     2  248 12619
9  Frimodt-Moller et al 1973     5     1   33  5036
10 Frimodt-Moller et al 1973     5     2   47  5761
11      Stein &amp; Aronson 1953     6     1  180  1361
12      Stein &amp; Aronson 1953     6     2  372  1079
13     Vandiviere et al 1973     7     1    8  2537
14     Vandiviere et al 1973     7     2   10   619
15           TPT Madras 1980     8     1  505 87886
16           TPT Madras 1980     8     2  499 87892
17     Coetzee &amp; Berjak 1968     9     1   29  7470
18     Coetzee &amp; Berjak 1968     9     2   45  7232
19      Rosenthal et al 1961    10     1   17  1699
20      Rosenthal et al 1961    10     2   65  1600
21       Comstock et al 1974    11     1  186 50448
22       Comstock et al 1974    11     2  141 27197
23   Comstock &amp; Webster 1969    12     1    5  2493
24   Comstock &amp; Webster 1969    12     2    3  2338
25       Comstock et al 1976    13     1   27 16886
26       Comstock et al 1976    13     2   29 17825
   trial  study year x1i n1i t1i x2i n2i t2i compgrp  prevtype   trinr id group
1      1 AFASAK 1989   9 335 413  19 336 398 placebo   primary 2.8-4.2  1     1
2      1 AFASAK 1989   9 335 413  19 336 398 placebo   primary 2.8-4.2  1     2
3      2   SPAF 1991   8 210 263  19 211 245 placebo   primary 2.0-4.5  2     1
4      2   SPAF 1991   8 210 263  19 211 245 placebo   primary 2.0-4.5  2     2
5      3 BAATAF 1990   3 212 487  13 208 435 control   primary 1.5-2.7  3     1
6      3 BAATAF 1990   3 212 487  13 208 435 control   primary 1.5-2.7  3     2
7      4   CAFA 1991   6 187 237   9 191 241 placebo   primary 2.0-3.0  4     1
8      4   CAFA 1991   6 187 237   9 191 241 placebo   primary 2.0-3.0  4     2
9      5 SPINAF 1992   7 281 489  23 290 483 placebo   primary 1.4-2.8  5     1
10     5 SPINAF 1992   7 281 489  23 290 483 placebo   primary 1.4-2.8  5     2
11     6   EAFT 1993  20 225 507  50 214 405 placebo secondary 2.5-4.0  6     1
12     6   EAFT 1993  20 225 507  50 214 405 placebo secondary 2.5-4.0  6     2
   events ptime
1       9   413
2      19   398
3       8   263
4      19   245
5       3   487
6      13   435
7       6   237
8       9   241
9       7   489
10     23   483
11     20   507
12     50   405
   study             source n1i m1i sd1i n2i m2i sd2i id group mean sd   n
1      1          Edinburgh 155  55   47 156  75   64  1     1   55 47 155
2      1          Edinburgh 155  55   47 156  75   64  1     2   75 64 156
3      2     Orpington-Mild  31  27    7  32  29    4  2     1   27  7  31
4      2     Orpington-Mild  31  27    7  32  29    4  2     2   29  4  32
5      3 Orpington-Moderate  75  64   17  71 119   29  3     1   64 17  75
6      3 Orpington-Moderate  75  64   17  71 119   29  3     2  119 29  71
7      4   Orpington-Severe  18  66   20  18 137   48  4     1   66 20  18
8      4   Orpington-Severe  18  66   20  18 137   48  4     2  137 48  18
9      5      Montreal-Home   8  14    8  13  18   11  5     1   14  8   8
10     5      Montreal-Home   8  14    8  13  18   11  5     2   18 11  13
11     6  Montreal-Transfer  57  19    7  52  18    4  6     1   19  7  57
12     6  Montreal-Transfer  57  19    7  52  18    4  6     2   18  4  52
13     7          Newcastle  34  52   45  33  41   34  7     1   52 45  34
14     7          Newcastle  34  52   45  33  41   34  7     2   41 34  33
15     8               Umea 110  21   16 183  31   27  8     1   21 16 110
16     8               Umea 110  21   16 183  31   27  8     2   31 27 183
17     9            Uppsala  60  30   27  52  23   20  9     1   30 27  60
18     9            Uppsala  60  30   27  52  23   20  9     2   23 20  52</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/to.long.html#examples">the examples of the R help page <code>to.long</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>to_long</dd>
<dt>R reference cases</dt><dd>499</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>499 of the 499 R cases matched, 0 did not; 62 of the 499 are R errors, which Python also raised with the same text in 62; largest relative gap among passing value cases 2.1e-16 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape_long">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.to_long(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/to.long.html"><code>to.long</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/to.long.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/to_long.html"><code>to_long</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/to.long.html"><code>to.long</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/to.long.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>to.long</code>.</p>
<p>R help page: <a href="topics/to.long.html"><code>to.long</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
