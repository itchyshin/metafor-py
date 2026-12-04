---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `to.wide`

```{raw} html
<p class="rd-title">Convert Data from a Long to a Wide Format</p><p class="small">R help page <a href="to.wide.html"><code>to.wide</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/to.wide.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>to.wide</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../to_wide.html"><code>to_wide</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A data frame with rows contrasting groups against a reference group and an appropriate number of columns (depending on the number of group-level outcome variables).</p><h4 class="py-notes-h">Examples</h4><p>Restructures dat.senn2013 and dat.hasselblad1998 from long to wide format.</p></div>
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
<ul class="see-also"><li><a href="../contrmat.html"><code>contrmat</code></a>: contrast matrix for arm-based or network data</li><li><a href="../to_long.html"><code>to_long</code></a>: reshape a data set to one row per group</li></ul>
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
