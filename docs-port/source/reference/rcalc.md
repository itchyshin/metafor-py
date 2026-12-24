```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rcalc`

```{raw} html
<p class="rd-title sig-summary">Calculate the Variance-Covariance of Dependent Correlation Coefficients</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rcalc(</span><span class="sig-l">    x, ni=None, data=None, rtoz=False, nfun=&quot;min&quot;, sparse=False, **kwargs</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L2187-L2448">Source on GitHub</a></p></div>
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
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (320 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   study var1 var2 var1.var2    yi  ni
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
60    38 asom conf asom.conf -0.71  30</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(blsplit(V, dat[&quot;study&quot;], np.round, [4])[&quot;1&quot;])</code></p><pre class="out">[[ 0.0035  0.0013 -0.0006 -0.0014  0.0025  0.0009]
 [ 0.0013  0.0042 -0.001  -0.0019  0.0013  0.0025]
 [-0.0006 -0.001   0.0023  0.0006 -0.0015 -0.0011]
 [-0.0014 -0.0019  0.0006  0.0043 -0.0018 -0.0012]
 [ 0.0025  0.0013 -0.0015 -0.0018  0.0052  0.0019]
 [ 0.0009  0.0025 -0.0011 -0.0012  0.0019  0.0044]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   study var1 var2 var1.var2    yi  ni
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
60    38 asom conf asom.conf -0.71  30</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(blsplit(V, dat[&quot;study&quot;], np.round, [4])[&quot;6&quot;])</code></p><pre class="out">[[0.0434 0.0256    nan 0.0095    nan    nan]
 [0.0256 0.0414    nan 0.0085    nan    nan]
 [   nan    nan    nan    nan    nan    nan]
 [0.0095 0.0085    nan 0.0202    nan    nan]
 [   nan    nan    nan    nan    nan    nan]
 [   nan    nan    nan    nan    nan    nan]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   study var1 var2 var1.var2    yi  ni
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
60    38 asom conf asom.conf -0.71  30</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(blsplit(V, dat[&quot;study&quot;], np.round, [4])[&quot;17&quot;])</code></p><pre class="out">[[0.0223    nan    nan    nan    nan    nan]
 [   nan 0.0186    nan    nan    nan    nan]
 [   nan    nan 0.0214    nan    nan    nan]
 [   nan    nan    nan    nan    nan    nan]
 [   nan    nan    nan    nan    nan    nan]
 [   nan    nan    nan    nan    nan    nan]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">    study   ni sport    ri  var1  var2
0       1  142     I -0.55  acog  perf
1       1  142     I -0.48  asom  perf
2       1  142     I  0.66  conf  perf
3       1  142     I  0.47  acog  asom
4       1  142     I -0.38  acog  conf
5       1  142     I -0.46  asom  conf
6       3   37     I  0.53  acog  perf
7       3   37     I -0.12  asom  perf
8       3   37     I  0.03  conf  perf
9       3   37     I  0.52  acog  asom
10      3   37     I -0.48  acog  conf
11      3   37     I -0.40  asom  conf
12      6   16     T  0.44  acog  perf
13      6   16     T  0.46  asom  perf
14      6   16     T   NaN  conf  perf
15      6   16     T  0.67  acog  asom
16      6   16     T   NaN  acog  conf
17      6   16     T   NaN  asom  conf
18     10   14     I -0.39  acog  perf
19     10   14     I -0.17  asom  perf
20     10   14     I  0.19  conf  perf
21     10   14     I  0.21  acog  asom
22     10   14     I -0.54  acog  conf
23     10   14     I -0.43  asom  conf
24     17   45     I  0.10  acog  perf
25     17   45     I  0.31  asom  perf
26     17   45     I -0.17  conf  perf
27     17   45     I   NaN  acog  asom
28     17   45     I   NaN  acog  conf
29     17   45     I   NaN  asom  conf
30     22  100     I  0.23  acog  perf
31     22  100     I  0.08  asom  perf
32     22  100     I  0.51  conf  perf
33     22  100     I  0.45  acog  asom
34     22  100     I -0.29  acog  conf
35     22  100     I -0.44  asom  conf
36     26   51     T -0.52  acog  perf
37     26   51     T -0.43  asom  perf
38     26   51     T  0.16  conf  perf
39     26   51     T  0.57  acog  asom
40     26   51     T -0.18  acog  conf
41     26   51     T -0.26  asom  conf
42     28  128     T  0.14  acog  perf
43     28  128     T  0.02  asom  perf
44     28  128     T  0.13  conf  perf
45     28  128     T  0.56  acog  asom
46     28  128     T -0.53  acog  conf
47     28  128     T -0.27  asom  conf
48     36   70     T -0.01  acog  perf
49     36   70     T -0.16  asom  perf
50     36   70     T  0.42  conf  perf
51     36   70     T  0.62  acog  asom
52     36   70     T -0.46  acog  conf
53     36   70     T -0.54  asom  conf
54     38   30     I -0.27  acog  perf
55     38   30     I -0.13  asom  perf
56     38   30     I  0.15  conf  perf
57     38   30     I  0.63  acog  asom
58     38   30     I -0.68  acog  conf
59     38   30     I -0.71  asom  conf</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(R1)</code></p><pre class="out">[[ 1.   -0.55 -0.48  0.66]
 [-0.55  1.    0.47 -0.38]
 [-0.48  0.47  1.   -0.46]
 [ 0.66 -0.38 -0.46  1.  ]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(R3)</code></p><pre class="out">[[ 1.    0.53 -0.12  0.03]
 [ 0.53  1.    0.52 -0.48]
 [-0.12  0.52  1.   -0.4 ]
 [ 0.03 -0.48 -0.4   1.  ]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rcalc(R1, ni=142))</code></p><pre class="out">{&#x27;dat&#x27;: RFrame(names=[&#x27;var1&#x27;, &#x27;var2&#x27;, &#x27;var1.var2&#x27;, &#x27;yi&#x27;, &#x27;ni&#x27;], nrow=6), &#x27;V&#x27;: RArray([[ 0.0034504 ,  0.00132651, -0.00055458, -0.00139678,  0.0025019 ,
          0.00093224],
        [ 0.00132651,  0.0042006 , -0.00095214, -0.00194336,  0.00126486,
          0.00251608],
        [-0.00055458, -0.00095214,  0.0022592 ,  0.00057911, -0.0015338 ,
         -0.00106925],
        [-0.00139678, -0.00194336,  0.00057911,  0.00430494, -0.00180269,
         -0.00120506],
        [ 0.0025019 ,  0.00126486, -0.0015338 , -0.00180269,  0.00519185,
          0.0018844 ],
        [ 0.00093224,  0.00251608, -0.00106925, -0.00120506,  0.0018844 ,
          0.00440833]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   id var1 var2 var1.var2    yi  ni
1   1   x1   x2     x1.x2 -0.55 142
2   1   x1   x3     x1.x3 -0.48 142
3   1   x1   x4     x1.x4  0.66 142
4   1   x2   x3     x2.x3  0.47 142
5   1   x2   x4     x2.x4 -0.38 142
6   1   x3   x4     x3.x4 -0.46 142
7   3   x1   x2     x1.x2  0.53  37
8   3   x1   x3     x1.x3 -0.12  37
9   3   x1   x4     x1.x4  0.03  37
10  3   x2   x3     x2.x3  0.52  37
11  3   x2   x4     x2.x4 -0.48  37
12  3   x3   x4     x3.x4 -0.40  37</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(blsplit(V, dat[&quot;id&quot;], np.round, [4])[&quot;1&quot;])</code></p><pre class="out">[[ 0.0035  0.0013 -0.0006 -0.0014  0.0025  0.0009]
 [ 0.0013  0.0042 -0.001  -0.0019  0.0013  0.0025]
 [-0.0006 -0.001   0.0023  0.0006 -0.0015 -0.0011]
 [-0.0014 -0.0019  0.0006  0.0043 -0.0018 -0.0012]
 [ 0.0025  0.0013 -0.0015 -0.0018  0.0052  0.0019]
 [ 0.0009  0.0025 -0.0011 -0.0012  0.0019  0.0044]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.format())</code></p><pre class="out">   id var1 var2 var1.var2    yi  ni
1   1   x1   x2     x1.x2 -0.55 142
2   1   x1   x3     x1.x3 -0.48 142
3   1   x1   x4     x1.x4  0.66 142
4   1   x2   x3     x2.x3  0.47 142
5   1   x2   x4     x2.x4 -0.38 142
6   1   x3   x4     x3.x4 -0.46 142
7   3   x1   x2     x1.x2  0.53  37
8   3   x1   x3     x1.x3 -0.12  37
9   3   x1   x4     x1.x4  0.03  37
10  3   x2   x3     x2.x3  0.52  37
11  3   x2   x4     x2.x4 -0.48  37
12  3   x3   x4     x3.x4 -0.40  37</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(blsplit(V, dat[&quot;id&quot;], np.round, [4])[&quot;3&quot;])</code></p><pre class="out">[[ 0.0144  0.0106 -0.0097 -0.0032  0.0021  0.0034]
 [ 0.0106  0.027  -0.0109  0.0109 -0.002   0.0001]
 [-0.0097 -0.0109  0.0277 -0.0013  0.0114 -0.0027]
 [-0.0032  0.0109 -0.0013  0.0148 -0.0044 -0.0066]
 [ 0.0021 -0.002   0.0114 -0.0044  0.0165  0.0079]
 [ 0.0034  0.0001 -0.0027 -0.0066  0.0079  0.0196]]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rcalc</dd>
<dt>R reference cases</dt><dd>26</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>26 of the 26 R cases matched, 0 did not; 8 of the 26 are R errors, which Python also raised with the same text in 8 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<dl class="ev">
<dt>Group</dt><dd>rcalc (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>38</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>38 of the 38 compared R cases matched, 0 did not; 5 of the 38 are R errors, which Python also raised with the same text in 5; first comparison 38 of 38 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script; rerun on 9 December 2026 (1148 of 1238), after the repair of the jitter check of the comparison script, and rerun of the Python side only on 12 December 2026 (1149 of 1238); not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/profmat); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pf); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pf); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pf); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pf))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix reruns, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again the same day against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that differed in that rerun are classed in its record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and then differed only by a number that R itself does not reproduce, after the label problem was fixed. On 9 December 2026 the jitter check of the comparison script was repaired after the results were seen (not blind): the check in R now also perturbs the block that the nearest-positive-definite step works on, and only the result of that check was regenerated. In the rerun of the Python side that day, after further fixes to the package, 1148 of 1238 matched: 1 case changed to matched (matreg 1) and none to not matched; the record classes the 90 that differed as 33 differences of the package and 57 R numerical noise. On 12 December 2026, after further fixes to the package, the Python side alone was run again: 1149 of 1238 matched, 3 cases changed to matched (plot_profile 1, confint 2) and 2 to not matched (pls/bcg-scale-ablatc-ML/alpha=1/print, pls/bcg-scale-ablatc-ML/alpha=2); the record classes the 89 that differed as 38 differences of the package and 51 R numerical noise. After the fixes to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched (matreg 5, confint_matreg 2, summary_matreg 1, predict_matreg 2) and none to not matched, and 1159 of 1238 match (79 do not). The 79 that still differ are classed in the record as 35 differences of the package and 44 R numerical noise by the same rule. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 5 cases changed to matched and none to not matched; the comparison as a whole then matched 1164 of 1246 cases (1159 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 9, 12 and 13 December have not been independently verified): the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the 49 &#x27;R noise&#x27; cases of that rerun were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and those runs are tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 38 of 38; the rerun of 13 December matched 38 of 38; the rerun of 15 December matched 38 of 38; the rerun of 17 December matched 38 of 38; the post-fix rerun matched 38 of 38. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, the default grid of profile() is set with R&#x27;s qnorm(0.995), and the critical value of confint for selmodel uses R&#x27;s qnorm, both bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 1173 of its 1238 compared cases (1164 of 1238 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 61 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1173 of 1238 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1234 of 1238 before; skipped cases and rows not run are not counted). </p>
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
