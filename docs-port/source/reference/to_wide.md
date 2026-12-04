```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `to_wide`

```{raw} html
<p class="rd-title sig-summary">Convert Data from a Long to a Wide Format</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.to_wide(</span><span class="sig-l">    data=None, study=None, grp=None, ref=None, grpvars=None,</span><span class="sig-l">    postfix=(&#x27;.1&#x27;, &#x27;.2&#x27;), addid=True, addcomp=True, adddesign=True, minlen=2,</span><span class="sig-l">    var_names=(&#x27;id&#x27;, &#x27;comp&#x27;, &#x27;design&#x27;)</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L1331-L1582">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/to.wide.html"><code>to.wide</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Convert data from long format to wide format.

Restructures arm-level (long format) data, with one row per study group
(for example treatment arm), to a wide format in which each group of a
study is contrasted against a reference group (R: ``to.wide()``).

A two-group study gives one row (first group against the second, the
reference). A study with more than two groups gives several rows, with
the reference group repeated as often as needed. If a study does not
contain the reference group, another group of that study is used: the
last level (of the factor ``grp``) that occurs in the study. The names of
the group-level variables get the strings in ``postfix`` appended for the
first and second group.

Parameters
----------
data : data frame or dict
    Data in long format.
study : str or int
    Name (partial matching is allowed) or 1-based position of the study
    variable.
grp : str or int
    Name (partial matching is allowed) or 1-based position of the group
    variable.
ref : str, optional
    Reference group (must be one of the groups in ``grp``). If None, the
    most frequently occurring group is used.
grpvars : sequence of str or int
    Names or 1-based positions of the group-level variables. The other
    variables are treated as study-level variables.
postfix : sequence of str, default (&quot;.1&quot;, &quot;.2&quot;)
    Two strings appended to the names of the group-level variables for
    the first and second group.
addid : bool, default True
    Whether to add a row id variable.
addcomp : bool, default True
    Whether to add a comparison id variable (which two groups are
    compared).
adddesign : bool, default True
    Whether to add a design id variable (which groups the study
    included).
minlen : int, default 2
    Minimum length of the shortened group names used in the comparison
    and design variables (they may be longer to stay unique).
var_names : sequence of str, default (&quot;id&quot;, &quot;comp&quot;, &quot;design&quot;)
    Names of the id, comparison and design variables.

Returns
-------
RFrame
    A data frame with rows contrasting groups against a reference group
    and columns for the study-level variables, the two sets of
    group-level variables and the requested id variables. Studies with
    a single group get missing values in the second set of columns.

See Also
--------
to_long : Convert summary data to long format.

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = {&quot;study&quot;: [1, 1, 2, 2, 2],
...        &quot;trt&quot;: [&quot;A&quot;, &quot;B&quot;, &quot;A&quot;, &quot;B&quot;, &quot;C&quot;],
...        &quot;n&quot;: [20, 22, 30, 31, 29],
...        &quot;mean&quot;: [1.0, 1.5, 2.0, 2.2, 2.9]}
&gt;&gt;&gt; out = mf.to_wide(dat, study=&quot;study&quot;, grp=&quot;trt&quot;,
...                  grpvars=[&quot;n&quot;, &quot;mean&quot;])
&gt;&gt;&gt; out.nrow
3
&gt;&gt;&gt; list(out.to_dict())  # doctest: +NORMALIZE_WHITESPACE
[&#x27;study&#x27;, &#x27;trt.1&#x27;, &#x27;n.1&#x27;, &#x27;mean.1&#x27;, &#x27;trt.2&#x27;, &#x27;n.2&#x27;, &#x27;mean.2&#x27;, &#x27;id&#x27;,
 &#x27;comp&#x27;, &#x27;design&#x27;]
&gt;&gt;&gt; out[&quot;comp&quot;].tolist()
[&#x27;B-A&#x27;, &#x27;B-A&#x27;, &#x27;C-A&#x27;]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A data frame with rows contrasting groups against a reference group and an appropriate number of columns (depending on the number of group-level outcome variables).</p><h4 class="py-notes-h">Examples</h4><p>Restructures dat.senn2013 and dat.hasselblad1998 from long to wide format.</p></div>
```

## Description

```{raw} html
<p>Function to convert data given in long format to a wide format.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

to_wide(
    data=None, study=None, grp=None, ref=None, grpvars=None,
    postfix=('.1', '.2'), addid=True, addcomp=True, adddesign=True, minlen=2,
    var_names=('id', 'comp', 'design')
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>a data frame in long format (an RDataFrame, a pandas DataFrame or a dict of columns).<br><span class="small">Python: Required.</span></td></tr><tr data-args="study" data-r="study"><td><code>study</code></td><td><code>study</code></td><td><code>None</code></td><td>either the name (given as a character string) or the position (given as a single number, counting from 1) of the study variable in the data frame.</td></tr><tr data-args="grp" data-r="grp"><td><code>grp</code></td><td><code>grp</code></td><td><code>None</code></td><td>either the name (given as a character string) or the position (given as a single number, counting from 1) of the group variable in the data frame.</td></tr><tr data-args="ref" data-r="ref"><td><code>ref</code></td><td><code>ref</code></td><td><code>None</code></td><td>optional character string to specify the reference group (must be one of the groups in the group variable). If not given, the most frequently occurring group is used as the reference group.</td></tr><tr data-args="grpvars" data-r="grpvars"><td><code>grpvars</code></td><td><code>grpvars</code></td><td><code>None</code></td><td>either the names (given as a character vector) or the positions (given as a numeric vector, counting from 1) of the group-level variables.</td></tr><tr data-args="postfix" data-r="postfix"><td><code>postfix</code></td><td><code>postfix</code></td><td><code>(&#x27;.1&#x27;, &#x27;.2&#x27;)</code></td><td>a character vector of length 2 giving the affix that is placed after the names of the group-level variables for the first and second group.</td></tr><tr data-args="addid" data-r="addid"><td><code>addid</code></td><td><code>addid</code></td><td><code>True</code></td><td>logical to specify whether a row id variable should be added to the data frame.</td></tr><tr data-args="addcomp" data-r="addcomp"><td><code>addcomp</code></td><td><code>addcomp</code></td><td><code>True</code></td><td>logical to specify whether a comparison id variable should be added to the data frame.</td></tr><tr data-args="adddesign" data-r="adddesign"><td><code>adddesign</code></td><td><code>adddesign</code></td><td><code>True</code></td><td>logical to specify whether a design id variable should be added to the data frame.</td></tr><tr data-args="minlen" data-r="minlen"><td><code>minlen</code></td><td><code>minlen</code></td><td><code>2</code></td><td>integer to specify the minimum length of the shortened group names for the comparison and design id variables.</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>(&#x27;id&#x27;, &#x27;comp&#x27;, &#x27;design&#x27;)</code></td><td>character vector with three elements to specify the name of the id, comparison, and design variables.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>A meta-analytic dataset may be structured in a &#x27;long&#x27; format, where each row in the dataset corresponds to a particular study group (e.g., treatment arm). Using this function, such a dataset can be restructured into a &#x27;wide&#x27; format, where each group within a study is contrasted against a particular reference group.</p><p>The study and grp arguments are used to specify the study and group variables in the dataset (either as character strings or as numbers indicating the column positions of these variables in the dataset). Optional argument ref is used to specify the reference group (this must be one of the groups in the grp variable). Argument grpvars is used to specify (either as a character vector or by giving the column positions) those variables in the dataset that correspond to group-level outcomes (the remaining variables are treated as study-level outcomes).</p><p>The dataset is restructured so that a two-group study will yield a single row in the restructured dataset, contrasting the first group against the second/reference group. For studies with more than two groups (often called &#x27;multiarm&#x27; or &#x27;multitreatment&#x27; studies in the medical literature), the reference group is repeated as many times as needed (so a three-group study would yield two rows in the restructured dataset, contrasting two groups against a common reference group).</p><p>If a study does not include the reference group, then another group from the study will be used as the reference group. This group is chosen based on the factor levels of the grp variable (i.e., the last level that occurs in the study becomes the reference group).</p><p>To distinguish the names of the group-level outcome variables for the first and second group in the restructured dataset, the strings given for the postfix argument are placed after the respective variable names.</p><p>If requested, row id, comparison id, and design id variables are added to the restructured dataset. The row id is simply a unique number for each row in the dataset. The comparison id variable indicates which two groups have been compared against each other. The design id variable indicates which groups were included in a particular study. The group names are shortened for the comparison and design variables (to at least minlen; the actual length might be longer to ensure uniqueness of the group names).</p>
```

## Value

```{raw} html
<p>A data frame with rows contrasting groups against a reference group and an appropriate number of columns (depending on the number of group-level outcome variables).</p>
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
<ul class="see-also"><li><a href="contrmat.html"><code>contrmat</code></a>: contrast matrix for arm-based or network data</li><li><a href="to_long.html"><code>to_long</code></a>: reshape a data set to one row per group</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/to.wide.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import to_wide
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### data in long format
dat = load_dataset("dat.senn2013")
cols = list(dat.keys())
dat = {cols[i - 1]: dat[cols[i - 1]] for i in (1, 4, 3, 2, 5, 6)}      # R: dat[c(1,4,3,2,5,6)]
print(dat)

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="treatment", ref="placebo", grpvars=[4, 5, 6])
print(dat.format())

### data in long format
dat = load_dataset("dat.hasselblad1998")
print(dat)

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="trt", ref="no_contact", grpvars=[6, 7])
print(dat.format())
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim

{'study': 0          De Fronzo (1995)
1          De Fronzo (1995)
2              Lewin (2007)
3              Lewin (2007)
4             Willms (1999)
5             Willms (1999)
6             Willms (1999)
7           Davidson (2007)
8           Davidson (2007)
9      Wolffenbuttel (1999)
10     Wolffenbuttel (1999)
11            Kipnes (2001)
12            Kipnes (2001)
13           Kerenyi (2004)
14           Kerenyi (2004)
15          Hanefeld (2004)
16          Hanefeld (2004)
17            Derosa (2004)
18            Derosa (2004)
19             Baksi (2004)
20             Baksi (2004)
21        Rosenstock (2008)
22        Rosenstock (2008)
23               Zhu (2003)
24               Zhu (2003)
25              Yang (2003)
26              Yang (2003)
27    Vongthavaravat (2002)
28    Vongthavaravat (2002)
29             Oyama (2008)
30             Oyama (2008)
31             Costa (1997)
32             Costa (1997)
33         Hermansen (2007)
34         Hermansen (2007)
35            Garber (2008)
36            Garber (2008)
37              Alex (1998)
38              Alex (1998)
39          Johnston (1994)
40          Johnston (1994)
41         Johnston (1998a)
42         Johnston (1998a)
43               Kim (2007)
44               Kim (2007)
45         Johnston (1998b)
46         Johnston (1998b)
47    Gonzalez-Ortiz (2004)
48    Gonzalez-Ortiz (2004)
49            Stucci (1996)
50            Stucci (1996)
51            Moulin (2006)
52            Moulin (2006)
Name: study, dtype: str, 'comment': 0     change
1     change
2     change
3     change
4     change
5     change
6     change
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/to.wide.html#examples">the examples of the R help page <code>to.wide</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>to_wide</dd>
<dt>R reference cases</dt><dd>89</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>89 of the 89 R cases matched, 0 did not; 20 of the 89 are R errors, which Python also raised with the same text in 20 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape_wide">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.to_wide(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/to.wide.html"><code>to.wide</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/to.wide.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/to_wide.html"><code>to_wide</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/to.wide.html"><code>to.wide</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/to.wide.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>to.wide</code>.</p>
<p>R help page: <a href="topics/to.wide.html"><code>to.wide</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
