```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `to_wide`

```{raw} html
<p class="rd-title sig-summary">Convert Data from a Long to a Wide Format</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.to_wide(</span><span class="sig-l">    data=None, study=None, grp=None, ref=None, grpvars=None,</span><span class="sig-l">    postfix=(&#x27;.1&#x27;, &#x27;.2&#x27;), addid=True, addcomp=True, adddesign=True, minlen=2,</span><span class="sig-l">    var_names=(&#x27;id&#x27;, &#x27;comp&#x27;, &#x27;design&#x27;)</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L1387-L1638">Source on GitHub</a></p></div>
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
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (480 lines, click to show)</summary><pre class="out">{&#x27;study&#x27;: 0          De Fronzo (1995)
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
Name: study, dtype: str, &#x27;comment&#x27;: 0     change
1     change
2     change
3     change
4     change
5     change
6     change
7     change
8     change
9     change
10    change
11    change
12    change
13    change
14    change
15       raw
16       raw
17       raw
18       raw
19    change
20    change
21    change
22    change
23    change
24    change
25    change
26    change
27    change
28    change
29    change
30    change
31    change
32    change
33    change
34    change
35    change
36    change
37    change
38    change
39    change
40    change
41    change
42    change
43    change
44    change
45    change
46    change
47    change
48    change
49       raw
50       raw
51    change
52    change
Name: comment, dtype: str, &#x27;treatment&#x27;: 0         metformin
1           placebo
2         metformin
3           placebo
4         metformin
5          acarbose
6           placebo
7     rosiglitazone
8           placebo
9     rosiglitazone
10          placebo
11     pioglitazone
12          placebo
13    rosiglitazone
14          placebo
15     pioglitazone
16        metformin
17     pioglitazone
18    rosiglitazone
19    rosiglitazone
20          placebo
21    rosiglitazone
22          placebo
23    rosiglitazone
24          placebo
25    rosiglitazone
26        metformin
27    rosiglitazone
28     sulfonylurea
29         acarbose
30     sulfonylurea
31         acarbose
32          placebo
33      sitagliptin
34          placebo
35     vildagliptin
36          placebo
37        metformin
38     sulfonylurea
39         miglitol
40          placebo
41         miglitol
42          placebo
43    rosiglitazone
44        metformin
45         miglitol
46          placebo
47        metformin
48          placebo
49       benfluorex
50          placebo
51       benfluorex
52          placebo
Name: treatment, dtype: str, &#x27;ni&#x27;: 0     213
1     209
2     431
3     144
4      29
5      31
6      29
7     117
8     116
9     183
10    192
11    182
12    181
13    160
14    154
15    319
16    320
17     45
18     42
19    218
20    233
21     59
22     57
23    210
24    105
25    102
26     96
27    164
28    170
29     41
30     43
31     36
32     29
33    106
34    106
35    132
36    144
37    291
38    300
39     68
40     63
41     91
42     43
43     57
44     56
45     49
46     34
47     34
48     37
49     28
50     30
51    161
52    156
Name: ni, dtype: int64, &#x27;mi&#x27;: 0    -1.70
1     0.20
2    -0.74
3     0.08
4    -2.50
5    -2.30
6    -1.30
7    -1.20
8     0.14
9    -0.90
10    0.20
11   -1.20
12    0.10
13   -0.91
14   -0.14
15    7.61
16    7.45
17    6.80
18    6.70
19   -1.20
20    0.10
21   -1.17
22   -0.08
23   -1.90
24   -0.40
25   -1.09
26   -0.95
27   -1.10
28    0.10
29   -0.70
30   -0.30
31   -1.10
32   -0.30
33   -0.30
34    0.27
35   -0.63
36    0.07
37    0.13
38    0.50
39   -0.41
40    0.33
41   -0.43
42    0.98
43   -1.10
44   -1.10
45   -0.12
46    0.56
47   -1.30
48   -0.90
49    8.03
50    8.26
51   -0.82
52    0.19
Name: mi, dtype: float64, &#x27;sdi&#x27;: 0     1.459
1     1.446
2     1.106
3     1.004
4     0.862
5     1.782
6     1.831
7     1.097
8     1.093
9     1.100
10    1.110
11    1.369
12    1.024
13    0.990
14    0.920
15    1.072
16    1.073
17    0.800
18    0.900
19    1.112
20    1.036
21    1.229
22    1.208
23    1.470
24    1.300
25    1.650
26    1.500
27    1.559
28    0.992
29    0.800
30    0.600
31    0.360
32    0.700
33    0.940
34    0.940
35    1.034
36    1.080
37    1.428
38    1.450
39    1.072
40    1.032
41    0.954
42    1.311
43    1.341
44    1.139
45    1.400
46    1.166
47    1.861
48    1.803
49    1.290
50    1.350
51    1.028
52    1.374
Name: sdi, dtype: float64}
                   study comment   treatment.1 ni.1  mi.1 sdi.1   treatment.2
1            Alex (1998)  change     metformin  291  0.13 1.428  sulfonylurea
2           Baksi (2004)  change rosiglitazone  218 -1.20 1.112       placebo
3           Costa (1997)  change      acarbose   36 -1.10 0.360       placebo
4        Davidson (2007)  change rosiglitazone  117 -1.20 1.097       placebo
5       De Fronzo (1995)  change     metformin  213 -1.70 1.459       placebo
6          Derosa (2004)     raw  pioglitazone   45  6.80 0.800 rosiglitazone
7          Garber (2008)  change  vildagliptin  132 -0.63 1.034       placebo
8  Gonzalez-Ortiz (2004)  change     metformin   34 -1.30 1.861       placebo
9        Hanefeld (2004)     raw     metformin  320  7.45 1.073  pioglitazone
10      Hermansen (2007)  change   sitagliptin  106 -0.30 0.940       placebo
11       Johnston (1994)  change      miglitol   68 -0.41 1.072       placebo
12      Johnston (1998a)  change      miglitol   91 -0.43 0.954       placebo
13      Johnston (1998b)  change      miglitol   49 -0.12 1.400       placebo
14        Kerenyi (2004)  change rosiglitazone  160 -0.91 0.990       placebo
15            Kim (2007)  change     metformin   56 -1.10 1.139 rosiglitazone
16         Kipnes (2001)  change  pioglitazone  182 -1.20 1.369       placebo
17          Lewin (2007)  change     metformin  431 -0.74 1.106       placebo
18         Moulin (2006)  change    benfluorex  161 -0.82 1.028       placebo
19          Oyama (2008)  change      acarbose   41 -0.70 0.800  sulfonylurea
20     Rosenstock (2008)  change rosiglitazone   59 -1.17 1.229       placebo
21         Stucci (1996)     raw    benfluorex   28  8.03 1.290       placebo
22 Vongthavaravat (2002)  change rosiglitazone  164 -1.10 1.559  sulfonylurea
23         Willms (1999)  change      acarbose   31 -2.30 1.782       placebo
24         Willms (1999)  change     metformin   29 -2.50 0.862       placebo
25  Wolffenbuttel (1999)  change rosiglitazone  183 -0.90 1.100       placebo
26           Yang (2003)  change     metformin   96 -0.95 1.500 rosiglitazone
27            Zhu (2003)  change rosiglitazone  210 -1.90 1.470       placebo
   ni.2  mi.2 sdi.2 id  comp   design
1   300  0.50 1.450  1 me-su    me-su
2   233  0.10 1.036  2 ro-pl    ro-pl
3    29 -0.30 0.700  3 ac-pl    ac-pl
4   116  0.14 1.093  4 ro-pl    ro-pl
5   209  0.20 1.446  5 me-pl    me-pl
6    42  6.70 0.900  6 pi-ro    pi-ro
7   144  0.07 1.080  7 vi-pl    vi-pl
8    37 -0.90 1.803  8 me-pl    me-pl
9   319  7.61 1.072  9 me-pi    me-pi
10  106  0.27 0.940 10 si-pl    si-pl
11   63  0.33 1.032 11 mi-pl    mi-pl
12   43  0.98 1.311 12 mi-pl    mi-pl
13   34  0.56 1.166 13 mi-pl    mi-pl
14  154 -0.14 0.920 14 ro-pl    ro-pl
15   57 -1.10 1.341 15 me-ro    me-ro
16  181  0.10 1.024 16 pi-pl    pi-pl
17  144  0.08 1.004 17 me-pl    me-pl
18  156  0.19 1.374 18 be-pl    be-pl
19   43 -0.30 0.600 19 ac-su    ac-su
20   57 -0.08 1.208 20 ro-pl    ro-pl
21   30  8.26 1.350 21 be-pl    be-pl
22  170  0.10 0.992 22 ro-su    ro-su
23   29 -1.30 1.831 23 ac-pl ac-me-pl
24   29 -1.30 1.831 24 me-pl ac-me-pl
25  192  0.20 1.110 25 ro-pl    ro-pl
26  102 -1.09 1.650 26 me-ro    me-ro
27  105 -0.40 1.300 27 ro-pl    ro-pl
    id  study             authors  year             trt   xi    ni
0    1      1         Reid et al.  1974      no_contact   75   731
1    2      1         Reid et al.  1974  ind_counseling  363   714
2    3      2     Cottraux et al.  1983      no_contact    9   140
3    4      2     Cottraux et al.  1983  ind_counseling   23   140
4    5      2     Cottraux et al.  1983  grp_counseling   10   138
5    6      3        Slama et al.  1990      no_contact    2   106
6    7      3        Slama et al.  1990  ind_counseling    9   205
7    8      4     Jamrozik et al.  1984      no_contact   58   549
8    9      4     Jamrozik et al.  1984  ind_counseling  237  1561
9   10      5       Rabkin et al.  1984      no_contact    0    33
10  11      5       Rabkin et al.  1984  ind_counseling    9    48
11  12      6    Decker and Evans  1989       self_help   20    49
12  13      6    Decker and Evans  1989  ind_counseling   16    43
13  14      7     Richmond et al.  1986      no_contact    3   100
14  15      7     Richmond et al.  1986  ind_counseling   31    98
15  16      8               Leung  1991      no_contact    1    31
16  17      8               Leung  1991  ind_counseling   26    95
17  18      9   Mothersill et al.  1988       self_help   11    78
18  19      9   Mothersill et al.  1988  ind_counseling   12    85
19  20      9   Mothersill et al.  1988  grp_counseling   29   170
20  21     10     Langford et al.  1983      no_contact    6    39
21  22     10     Langford et al.  1983  ind_counseling   17    77
22  23     11        Gritz et al.  1992      no_contact   79   702
23  24     11        Gritz et al.  1992       self_help   77   694
24  25     12     Campbell et al.  1986      no_contact   18   671
25  26     12     Campbell et al.  1986       self_help   21   535
26  27     13      Sanders et al.  1989      no_contact   64   642
27  28     13      Sanders et al.  1989  ind_counseling  107   761
28  29     14     Hilleman et al.  1993  ind_counseling   12    76
29  30     14     Hilleman et al.  1993  grp_counseling   20    74
30  31     15      Gillams et al.  1984  ind_counseling    9    55
31  32     15      Gillams et al.  1984  grp_counseling    3    26
32  33     16  Mogielnicki et al.  1986       self_help    7    66
33  34     16  Mogielnicki et al.  1986  grp_counseling   32   127
34  35     17         Page et al.  1986      no_contact    5    62
35  36     17         Page et al.  1986  ind_counseling    8    90
36  37     18     Vetter and Ford  1990      no_contact   20   234
37  38     18     Vetter and Ford  1990  ind_counseling   34   237
38  39     19   Williams and Hall  1988      no_contact    0    20
39  40     19   Williams and Hall  1988  grp_counseling    9    20
40  41     20     Pallonen et al.  1994      no_contact    8   116
41  42     20     Pallonen et al.  1994       self_help   19   149
42  43     21      Russell et al.  1983      no_contact   95  1107
43  44     21      Russell et al.  1983  ind_counseling  143  1031
44  45     22  Stewart and Rosser  1982      no_contact   15   187
45  46     22  Stewart and Rosser  1982  ind_counseling   36   504
46  47     23      Russell et al.  1979      no_contact   78   584
47  48     23      Russell et al.  1979  ind_counseling   73   675
48  49     24     Kendrick et al.  1995      no_contact   69  1177
49  50     24     Kendrick et al.  1995  ind_counseling   54   888
   id study            authors year          trt.1 xi.1 ni.1          trt.2 xi.2
1   1     1        Reid et al. 1974 ind_counseling  363  714     no_contact   75
2   2     2    Cottraux et al. 1983 grp_counseling   10  138     no_contact    9
3   3     2    Cottraux et al. 1983 ind_counseling   23  140     no_contact    9
4   4     3       Slama et al. 1990 ind_counseling    9  205     no_contact    2
5   5     4    Jamrozik et al. 1984 ind_counseling  237 1561     no_contact   58
6   6     5      Rabkin et al. 1984 ind_counseling    9   48     no_contact    0
7   7     6   Decker and Evans 1989 ind_counseling   16   43      self_help   20
8   8     7    Richmond et al. 1986 ind_counseling   31   98     no_contact    3
9   9     8              Leung 1991 ind_counseling   26   95     no_contact    1
10 10     9  Mothersill et al. 1988 grp_counseling   29  170      self_help   11
11 11     9  Mothersill et al. 1988 ind_counseling   12   85      self_help   11
12 12    10    Langford et al. 1983 ind_counseling   17   77     no_contact    6
13 13    11       Gritz et al. 1992      self_help   77  694     no_contact   79
14 14    12    Campbell et al. 1986      self_help   21  535     no_contact   18
15 15    13     Sanders et al. 1989 ind_counseling  107  761     no_contact   64
16 16    14    Hilleman et al. 1993 grp_counseling   20   74 ind_counseling   12
17 17    15     Gillams et al. 1984 grp_counseling    3   26 ind_counseling    9
18 18    16 Mogielnicki et al. 1986 grp_counseling   32  127      self_help    7
19 19    17        Page et al. 1986 ind_counseling    8   90     no_contact    5
20 20    18    Vetter and Ford 1990 ind_counseling   34  237     no_contact   20
21 21    19  Williams and Hall 1988 grp_counseling    9   20     no_contact    0
22 22    20    Pallonen et al. 1994      self_help   19  149     no_contact    8
23 23    21     Russell et al. 1983 ind_counseling  143 1031     no_contact   95
24 24    22 Stewart and Rosser 1982 ind_counseling   36  504     no_contact   15
25 25    23     Russell et al. 1979 ind_counseling   73  675     no_contact   78
26 26    24    Kendrick et al. 1995 ind_counseling   54  888     no_contact   69
   ni.2  comp   design
1   731 in-no    in-no
2   140 gr-no gr-in-no
3   140 in-no gr-in-no
4   106 in-no    in-no
5   549 in-no    in-no
6    33 in-no    in-no
7    49 in-se    in-se
8   100 in-no    in-no
9    31 in-no    in-no
10   78 gr-se gr-in-se
11   78 in-se gr-in-se
12   39 in-no    in-no
13  702 se-no    se-no
14  671 se-no    se-no
15  642 in-no    in-no
16   76 gr-in    gr-in
17   55 gr-in    gr-in
18   66 gr-se    gr-se
19   62 in-no    in-no
20  234 in-no    in-no
21   20 gr-no    gr-no
22  116 se-no    se-no
23 1107 in-no    in-no
24  187 in-no    in-no
25  584 in-no    in-no
26 1177 in-no    in-no</pre></details>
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
<dt>Matched by <code>metafor</code> for Python</dt><dd>89 of the 89 R cases matched, 0 did not; 20 of the 89 are R errors, which Python also raised with the same text in 20 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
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
