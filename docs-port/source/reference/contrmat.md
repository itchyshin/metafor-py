```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `contrmat`

```{raw} html
<p class="rd-title sig-summary">Construct Contrast Matrix for Two-Group Comparisons</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.contrmat(</span><span class="sig-l">    data=None, grp1=None, grp2=None, last=None, shorten=False, minlen=2,</span><span class="sig-l">    check=True, append=True</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L98-L163">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/contrmat.html"><code>contrmat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Construct contrast-matrix columns from two group variables (R: contrmat()).

``grp1`` / ``grp2`` are a column name (partial matching, as R&#x27;s ``charmatch()``) or a 1-based position.
``last`` names the group placed last (default: the most frequent level of ``grp2``; ``float(&#x27;nan&#x27;)`` or
``&quot;NA&quot;``-like missing -&gt; the last level). With ``append=True`` returns an :class:`RFrame` (``data`` with the
contrast columns added), else an R-style matrix (``RArray`` with dimnames).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix with as many variables as there are groups: with append=True, the data frame (an RFrame) with these columns added; with append=False, only the matrix (an RArray with row and column names).</p><h4 class="py-notes-h">Examples</h4><p>The R examples use the datasets dat.senn2013 and dat.hasselblad1998 (from the metadat package), first restructured with to_wide.</p></div>
```

## Description

```{raw} html
<p>Function to construct a matrix that indicates which two groups have been contrasted against each other in each row of a dataset.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

contrmat(
    data=None, grp1=None, grp2=None, last=None, shorten=False, minlen=2,
    check=True, append=True
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>a data frame in wide format (for example a dict of columns, a pandas DataFrame, or the result of to_wide).</td></tr><tr data-args="grp1" data-r="grp1"><td><code>grp1</code></td><td><code>grp1</code></td><td><code>None</code></td><td>either the name (given as a character string) or the position (given as a single number, counting from 1) of the first group variable in the data frame.</td></tr><tr data-args="grp2" data-r="grp2"><td><code>grp2</code></td><td><code>grp2</code></td><td><code>None</code></td><td>either the name (given as a character string) or the position (given as a single number, counting from 1) of the second group variable in the data frame.</td></tr><tr data-args="last" data-r="last"><td><code>last</code></td><td><code>last</code></td><td><code>None</code></td><td>optional character string to specify which group will be placed in the last column of the matrix (must be one of the groups in the group variables). If not given, the most frequently occurring second group is placed last.</td></tr><tr data-args="shorten" data-r="shorten"><td><code>shorten</code></td><td><code>shorten</code></td><td><code>False</code></td><td>logical to specify whether the variable names corresponding to the group names should be shortened (the default is False).</td></tr><tr data-args="minlen" data-r="minlen"><td><code>minlen</code></td><td><code>minlen</code></td><td><code>2</code></td><td>integer to specify the minimum length of the shortened variable names (the default is 2).</td></tr><tr data-args="check" data-r="check"><td><code>check</code></td><td><code>check</code></td><td><code>True</code></td><td>logical to specify whether the variable names should be checked to ensure that they are syntactically valid variable names and if not, they are adjusted (following R&#x27;s make.names rules) so that they are (the default is True).</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>logical to specify whether the contrast matrix should be appended to the data frame specified via the data argument (the default is True). If append=False, only the contrast matrix is returned.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to construct a matrix that indicates which two groups have been contrasted against each other in each row of a data frame (with 1 for the first group, -1 for the second group, and 0 otherwise).</p><p>The grp1 and grp2 arguments are used to specify the group variables in the dataset (either as character strings or as numbers indicating the column positions of these variables in the dataset). Names may be abbreviated as long as they identify one column. Optional argument last is used to specify which group will be placed in the last column of the matrix.</p><p>If shorten=True, the variable names corresponding to the group names are shortened (to at least minlen; the actual length might be longer to ensure uniqueness of the variable names).</p><p>The examples below illustrate the use of this function.</p>
```

## Value

```{raw} html
<p>A matrix with as many variables as there are groups.</p>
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
<ul class="see-also"><li><a href="to_wide.html"><code>to_wide</code></a>: reshape a data set to one row per study or comparison</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/contrmat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import to_wide
from metafor import contrmat
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### restructure to wide format
dat = load_dataset("dat.senn2013")
names = list(dat.keys())
dat = {names[i]: dat[names[i]] for i in (0, 3, 2, 1, 4, 5)}   # dat[c(1,4,3,2,5,6)]
dat = to_wide(_cols(dat), study="study", grp="treatment", ref="placebo", grpvars=[4, 5, 6])

### add contrast matrix
dat = contrmat(dat, grp1="treatment.1", grp2="treatment.2")
print(dat.format())

### data in long format
dat = load_dataset("dat.hasselblad1998")

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="trt", ref="no_contact", grpvars=[6, 7])

### add contrast matrix
dat = contrmat(dat, grp1="trt.1", grp2="trt.2", shorten=True, minlen=3)
print(dat.format())
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (138 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">                   study comment   treatment.1 ni.1  mi.1 sdi.1   treatment.2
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
   ni.2  mi.2 sdi.2 id  comp   design acarbose benfluorex metformin miglitol
1   300  0.50 1.450  1 me-su    me-su        0          0         1        0
2   233  0.10 1.036  2 ro-pl    ro-pl        0          0         0        0
3    29 -0.30 0.700  3 ac-pl    ac-pl        1          0         0        0
4   116  0.14 1.093  4 ro-pl    ro-pl        0          0         0        0
5   209  0.20 1.446  5 me-pl    me-pl        0          0         1        0
6    42  6.70 0.900  6 pi-ro    pi-ro        0          0         0        0
7   144  0.07 1.080  7 vi-pl    vi-pl        0          0         0        0
8    37 -0.90 1.803  8 me-pl    me-pl        0          0         1        0
9   319  7.61 1.072  9 me-pi    me-pi        0          0         1        0
10  106  0.27 0.940 10 si-pl    si-pl        0          0         0        0
11   63  0.33 1.032 11 mi-pl    mi-pl        0          0         0        1
12   43  0.98 1.311 12 mi-pl    mi-pl        0          0         0        1
13   34  0.56 1.166 13 mi-pl    mi-pl        0          0         0        1
14  154 -0.14 0.920 14 ro-pl    ro-pl        0          0         0        0
15   57 -1.10 1.341 15 me-ro    me-ro        0          0         1        0
16  181  0.10 1.024 16 pi-pl    pi-pl        0          0         0        0
17  144  0.08 1.004 17 me-pl    me-pl        0          0         1        0
18  156  0.19 1.374 18 be-pl    be-pl        0          1         0        0
19   43 -0.30 0.600 19 ac-su    ac-su        1          0         0        0
20   57 -0.08 1.208 20 ro-pl    ro-pl        0          0         0        0
21   30  8.26 1.350 21 be-pl    be-pl        0          1         0        0
22  170  0.10 0.992 22 ro-su    ro-su        0          0         0        0
23   29 -1.30 1.831 23 ac-pl ac-me-pl        1          0         0        0
24   29 -1.30 1.831 24 me-pl ac-me-pl        0          0         1        0
25  192  0.20 1.110 25 ro-pl    ro-pl        0          0         0        0
26  102 -1.09 1.650 26 me-ro    me-ro        0          0         1        0
27  105 -0.40 1.300 27 ro-pl    ro-pl        0          0         0        0
   pioglitazone rosiglitazone sitagliptin sulfonylurea vildagliptin placebo
1             0             0           0           -1            0       0
2             0             1           0            0            0      -1
3             0             0           0            0            0      -1
4             0             1           0            0            0      -1
5             0             0           0            0            0      -1
6             1            -1           0            0            0       0
7             0             0           0            0            1      -1
8             0             0           0            0            0      -1
9            -1             0           0            0            0       0
10            0             0           1            0            0      -1
11            0             0           0            0            0      -1
12            0             0           0            0            0      -1
13            0             0           0            0            0      -1
14            0             1           0            0            0      -1
15            0            -1           0            0            0       0
16            1             0           0            0            0      -1
17            0             0           0            0            0      -1
18            0             0           0            0            0      -1
19            0             0           0           -1            0       0
20            0             1           0            0            0      -1
21            0             0           0            0            0      -1
22            0             1           0           -1            0       0
23            0             0           0            0            0      -1
24            0             0           0            0            0      -1
25            0             1           0            0            0      -1
26            0            -1           0            0            0       0
27            0             1           0            0            0      -1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   id study            authors year          trt.1 xi.1 ni.1          trt.2 xi.2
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
   ni.2  comp   design grp ind sel no_
1   731 in-no    in-no   0   1   0  -1
2   140 gr-no gr-in-no   1   0   0  -1
3   140 in-no gr-in-no   0   1   0  -1
4   106 in-no    in-no   0   1   0  -1
5   549 in-no    in-no   0   1   0  -1
6    33 in-no    in-no   0   1   0  -1
7    49 in-se    in-se   0   1  -1   0
8   100 in-no    in-no   0   1   0  -1
9    31 in-no    in-no   0   1   0  -1
10   78 gr-se gr-in-se   1   0  -1   0
11   78 in-se gr-in-se   0   1  -1   0
12   39 in-no    in-no   0   1   0  -1
13  702 se-no    se-no   0   0   1  -1
14  671 se-no    se-no   0   0   1  -1
15  642 in-no    in-no   0   1   0  -1
16   76 gr-in    gr-in   1  -1   0   0
17   55 gr-in    gr-in   1  -1   0   0
18   66 gr-se    gr-se   1   0  -1   0
19   62 in-no    in-no   0   1   0  -1
20  234 in-no    in-no   0   1   0  -1
21   20 gr-no    gr-no   1   0   0  -1
22  116 se-no    se-no   0   0   1  -1
23 1107 in-no    in-no   0   1   0  -1
24  187 in-no    in-no   0   1   0  -1
25  584 in-no    in-no   0   1   0  -1
26 1177 in-no    in-no   0   1   0  -1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>contrmat</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 6 of the 17 are R errors, which Python also raised with the same text in 6 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_contrmat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.contrmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/contrmat.html"><code>contrmat</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/contrmat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/contrmat.html"><code>contrmat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/contrmat.html"><code>contrmat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/contrmat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>contrmat</code>.</p>
<p>R help page: <a href="topics/contrmat.html"><code>contrmat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
