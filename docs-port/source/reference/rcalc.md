```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rcalc`

```{raw} html
<p class="rd-title sig-summary">Calculate the Variance-Covariance of Dependent Correlation Coefficients</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rcalc(</span><span class="sig-l">    x, ni=None, data=None, rtoz=False, nfun=&quot;min&quot;, sparse=False, **kwargs</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L2003-L2264">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/rcalc.html"><code>rcalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Calculate the variance-covariance matrix of dependent correlations.

Builds a data set of correlation coefficients, and the matching
variance-covariance matrix, for correlations computed from the same
sample of subjects (R: ``rcalc()``). The result can then be analyzed
with ``rma_mv``.

Two cases are distinguished when computing the covariance of two
correlations: *overlapping* (one variable in common, as in ``r12`` and
``r13``; the covariance depends on ``r23``) and *non-overlapping* (no
variable in common, as in ``r12`` and ``r34``; it depends on ``r13``,
``r14``, ``r23`` and ``r24``). The equations are in Steiger (1980) and
Olkin and Finn (1990). Raw correlations use ``n - 1`` in the
denominator, consistent with the usual sampling variance of a
correlation.

Parameters
----------
x : str, array_like or list of array_like
    A formula string of the form ``&quot;ri ~ var1 + var2 | study&quot;`` (the
    study part may be omitted for a single study), or a correlation
    matrix, or a list (or dict) of correlation matrices.
ni : array_like, scalar or str
    Sample sizes on which the correlations are based. With a formula,
    the name of the sample size variable in ``data``. With a matrix, the
    (common) sample size. With a list of matrices, one value per matrix.
data : data frame, dict or None, optional
    Data containing the variables of the formula (and the sample sizes).
rtoz : bool, default False
    If True, use Fisher&#x27;s r-to-z transformation and compute the
    variance-covariance matrix for the transformed values.
nfun : {&quot;min&quot;, &quot;harmonic&quot;, &quot;mean&quot;} or callable, default &quot;min&quot;
    How the common sample size within a study is computed when the sample
    sizes differ across the correlations of the study. ``&quot;min&quot;`` (the
    default) is conservative; ``&quot;harmonic&quot;`` and ``&quot;mean&quot;`` give the
    harmonic and arithmetic mean.
sparse : bool, default False
    Whether to return the variance-covariance matrix as a sparse matrix.
**kwargs
    Further options. ``upper`` (bool, default False): for a matrix input,
    read the correlations from the upper instead of the lower triangle.
    ``simplify`` (bool, default True): for a list of matrices, combine
    the results into one data set and one block-diagonal matrix instead
    of returning a list. ``rowid``, ``vnames`` and ``noid`` are
    used internally for the formula interface. Other names are ignored
    with a warning.

Returns
-------
dict
    A dict with components ``&quot;dat&quot;`` (data frame with study, variable
    and variable-pair identifiers, the correlations, possibly
    r-to-z transformed, and the common sample sizes) and ``&quot;V&quot;`` (the
    variance-covariance matrix; sparse when ``sparse=True``). For a
    matrix of size 1 x 1 or smaller both are None. With
    ``simplify=False`` and several matrices, a list of such dicts.

Notes
-----
A covariance can only be computed if all correlations in its equation
are in the data; otherwise it is missing. Matrices are computed only for
studies with a common sample size of at least 5.

See Also
--------
rma_mv : Fit multivariate/multilevel models using the result.
escalc : Compute effect sizes from correlations.

References
----------
Fisher, R. A. (1921). On the &quot;probable error&quot; of a coefficient of
correlation deduced from a small sample. *Metron*, 1, 1-32.

Olkin, I., &amp; Finn, J. D. (1990). Testing correlated correlations.
*Psychological Bulletin*, 108(2), 330-333.

Steiger, J. H. (1980). Tests for comparing elements of a correlation
matrix. *Psychological Bulletin*, 87(2), 245-251.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; R = np.array([[1.0, 0.3, 0.4],
...               [0.3, 1.0, 0.5],
...               [0.4, 0.5, 1.0]])
&gt;&gt;&gt; out = mf.rcalc(R, ni=100)
&gt;&gt;&gt; out[&quot;dat&quot;][&quot;var1.var2&quot;].tolist()
[&#x27;x1.x2&#x27;, &#x27;x1.x3&#x27;, &#x27;x2.x3&#x27;]
&gt;&gt;&gt; out[&quot;dat&quot;][&quot;yi&quot;].tolist()
[0.3, 0.4, 0.5]
&gt;&gt;&gt; np.round(np.diag(out[&quot;V&quot;]), 4).tolist()
[0.0084, 0.0071, 0.0057]

With the formula interface and Fisher&#x27;s r-to-z transformation:

&gt;&gt;&gt; dat = {&quot;study&quot;: [1, 1, 1], &quot;v1&quot;: [&quot;a&quot;, &quot;a&quot;, &quot;b&quot;],
...        &quot;v2&quot;: [&quot;b&quot;, &quot;c&quot;, &quot;c&quot;], &quot;ri&quot;: [0.3, 0.4, 0.5],
...        &quot;ni&quot;: [100, 100, 100]}
&gt;&gt;&gt; out = mf.rcalc(&quot;ri ~ v1 + v2 | study&quot;, ni=&quot;ni&quot;, data=dat, rtoz=True)
&gt;&gt;&gt; np.round(out[&quot;dat&quot;][&quot;yi&quot;], 4).tolist()
[0.3095, 0.4236, 0.5493]
&gt;&gt;&gt; np.asarray(out[&quot;V&quot;]).shape
(3, 3)</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A dict with the components below (for a matrix of size 1 x 1 or smaller both are None; with simplify=False and several matrices, a list of such dicts). Note that a particular covariance can only be computed when all of the correlation coefficients involved in the covariance equation are included in the dataset. If one or more coefficients needed for the computation are missing, then the resulting covariance will also be missing (i.e., NaN).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to calculate the variance-covariance matrix of correlation coefficients computed based on the same sample of subjects.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

rcalc(x, ni=None, data=None, rtoz=False, nfun="min", sparse=False, **kwargs)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a formula string of the form &quot;ri ~ var1 + var2 | study&quot;. Can also be a correlation matrix, or a list (or dict) of correlation matrices. See &#x27;Details&#x27;.</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>vector to specify the sample sizes based on which the correlations were computed. With a formula, this can be the name (string) of the sample size variable in data.<br><span class="small">Python: Required.</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>data frame containing the variables specified via the formula (and the sample sizes).</td></tr><tr data-args="rtoz" data-r="rtoz"><td><code>rtoz</code></td><td><code>rtoz</code></td><td><code>False</code></td><td>logical to specify whether to transform the correlations via Fisher&#x27;s r-to-z transformation (the default is False).</td></tr><tr data-args="nfun" data-r="nfun"><td><code>nfun</code></td><td><code>nfun</code></td><td><code>&quot;min&quot;</code></td><td>a string to specify how the &#x27;common&#x27; sample size within each study should be computed. Possible options are &quot;min&quot; (for the minimum), &quot;harmonic&quot; (for the harmonic mean), or &quot;mean&quot; (for the arithmetic mean). Can also be a function. See &#x27;Details&#x27;.</td></tr><tr data-args="sparse" data-r="sparse"><td><code>sparse</code></td><td><code>sparse</code></td><td><code>False</code></td><td>logical to specify whether the variance-covariance matrix should be returned as a sparse matrix (the default is False).</td></tr><tr data-args="kwargs" data-r="..."><td><code>**kwargs</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. upper (default False): for a matrix input, read the correlations from the upper instead of the lower triangle. simplify (default True): for a list of matrices, combine the results into one data set and one block-diagonal matrix instead of returning a list. rowid, vnames and noid are used internally for the formula interface. Other names are disregarded with a warning.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>A meta-analysis of correlation coefficients may involve multiple correlation coefficients extracted from the same study. When these correlations are computed based on the same sample of subjects, then they are typically not independent. The rcalc() function can be used to create a dataset with the correlation coefficients (possibly transformed with Fisher&#x27;s r-to-z transformation) and the corresponding variance-covariance matrix. The dataset and variance-covariance matrix can then be further meta-analyzed using the rma_mv() function.</p><p>When computing the covariance between two correlation coefficients, we can distinguish two cases:</p><p>1. In the first case, one of the variables involved in the two correlation coefficients is the same. For example, in r₁₂ and r₁₃, variable 1 is common to both correlation coefficients. This is sometimes called the (partially) &#x27;overlapping&#x27; case. The covariance between the two correlation coefficients, Cov[r₁₂, r₁₃], then depends on the degree of correlation between variables 2 and 3 (i.e., r₂₃).</p><p>2. In the second case, none of the variables are common to both correlation coefficients. For example, this would be the case if we have correlations r₁₂ and r₃₄ based on 4 variables. This is sometimes called the &#x27;non-overlapping&#x27; case. The covariance between the two correlation coefficients, Cov[r₁₂, r₃₄], then depends on r₁₃, r₁₄, r₂₃, and r₂₄.</p><p>Equations to compute these covariances can be found, for example, in Steiger (1980) and Olkin and Finn (1990).</p><p>To use the rcalc() function, one needs to construct a data frame that contains a study identifier (say study), two variable identifiers (say var1 and var2), the corresponding correlation coefficients (say ri), and the sample sizes based on which the correlation coefficients were computed (say ni). Then the first argument should be a formula string of the form &quot;ri ~ var1 + var2 | study&quot;, argument ni is set equal to the name of the variable containing the sample sizes (e.g., ni=&quot;ni&quot;), and the data frame containing these variables is specified via the data argument. When using the function for a single study, one can leave out the study identifier from the formula.</p><p>When argument rtoz is set to True, then the correlations are transformed with Fisher&#x27;s r-to-z transformation (Fisher, 1921) and the variance-covariance matrix is computed for the transformed values.</p><p>In some cases, the sample size may not be identical within a study (e.g., r₁₂ may have been computed based on 120 subjects while r₁₃ was computed based on 118 subjects due to 2 missing values in variable 3). For constructing the variance-covariance matrix, we need to assume a &#x27;common&#x27; sample size for all correlation coefficients within the study. Argument nfun provides some options for how the common sample size should be computed. Possible options are &quot;min&quot; (for using the minimum sample size within a study as the common sample size), &quot;harmonic&quot; (for using the harmonic mean), or &quot;mean&quot; (for using the arithmetic mean). The default is &quot;min&quot;, which is a conservative choice (i.e., it will overestimate the sampling variances of coefficients that were computed based on a sample size that was actually larger than the minimum sample size). One can also specify a function via the nfun argument (which should take a numeric vector as input and return a single value).</p><p>Instead of specifying a formula, one can also pass a correlation matrix to the function via argument x. Argument ni then specifies the (common) sample size based on which the elements in the correlation matrix were computed. One can also pass a list (or dict) of correlation matrices via argument x, in which case argument ni should be a vector of sample sizes of the same length as x.</p>
```

## Value

```{raw} html
<p>A list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>[&quot;dat&quot;]</code></td><td><code>dat</code></td><td>a data frame with the study identifier, the two variable identifiers, a variable pair identifier, the correlation coefficients (possibly transformed with Fisher&#x27;s r-to-z transformation), and the (common) sample sizes.</td></tr><tr><td><code>[&quot;V&quot;]</code></td><td><code>V</code></td><td>corresponding variance-covariance matrix (given as a sparse matrix when sparse=True; otherwise a dense matrix, R class &quot;vcovmat&quot;).</td></tr></tbody></table><p>Note that a particular covariance can only be computed when all of the correlation coefficients involved in the covariance equation are included in the dataset. If one or more coefficients needed for the computation are missing, then the resulting covariance will also be missing (i.e., <code>NA</code>).</p>
```

## Note

```{raw} html
<p>For raw correlation coefficients, the variance-covariance matrix is computed with n − 1 in the denominator (instead of n as suggested in Steiger, 1980, and Olkin &amp; Finn, 1990). This is more consistent with the usual equation for computing the sampling variance of a correlation coefficient (which also typically uses n − 1 in the denominator).</p><p>For raw and r-to-z transformed coefficients, the variance-covariance matrix will only be computed when the (common) sample size for a study is at least 5.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Fisher, R. A. (1921). On the &quot;probable error&quot; of a coefficient of correlation deduced from a small sample. Metron, 1, 1-32. <a href="https://hdl.handle.net/2440/15169">https://hdl.handle.net/2440/15169</a></li><li>Olkin, I., &amp; Finn, J. D. (1990). Testing correlated correlations. Psychological Bulletin, 108(2), 330-333. <a href="https://doi.org/10.1037/0033-2909.108.2.330">https://doi.org/10.1037/0033-2909.108.2.330</a></li><li>Steiger, J. H. (1980). Tests for comparing elements of a correlation matrix. Psychological Bulletin, 87(2), 245-251. <a href="https://doi.org/10.1037/0033-2909.87.2.245">https://doi.org/10.1037/0033-2909.87.2.245</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="blsplit.html"><code>blsplit</code></a>: split a block-diagonal matrix into its blocks</li><li><code>dat.craft2003 (example data)</code>: the correlation data used in the example</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/rcalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import rcalc, blsplit
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### copy data into 'dat' and examine the first 12 rows
dat = load_dataset("dat.craft2003")

### construct dataset and var-cov matrix of the correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(dat))
V = tmp["V"]
dat = tmp["dat"]

### examine data and var-cov matrix for study 1
print(dat.format())
print(blsplit(V, dat["study"], np.round, [4])["1"])

### examine data and var-cov matrix for study 6
print(dat.format())
print(blsplit(V, dat["study"], np.round, [4])["6"])

### examine data and var-cov matrix for study 17
print(dat.format())
print(blsplit(V, dat["study"], np.round, [4])["17"])

############################################################################
### copy data into 'dat' and examine the first 12 rows
dat = load_dataset("dat.craft2003")
print(dat)

# Python: cormat() fills the lower triangle column-wise as R does and mirrors it to the upper triangle;
# the row and column names (perf, acog, asom, conf) of R1 and R3 are not set
low = [(i, j) for j in range(4) for i in range(j + 1, 4)]
def cormat(vals):
    R = np.eye(4)
    for (i, j), v in zip(low, vals):
        R[i, j] = v; R[j, i] = v
    return R

### restructure data from study 1 into a correlation matrix
R1 = cormat(np.asarray(dat["ri"], dtype=float)[np.asarray(dat["study"]) == 1])
print(R1)

### restructure data from study 3 into a correlation matrix
R3 = cormat(np.asarray(dat["ri"], dtype=float)[np.asarray(dat["study"]) == 3])
print(R3)

### an example where a correlation matrix is passed to rcalc()
print(rcalc(R1, ni=142))

### an example where a list of correlation matrices is passed to rcalc()
tmp = rcalc({"1": R1, "3": R3}, ni=[142, 37])
V = tmp["V"]
dat = tmp["dat"]

### examine data and var-cov matrix for study 1
print(dat.format())
print(blsplit(V, dat["id"], np.round, [4])["1"])

### examine data and var-cov matrix for study 3
print(dat.format())
print(blsplit(V, dat["id"], np.round, [4])["3"])
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim

   study var1 var2 var1.var2    yi  ni
1      1 acog perf acog.perf -0.55 142
2      1 asom perf asom.perf -0.48 142
3      1 conf perf conf.perf  0.66 142
4      1 acog asom acog.asom  0.47 142
5      1 acog conf acog.conf -0.38 142
6      1 asom conf asom.conf -0.46 142
7      3 acog perf acog.perf  0.53  37
8      3 asom perf asom.perf -0.12  37
9      3 conf perf conf.perf  0.03  37
10     3 acog asom acog.asom  0.52  37
11     3 acog conf acog.conf -0.48  37
12     3 asom conf asom.conf -0.40  37
13     6 acog perf acog.perf  0.44  16
14     6 asom perf asom.perf  0.46  16
15     6 conf perf conf.perf    NA  16
16     6 acog asom acog.asom  0.67  16
17     6 acog conf acog.conf    NA  16
18     6 asom conf asom.conf    NA  16
19    10 acog perf acog.perf -0.39  14
20    10 asom perf asom.perf -0.17  14
21    10 conf perf conf.perf  0.19  14
22    10 acog asom acog.asom  0.21  14
23    10 acog conf acog.conf -0.54  14
24    10 asom conf asom.conf -0.43  14
25    17 acog perf acog.perf  0.10  45
26    17 asom perf asom.perf  0.31  45
27    17 conf perf conf.perf -0.17  45
28    17 acog asom acog.asom    NA  45
29    17 acog conf acog.conf    NA  45
30    17 asom conf asom.conf    NA  45
31    22 acog perf acog.perf  0.23 100
32    22 asom perf asom.perf  0.08 100
33    22 conf perf conf.perf  0.51 100
34    22 acog asom acog.asom  0.45 100
35    22 acog conf acog.conf -0.29 100
36    22 asom conf asom.conf -0.44 100
37    26 acog perf acog.perf -0.52  51
38    26 asom perf asom.perf -0.43  51
39    26 conf perf conf.perf  0.16  51
40    26 acog asom acog.asom  0.57  51
41    26 acog conf acog.conf -0.18  51
42    26 asom conf asom.conf -0.26  51
43    28 acog perf acog.perf  0.14 128
44    28 asom perf asom.perf  0.02 128
45    28 conf perf conf.perf  0.13 128
46    28 acog asom acog.asom  0.56 128
47    28 acog conf acog.conf -0.53 128
48    28 asom conf asom.conf -0.27 128
49    36 acog perf acog.perf -0.01  70
50    36 asom perf asom.perf -0.16  70
51    36 conf perf conf.perf  0.42  70
52    36 acog asom acog.asom  0.62  70
53    36 acog conf acog.conf -0.46  70
54    36 asom conf asom.conf -0.54  70
55    38 acog perf acog.perf -0.27  30
56    38 asom perf asom.perf -0.13  30
57    38 conf perf conf.perf  0.15  30
58    38 acog asom acog.asom  0.63  30
59    38 acog conf acog.conf -0.68  30
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/rcalc.html#examples">the examples of the R help page <code>rcalc</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rcalc</dd>
<dt>R reference cases</dt><dd>26</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>26 of the 26 R cases matched, 0 did not; 8 of the 26 are R errors, which Python also raised with the same text in 8 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rcalc">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.rcalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/rcalc.html"><code>rcalc</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/rcalc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rcalc.html"><code>rcalc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/rcalc.html"><code>rcalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/rcalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>rcalc</code>.</p>
<p>R help page: <a href="topics/rcalc.html"><code>rcalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
