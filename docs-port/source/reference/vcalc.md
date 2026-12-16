```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcalc`

```{raw} html
<p class="rd-title sig-summary">Construct or Approximate the Variance-Covariance Matrix of Dependent Effect Size Estimates</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcalc(</span><span class="sig-l">    vi, cluster, subgroup=None, obs=None, type=None, time1=None, time2=None,</span><span class="sig-l">    grp1=None, grp2=None, w1=None, w2=None, data=None, rho=None, phi=None,</span><span class="sig-l">    rvars=None, checkpd=True, nearpd=False, sparse=False, retdat=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/vcalc.py#L132-L618">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vcalc.html"><code>vcalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/multilevel-vcalc.html">model with vcalc</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Construct the variance-covariance matrix of dependent effect sizes.

Builds (or approximates) the ``V`` matrix of the sampling errors of effect size estimates that
are dependent within clusters (for example, several estimates from the same study). The result
is typically passed as ``V`` to :func:`rma_mv`. R: ``vcalc()``.

Parameters
----------
vi : array_like or str
    Sampling variances of the effect size estimates (length ``k``), or the name of a column of
    ``data``. A single value is repeated for every row.
cluster : array_like or str
    Clustering variable (for example, a study identifier). Rows with the same value may be
    dependent; rows with different values are treated as independent. Missing values are not
    allowed.
subgroup : array_like or str, optional
    Independent subgroups within clusters (no overlap of subjects across subgroups). Rows of
    different subgroups in the same cluster are treated as independent, so from here on a
    &quot;cluster&quot; means the combination of ``cluster`` and ``subgroup``.
obs : array_like or str, optional
    Distinguishes estimates that measure the same construct with different scales or
    instruments (for example, two depression scales). Requires ``rho``.
type : array_like or str, optional
    Distinguishes estimates for different types of constructs or outcomes measured in the same
    subjects (for example, depression and anxiety). Requires ``rho``.
time1 : array_like or str, optional
    Numeric time points at which the estimates were obtained (in the first condition, when the
    estimates are contrasts between two conditions). Requires ``phi``.
time2 : array_like or str, optional
    Numeric time points of the second condition (only for contrasts based on a within-subjects
    design). Requires ``time1`` and ``grp2``.
grp1 : array_like or str, optional
    Group of the first condition, when the estimates are contrasts between two conditions.
grp2 : array_like or str, optional
    Group of the second condition (for example, a shared control group). Requires ``grp1``.
w1 : array_like or str, optional
    Size of the group (or, more generally, the inverse-sampling-variance weight) of the first
    condition. By default all groups are assumed equal in size.
w2 : array_like or str, optional
    Size (or weight) of the group of the second condition. Requires ``w1`` and ``grp2``.
data : dict or data frame, optional
    Data containing the variables named by string arguments above.
rho : float, sequence, tuple or list, optional
    Correlation(s) among the sampling errors of estimates obtained at the same time (see Notes).
    A scalar; a pair ``[within, between]`` when both ``obs`` and ``type`` are given; a
    correlation matrix passed as a tuple ``(matrix, labels)``, where ``labels`` are the unique
    ``obs`` or ``type`` values in row/column order; or a list of such elements (two elements,
    within- then between-construct, when both ``obs`` and ``type`` are given). All values must
    lie in [-1, 1]. A matrix may also be a data frame whose index and columns hold the labels.
phi : float, optional
    Autocorrelation of the sampling errors of two estimates that differ by one unit on the time
    variable. Must lie in [-1, 1].
rvars : list of str or str, optional
    Names of the columns of ``data`` that hold each study&#x27;s correlation matrix, row by row (see
    Notes), or a string ``&quot;first:last&quot;`` naming a consecutive range of columns. When given, all
    arguments above except ``cluster`` and ``subgroup`` are ignored (with a warning).
checkpd : bool, default True
    Check that the variance-covariance matrix within each cluster is positive definite; a
    warning names each cluster where it is not.
nearpd : bool, default False
    Replace a non-positive-definite within-cluster correlation matrix by the nearest positive
    definite correlation matrix (as R&#x27;s ``Matrix::nearPD``). Use with caution, and only after
    understanding why the matrix is not positive definite.
sparse : bool, default False
    Whether the result is returned as a sparse matrix (``scipy.sparse.csc_matrix``), which saves
    memory when there are many clusters.
retdat : bool, default False
    Whether the data used to construct the matrix are returned together with it, as a data frame
    with columns ``cluster``, ``type``, ``obs``, ``grp1``, ``grp2``, ``time1``, ``time2``, ``w1``,
    ``w2``, ``vi`` and ``V.1`` to ``V.k`` (the columns of the matrix). Not possible with
    ``sparse=True``.
nearPD : bool, optional
    Alternative spelling of ``nearpd``. Other extra keyword arguments are ignored with a warning.

Returns
-------
numpy.ndarray, scipy.sparse.csc_matrix or RDataFrame
    The ``k x k`` variance-covariance matrix, where ``k`` is the length of ``vi``. It is block
    diagonal when the rows of each cluster are contiguous. A sparse matrix when ``sparse=True``,
    and a data frame when ``retdat=True``.

Raises
------
ValueError
    If required inputs are missing, lengths do not match, or ``rho``/``phi`` are invalid.

Notes
-----
Standard models such as :func:`rma_uni` assume that the sampling errors are independent. This
fails when several estimates come from the same subjects. ``vcalc`` covers these common cases,
which can be combined:

1. Several scales for the same construct (``obs``): the sampling errors correlate by ``rho``,
   for which the correlation between the scales (or a rough guess) is a usual proxy.
2. Several types of constructs in the same subjects (``type``): ``rho`` is the correlation
   between the constructs. With both ``type`` and ``obs``, ``rho`` gives the within-construct
   and then the between-construct correlation.
3. Repeated measurements over time (``time1``): two estimates that are ``d`` time units apart
   have correlation ``phi ** d``.
4. Contrasts sharing a condition (``grp1``, ``grp2``): for example, treatments A and B each
   compared with the same control, coded ``grp1=[2, 3]``, ``grp2=[1, 1]``. With equal group
   sizes this gives a correlation of 0.5; ``w1`` and ``w2`` give a more accurate value. For
   within-subjects contrasts, add ``time1`` and ``time2`` (and ``phi``).

With ``rvars``, let ``k_i`` be the number of rows of cluster ``i``. The first ``k_i`` columns
named in ``rvars`` hold the lower triangle of that cluster&#x27;s correlation matrix (unused cells may
be missing), so there must be as many ``rvars`` columns as rows in the largest cluster. The rows
of each cluster must be consecutive.

A within-cluster matrix that is not positive definite often signals a misapplied argument or
implausible ``rho``/``phi`` values; check the reason before using ``nearpd=True``.

Examples
--------
Two studies, each reporting two scales of the same construct, correlated at 0.6:

&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; vi = [0.02, 0.03, 0.04, 0.05]
&gt;&gt;&gt; V = mf.vcalc(vi, cluster=[1, 1, 2, 2], obs=[1, 2, 1, 2], rho=0.6)
&gt;&gt;&gt; np.round(V, 4)
array([[0.02  , 0.0147, 0.    , 0.    ],
       [0.0147, 0.03  , 0.    , 0.    ],
       [0.    , 0.    , 0.04  , 0.0268],
       [0.    , 0.    , 0.0268, 0.05  ]])

Three treatments compared with one shared control group (equal group sizes):

&gt;&gt;&gt; V = mf.vcalc([0.02, 0.03, 0.04], cluster=[1, 1, 1], grp1=[2, 3, 4], grp2=[1, 1, 1])
&gt;&gt;&gt; round(float(V[0, 1] / np.sqrt(V[0, 0] * V[1, 1])), 4)
0.5

Measurements at three time points with autocorrelation 0.8:

&gt;&gt;&gt; V = mf.vcalc([0.02, 0.03, 0.04], cluster=[1, 1, 1], time1=[1, 2, 3], phi=0.8)
&gt;&gt;&gt; round(float(V[0, 2] / np.sqrt(V[0, 0] * V[2, 2])), 4)
0.64

Two constructs, each measured with two scales (``rho`` is within- then between-construct):

&gt;&gt;&gt; V = mf.vcalc([0.02, 0.03, 0.04, 0.05], cluster=[1, 1, 1, 1], type=[1, 1, 2, 2],
...              obs=[1, 2, 1, 2], rho=[0.7, 0.4])
&gt;&gt;&gt; round(float(V[0, 1]), 4), round(float(V[0, 2]), 4)
(0.0171, 0.0113)

A correlation matrix for named construct types, passed with its labels:

&gt;&gt;&gt; R = np.array([[1.0, 0.5], [0.5, 1.0]])
&gt;&gt;&gt; V = mf.vcalc([0.02, 0.03], cluster=[1, 1], type=[&quot;dep&quot;, &quot;anx&quot;],
...              rho=(R, np.array([&quot;anx&quot;, &quot;dep&quot;])))
&gt;&gt;&gt; round(float(V[0, 1]), 4)
0.0122

Study-specific correlations stored in columns of ``data`` (lower triangle, row by row):

&gt;&gt;&gt; d = {&quot;vi&quot;: [0.02, 0.03, 0.04], &quot;study&quot;: [1, 1, 2],
...      &quot;r1&quot;: [1.0, 0.6, 1.0], &quot;r2&quot;: [np.nan, 1.0, np.nan]}
&gt;&gt;&gt; V = mf.vcalc(&quot;vi&quot;, &quot;study&quot;, data=d, rvars=[&quot;r1&quot;, &quot;r2&quot;])
&gt;&gt;&gt; np.round(V, 4)
array([[0.02  , 0.0147, 0.    ],
       [0.0147, 0.03  , 0.    ],
       [0.    , 0.    , 0.04  ]])

See Also
--------
rma_mv : Multilevel/multivariate models that take ``V``.
escalc : Compute the effect sizes and sampling variances.
rcalc : Variance-covariance matrix of dependent correlation coefficients.
bldiag : Build a block-diagonal matrix.
blsplit : Split a block-diagonal matrix into its blocks.

References
----------
Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. *Journal of
Statistical Software*, 36(3), 1-48. https://doi.org/10.18637/jss.v036.i03</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python the matrix is passed as a tuple (matrix, labels), where labels must correspond to the unique values of the obs variable.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>The R function was written by Wolfgang Viechtbauer, with some tweaks to speed up the computations by James Pustejovsky.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A k x k variance-covariance matrix (a numpy array), where k denotes the length of the vi variable (i.e., the number of rows in the dataset). It is block diagonal when the rows of each cluster are contiguous. Sparse output (sparse=True) and R&#x27;s vcovmat class are not available yet; the matrix is always dense.</p></div>
```

## Description

```{raw} html
<p>Function to construct or approximate the variance-covariance matrix of dependent effect size estimates, or more precisely, of their sampling errors (i.e., the V matrix in rma_mv).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

vcalc(
    vi, cluster, subgroup=None, obs=None, type=None, time1=None, time2=None,
    grp1=None, grp2=None, w1=None, w2=None, data=None, rho=None, phi=None,
    rvars=None, checkpd=True, nearpd=False, sparse=False, retdat=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>required</code></td><td>numeric vector (list or numpy array) to specify the sampling variances of the effect size estimates, or the name of a column of data. A single value is repeated for every row.</td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>required</code></td><td>vector to specify the clustering variable (e.g., study), or the name of a column of data. Missing values are not allowed.</td></tr><tr data-args="subgroup" data-r="subgroup"><td><code>subgroup</code></td><td><code>subgroup</code></td><td><code>None</code></td><td>optional vector to specify different (independent) subgroups within clusters.</td></tr><tr data-args="obs" data-r="obs"><td><code>obs</code></td><td><code>obs</code></td><td><code>None</code></td><td>optional vector to distinguish different estimates corresponding to the same construct or response/dependent variable.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>None</code></td><td>optional vector to distinguish different types of constructs or response/dependent variables underlying the estimates.</td></tr><tr data-args="time1" data-r="time1"><td><code>time1</code></td><td><code>time1</code></td><td><code>None</code></td><td>optional numeric vector to specify the time points when the estimates were obtained (in the first condition if the estimates represent contrasts between two conditions).</td></tr><tr data-args="time2" data-r="time2"><td><code>time2</code></td><td><code>time2</code></td><td><code>None</code></td><td>optional numeric vector to specify the time points when the estimates were obtained in the second condition (only relevant when the estimates represent contrasts between two conditions).</td></tr><tr data-args="grp1" data-r="grp1"><td><code>grp1</code></td><td><code>grp1</code></td><td><code>None</code></td><td>optional vector to specify the group of the first condition when the estimates represent contrasts between two conditions.</td></tr><tr data-args="grp2" data-r="grp2"><td><code>grp2</code></td><td><code>grp2</code></td><td><code>None</code></td><td>optional vector to specify the group of the second condition when the estimates represent contrasts between two conditions.</td></tr><tr data-args="w1" data-r="w1"><td><code>w1</code></td><td><code>w1</code></td><td><code>None</code></td><td>optional numeric vector to specify the size of the group (or more generally, the inverse-sampling variance weight) of the first condition when the estimates represent contrasts between two conditions.</td></tr><tr data-args="w2" data-r="w2"><td><code>w2</code></td><td><code>w2</code></td><td><code>None</code></td><td>optional numeric vector to specify the size of the group (or more generally, the inverse-sampling variance weight) of the second condition when the estimates represent contrasts between two conditions.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data (a pandas DataFrame or a dict of columns) containing the variables given by name to the arguments above.</td></tr><tr data-args="rho" data-r="rho"><td><code>rho</code></td><td><code>rho</code></td><td><code>None</code></td><td>argument to specify the correlation(s) of estimates measured concurrently: a scalar; a pair [within, between] when both obs and type are given; a correlation matrix passed as a tuple (matrix, labels), where labels are the unique obs or type values in row/column order; or a list of two such elements (within-construct first, then between-construct). All values must lie in [-1, 1]. See Details.</td></tr><tr data-args="phi" data-r="phi"><td><code>phi</code></td><td><code>phi</code></td><td><code>None</code></td><td>argument to specify the autocorrelation of estimates measured at different time points. See Details.</td></tr><tr data-args="rvars" data-r="rvars"><td><code>rvars</code></td><td><code>rvars</code></td><td><code>None</code></td><td>optional argument for specifying the variables that correspond to the correlation matrices of the studies, given as a list of column names of data or a string &quot;first:last&quot; naming a consecutive range of columns (if this is specified, all arguments above except for cluster and subgroup are ignored, with a warning). See Details.</td></tr><tr data-args="checkpd" data-r="checkpd"><td><code>checkpd</code></td><td><code>checkpd</code></td><td><code>True</code></td><td>logical to specify whether to check that the variance-covariance matrices within clusters are positive definite (the default is true). A warning names each cluster where this is not the case. See Note.</td></tr><tr data-args="nearpd" data-r="nearpd"><td><code>nearpd</code></td><td><code>nearpd</code></td><td><code>False</code></td><td>logical to specify whether a non-positive definite within-cluster correlation matrix should be replaced by the nearest positive definite correlation matrix (computed as by the nearPD function of the R package Matrix). See Note.</td></tr><tr data-args="sparse" data-r="sparse"><td><code>sparse</code></td><td><code>sparse</code></td><td><code>False</code></td><td>logical to specify whether the variance-covariance matrix should be returned as a sparse matrix (the default is false). Accepted for compatibility; the values are always returned as a dense matrix.<br><span class="small">Python: Sparse output is not available yet; the same values are returned as a dense matrix.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: There is no catch-all argument in Python; the only extra argument is retdat (see below).</span></td></tr><tr data-args="retdat" data-r="..."><td><code>retdat</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>retdat</code>).</strong> <strong>Not available yet.</strong> In R, a hidden argument that also returns the data used to build the matrix. <span class="small">Setting it to True raises an error.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Standard meta-analytic models (such as those that can be fitted with the rma_uni function) assume that the effect size estimates (or more precisely, their sampling errors) are independent. This assumption is typically violated whenever multiple estimates are computed based on the same sample of subjects (or whatever the study units are) or if there is at least partial overlap of subjects that contribute information to the computation of multiple estimates.</p><p>The present function can be used to construct or approximate the variance-covariance matrix of the sampling errors of dependent effect size estimates for a wide variety of circumstances (this variance-covariance matrix is the so-called V matrix that may be needed as input for multilevel/multivariate meta-analytic models as can be fitted with the rma_mv function; see also misc-recs for some recommendations on a general workflow for meta-analyses involving complex dependency structures).</p><p>Argument cluster is used to specify the clustering variable. Rows with the same value of this variable are allowed to be dependent, while rows with different values are assumed to be independent. Typically, cluster will be a study identifier.</p><p>Within the same cluster, there may be different subgroups with no overlap of subjects across subgroups. Argument subgroup can be used to distinguish such subgroups. Rows with the same value of this variable within a cluster are allowed to be dependent, while rows with different values are assumed to be independent even if they come from the same cluster. Therefore, from hereon, &#x27;cluster&#x27; really refers to the combination of cluster and subgroup.</p><p>Multiple estimates belonging to the same cluster may be dependent due to a variety of reasons:</p><p>1. The same construct of interest (e.g., severity of depression) may have been measured using different scales or instruments within a study (e.g., using the Beck Depression Inventory (BDI) and the Hamilton Depression Rating Scale (HDRS)) based on which multiple effect size estimates can be computed for the same group of subjects (e.g., contrasting a treatment versus a control group with respect to each scale). In this case, we have multiple estimates that are different &#x27;observations&#x27; of the effect with respect to the same type of construct.</p><p>Argument obs is then used to distinguish different effect size estimates corresponding to the same construct. If obs is specified, then argument rho must also be used to specify the degree of correlation among the sampling errors of the different estimates. Since this correlation is typically unknown, the correlation among the various scales (or a rough &#x27;guestimate&#x27; thereof) can be used as a proxy (i.e., the (typical) correlation between BDI and HDRS measurements).</p><p>One can also pass an entire correlation matrix via rho to specify, for each possible pair of obs values, the corresponding correlation.</p><p>2. Multiple types of constructs (or more generally, types of response/dependent variables) may have been measured in the same group of subjects (e.g., severity of depression as measured with the Beck Depression Inventory (BDI) and severity of anxiety as measured with the State-Trait Anxiety Inventory (STAI)). If this is of interest for a meta-analysis, effect size estimates can then be computed with respect to each &#x27;type&#x27; of construct.</p><p>Argument type is then used to distinguish estimates corresponding to these different types of constructs. If type is specified, then argument rho must also be used to specify the degree of correlation among the sampling errors of estimates belonging to these different types. As above, the correlation among the various scales is typically used here as a proxy (i.e., the (typical) correlation between BDI and STAI measurements).</p><p>One can also pass an entire correlation matrix via rho to specify, for each possible pair of type values, the corresponding correlation. The labels of the matrix must then correspond to the unique values of the type variable.</p><p>3. If there are multiple types of constructs, multiple scales or instruments may also have been used (in at least some of the studies) to measure the same construct and hence there may again be multiple effect size estimates that are &#x27;observations&#x27; of the same type of construct. Arguments type and obs should then be used together to specify the various construct types and observations thereof. In this case, argument rho must be a list of two values, the first to specify the within-construct correlation and the second to specify the between-construct correlation. One can also give a list with two elements for rho, the first element being either a scalar or an entire labelled correlation matrix (matrix, labels) for the within-construct correlation(s) and the second element being a scalar or an entire labelled correlation matrix for the between-construct correlation(s). As above, any matrices specified must have labels corresponding to the unique values of the obs and/or type variables.</p><p>4. The same construct and scale may have been assessed/used multiple times, allowing the computation of multiple estimates for the same group of subjects at different time points (e.g., right after the end of a treatment, at a short-term follow-up, and at a long-term follow-up). Argument time1 is then used to specify the time points when the estimates were obtained. Argument phi must then also be used to specify the autocorrelation among the sampling errors of two estimates that differ by one unit on the time1 variable. As above, the autocorrelation of the measurements themselves can be used here as a proxy.</p><p>If multiple constructs and/or multiple scales have also been assessed at the various time points, then arguments type and/or obs (together with argument rho) should be used as needed to differentiate estimates corresponding to the different constructs and/or scales.</p><p>5. Many effect size measures (e.g., raw or standardized mean differences, log-transformed ratios of means, log risk/odds ratios and risk differences) reflect the difference between two conditions (i.e., a contrast). Within a study, there may be more than two conditions, allowing the computation of multiple such contrasts (e.g., treatment A versus a control condition and treatment B versus the same control condition) and hence corresponding effect size estimates. The reuse of information from the &#x27;shared&#x27; condition (in this example, the control condition) then induces correlation among the estimates.</p><p>To account for this, arguments grp1 and grp2 should be used to specify (within each cluster) which two groups were compared in the computation of each estimate (e.g., in the example above, the coding could be grp1=[2,3] and grp2=[1,1]; whether numbers or strings are used as identifiers is irrelevant).</p><p>The degree of correlation between two contrast-type effect size estimates that is induced by the use of a shared condition is a function of the size of the groups involved in the computation of the two estimates (or, more generally, the inverse-sampling variance weights of the condition-specific outcomes). By default, the group sizes (weights) are assumed to be identical across conditions, which implies a correlation of 0.5. If the group sizes (weights) are known, they can be specified via arguments w1 and w2 (in which case this information is used by the function to calculate a more accurate estimate of the correlation induced by the shared condition).</p><p>Moreover, a contrast-type effect size estimate can be based on a between- or a within-subjects design. When at least one or more of the contrast-type effect size estimates are based on a within-subjects design, then time1 and time2 should be used in combination with grp1 and grp2 to specify for each estimate the group(s) and time point(s) involved.</p><p>For example, grp1=[2,3] and grp2=[1,1] as above in combination with time1=[1,1] and time2=[1,1] would imply a between-subjects design involving three groups where two estimates were computed contrasting groups 2 and 3 versus group 1 at a single time point. On the other hand, grp1=[1,1] and grp2=[1,1] in combination with time1=[2,3] and time2=[1,1] would imply a within-subjects design where two estimates were computed contrasting time points 2 and 3 versus time point 1 in a single group. Argument phi is then used as above to specify the autocorrelation of the measurements within groups (i.e., for the within-subjects design above, it would be the autocorrelation between time points 2 and 1 or equivalently, between time points 3 and 2).</p><p>All of the arguments above can be specified together to account for a fairly wide variety of dependency types.</p><h3 class="rd-sub">Using the rvars Argument</h3><p>The function also provides an alternative approach for constructing the variance-covariance matrix using the rvars argument. Here, one must specify the names of the columns in data that correspond to the correlation matrices of the studies, as a list of strings (e.g., [&quot;r1&quot;, &quot;r2&quot;, &quot;r3&quot;]).</p><p>In particular, let $k_i$ denote the number of rows corresponding to the $i$th cluster. Then the values of the first $k_i$ variables from rvars are used to construct the correlation matrix and, together with the sampling variances (specified via vi), the variance-covariance matrix. Say there are three studies, the first with two correlated estimates, the second with a single estimate, and the third with four correlated estimates. Then the data structure should look like this:</p><p>study  yi  vi  r1  r2  r3  r4<br>
=============================<br>
    1   .   .   1  NA  NA  NA<br>
    1   .   .  .6   1  NA  NA<br>
-----------------------------<br>
    2   .   .   1  NA  NA  NA<br>
-----------------------------<br>
    3   .   .   1  NA  NA  NA<br>
    3   .   .  .8   1  NA  NA<br>
    3   .   .  .5  .5   1  NA<br>
    3   .   .  .5  .5  .8   1<br>
=============================</p><p>with rvars=[&quot;r1&quot;, &quot;r2&quot;, &quot;r3&quot;, &quot;r4&quot;]. If the rvars variables are a consecutive set of columns in the data frame (as above), then one can use the shorthand notation rvars=&quot;r1:r4&quot;, so r1 denotes the first and r4 the last variable in the set. Note that only the lower triangular part of the submatrices defined by the rvars variables is used. Also, it is important that the rows in the dataset corresponding to a particular study are in consecutive order as shown above.</p><p>There must be as many variables specified via rvars as the number of rows in the largest cluster (in smaller clusters, the non-relevant variables can be set to missing; see above).</p>
```

## Value

```{raw} html
<p>A $k \times k$ variance-covariance matrix (given as a sparse matrix when <code>sparse=TRUE</code>), where $k$ denotes the length of the <code>vi</code> variable (i.e., the number of rows in the dataset). When not given as a sparse matrix, the object has class <code>&quot;vcovmat&quot;</code>. See <code>methods.vcovmat</code> for some method functions for such objects.</p>
```

## Note

```{raw} html
<p>Depending on the data structure, the specified variables, and the specified values for rho and/or phi, it is possible that the constructed variance-covariance matrix is not positive definite within one or more clusters (this is checked when checkpd is true, which is the default). If such non-positive definite submatrices are found, the reasons for this should be carefully checked since this might indicate misapplication of the function and/or the specification of implausible values for rho and/or phi.</p><p>When setting nearpd to true, the nearest positive definite correlation matrix (as computed by the nearPD function of the R package Matrix) is used for variance-covariance submatrices that are not positive definite. This should only be used cautiously and after understanding why these matrices are not positive definite.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>) with some tweaks to speed up the computations by James Pustejovsky (pustejovsky@wisc.edu, <a href="https://jepusto.com">https://jepusto.com</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="rcalc.html"><code>rcalc</code></a>: covariance matrix of dependent correlation coefficients</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/vcalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import vcalc, blsplit

def cov2cor(x):
    x = np.asarray(x, dtype=float)
    d = np.sqrt(np.diag(x))
    r = x / np.outer(d, d)
    np.fill_diagonal(r, 1.0)
    return r

def head(d, n):
    return {k: np.asarray(v)[:n] for k, v in d.items()}

def asint(d, k):
    try:
        d[k] = np.asarray(d[k], dtype=float).astype(int)    # numeric ids -> int, so that blsplit() labels are "1", "2", ...
    except (ValueError, TypeError):
        pass

############################################################################
### see help(dat.assink2016) for further details on this dataset
dat = load_dataset("dat.assink2016")
asint(dat, "study")
print(head(dat, 9))

### assume that the effect size estimates within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)

m = np.isin(dat["study"], [1, 2])
### show part of V matrix for studies 1 and 2
print(np.round(V[np.ix_(m, m)], 4))

### or show as list of matrices
print(blsplit(V, dat["study"], np.round, [4]))   # Python: extra arguments of fun go in a list

### use a correlation of 0.7 for estimates corresponding to the same type of
### delinquent behavior and a correlation of 0.5 for estimates corresponding
### to different types of delinquent behavior
V = vcalc("vi", cluster="study", type="deltype", obs="esid", data=dat, rho=[0.7, 0.5])
print({"16": np.round(blsplit(V, dat["study"], np.round, [3])["16"], 3)})

### examine the correlation matrix for study 16
print(blsplit(V, dat["study"], cov2cor))

############################################################################
### see help(dat.ishak2007) for further details on this dataset
w = load_dataset("dat.ishak2007")
print(head(w, 5))

### create long format dataset (R: reshape(direction="long") then order by study, time)
rows = []
for i in range(len(w["study"])):
    for t in (1, 2, 3, 4):
        rows.append((w["study"][i], t, float(w["y%di" % t][i]), float(w["v%di" % t][i]), w["mdur"][i], w["mbase"][i]))
rows.sort(key=lambda r: (str(r[0]).lower(), str(r[0]), r[1]))
### remove missing measurement occasions from dat
rows = [r for r in rows if not np.isnan(r[2])]
dat = {"study": np.array([r[0] for r in rows], dtype=object), "time": np.array([r[1] for r in rows], dtype=float),
       "yi": np.array([r[2] for r in rows]), "vi": np.array([r[3] for r in rows]),
       "mdur": np.array([r[4] for r in rows]), "mbase": np.array([r[5] for r in rows])}
### show the data for the first 5 studies
print(head(dat, 8))

### construct the full (block diagonal) V matrix with an AR(1) structure
### assuming an autocorrelation of 0.97 as estimated by Ishak et al. (2007)
V = vcalc("vi", cluster="study", time1="time", phi=0.97, data=dat)
print(V[:8, :8])
print(cov2cor(V[:8, :8]))

### or show as a list of matrices
print(blsplit(V, dat["study"]))
print(blsplit(V, dat["study"], cov2cor))

############################################################################
### see help(dat.kalaian1996) for further details on this dataset
dat = load_dataset("dat.kalaian1996")
asint(dat, "study")
print(head(dat, 12))

### construct the variance-covariance matrix assuming rho = 0.66 for effect size
### estimates corresponding to the 'verbal' and 'math' outcome types
V = vcalc("vi", cluster="study", type="outcome", data=dat, rho=0.66)
print(np.round(V[:12, :12], 4))

############################################################################
### see help(dat.berkey1998) for further details on this dataset
dat = load_dataset("dat.berkey1998")

### variables v1i and v2i correspond to the 2x2 var-cov matrices of the studies;
### so use these variables to construct the V matrix (note: since v1i and v2i are
### var-cov matrices and not correlation matrices, set vi=1 for all rows)
V = vcalc(1, cluster="author", rvars=["v1i", "v2i"], data=dat)
print(V)
print(np.round(cov2cor(V), 2))

### or show as a list of matrices
print(blsplit(V, dat["author"], lambda x: np.round(cov2cor(x), 2)))

asint(dat, "trial")
### construct the variance-covariance matrix assuming rho = 0.4 for effect size
### estimates corresponding to the 'PD' and 'AL' outcome types
V = vcalc("vi", cluster="trial", type="outcome", data=dat, rho=0.4)
print(np.round(V, 4))
print(cov2cor(V))

############################################################################
### see help(dat.knapp2017) for further details on this dataset
dat = load_dataset("dat.knapp2017")
asint(dat, "study")
print(dat)

def isna(v):
    return v is None or (isinstance(v, float) and np.isnan(v))

def codes(vals):   # Python: mimics as.integer(factor(x)), NA stays NA
    lv = sorted({v for v in vals if not isna(v)}, key=lambda v: v.lower() if isinstance(v, str) else v)
    return [np.nan if isna(v) else lv.index(v) + 1 for v in vals]

### create variable that indicates the task and difficulty combination as increasing integers
td = np.empty(len(dat["study"]), dtype=object)
for s in np.unique(dat["study"]):
    idx = np.where(dat["study"] == s)[0]
    tk = codes([dat["task"][i] for i in idx])
    df = codes([dat["difficulty"][i] for i in idx])
    for j, i in enumerate(idx):
        d = 1 if np.isnan(df[j]) else int(df[j])
        td[i] = "%d.%d" % (int(tk[j]), d)
dat["task.diff"] = td

### construct correlation matrix for two tasks with four different difficulties where the
### correlation is 0.4 for different difficulties of the same task, 0.7 for the same
### difficulty of different tasks, and 0.28 for different difficulties of different tasks
R = np.full((8, 8), 0.4)
R[4:8, 0:4] = 0.28; R[0:4, 4:8] = 0.28
for i in range(4):
    R[i, 4 + i] = 0.7; R[4 + i, i] = 0.7
np.fill_diagonal(R, 1.0)
labs = ["%d.%d" % (a, b) for a in (1, 2) for b in (1, 2, 3, 4)]   # Python: stands in for rownames(R) <- colnames(R) <- ...
print(R)

### construct an approximate V matrix accounting for the use of shared groups and
### for correlations among tasks/difficulties as specified in the R matrix above
V = vcalc("vi", cluster="study", grp1="group1", grp2="group2", w1="n_sz", w2="n_hc",
          obs="task.diff", rho=(R, labs), data=dat)
Vs = list(blsplit(V, dat["study"]).values())
print(cov2cor(Vs[2]))   # study with multiple SZ groups and a single HC group
print(cov2cor(Vs[5]))   # study with two task types and multiple difficulties
print(cov2cor(Vs[11]))  # study with multiple difficulties for the same task
print(cov2cor(Vs[23]))  # study with separate rows for males and females
print(cov2cor(Vs[28]))  # study with separate rows for three genotypes
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (549 lines, click to show)</summary><pre class="out">{&#x27;study&#x27;: array([1, 1, 1, 1, 1, 1, 2, 2, 2]), &#x27;esid&#x27;: array([1, 2, 3, 4, 5, 6, 1, 2, 3]), &#x27;id&#x27;: array([1, 2, 3, 4, 5, 6, 7, 8, 9]), &#x27;yi&#x27;: array([ 0.9066,  0.4295,  0.2679,  0.2078,  0.0526, -0.0507,  0.5117,
        0.4738,  0.3544]), &#x27;vi&#x27;: array([0.074 , 0.0398, 0.0481, 0.0239, 0.0331, 0.0886, 0.0115, 0.0076,
       0.0065]), &#x27;pubstatus&#x27;: array([1, 1, 1, 1, 1, 1, 1, 1, 1]), &#x27;year&#x27;: array([4.5, 4.5, 4.5, 4.5, 4.5, 4.5, 1.5, 1.5, 1.5]), &#x27;deltype&#x27;: array([&#x27;general&#x27;, &#x27;general&#x27;, &#x27;general&#x27;, &#x27;general&#x27;, &#x27;general&#x27;, &#x27;general&#x27;,
       &#x27;general&#x27;, &#x27;general&#x27;, &#x27;general&#x27;], dtype=object)}
[[0.074  0.0326 0.0358 0.0252 0.0297 0.0486 0.     0.     0.    ]
 [0.0326 0.0398 0.0263 0.0185 0.0218 0.0356 0.     0.     0.    ]
 [0.0358 0.0263 0.0481 0.0203 0.0239 0.0392 0.     0.     0.    ]
 [0.0252 0.0185 0.0203 0.0239 0.0169 0.0276 0.     0.     0.    ]
 [0.0297 0.0218 0.0239 0.0169 0.0331 0.0325 0.     0.     0.    ]
 [0.0486 0.0356 0.0392 0.0276 0.0325 0.0886 0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0115 0.0056 0.0052]
 [0.     0.     0.     0.     0.     0.     0.0056 0.0076 0.0042]
 [0.     0.     0.     0.     0.     0.     0.0052 0.0042 0.0065]]
{&#x27;1&#x27;: array([[0.074 , 0.0326, 0.0358, 0.0252, 0.0297, 0.0486],
       [0.0326, 0.0398, 0.0263, 0.0185, 0.0218, 0.0356],
       [0.0358, 0.0263, 0.0481, 0.0203, 0.0239, 0.0392],
       [0.0252, 0.0185, 0.0203, 0.0239, 0.0169, 0.0276],
       [0.0297, 0.0218, 0.0239, 0.0169, 0.0331, 0.0325],
       [0.0486, 0.0356, 0.0392, 0.0276, 0.0325, 0.0886]]), &#x27;2&#x27;: array([[0.0115, 0.0056, 0.0052],
       [0.0056, 0.0076, 0.0042],
       [0.0052, 0.0042, 0.0065]]), &#x27;3&#x27;: array([[0.3325, 0.1918, 0.1797, 0.2329, 0.1182, 0.1429, 0.1357, 0.1936,
        0.1334, 0.16  ],
       [0.1918, 0.3073, 0.1727, 0.2239, 0.1136, 0.1374, 0.1304, 0.1861,
        0.1283, 0.1538],
       [0.1797, 0.1727, 0.2697, 0.2098, 0.1064, 0.1287, 0.1222, 0.1744,
        0.1202, 0.1441],
       [0.2329, 0.2239, 0.2098, 0.4533, 0.138 , 0.1669, 0.1584, 0.2261,
        0.1558, 0.1868],
       [0.1182, 0.1136, 0.1064, 0.138 , 0.1167, 0.0847, 0.0804, 0.1147,
        0.079 , 0.0948],
       [0.1429, 0.1374, 0.1287, 0.1669, 0.0847, 0.1706, 0.0972, 0.1387,
        0.0956, 0.1146],
       [0.1357, 0.1304, 0.1222, 0.1584, 0.0804, 0.0972, 0.1538, 0.1317,
        0.0907, 0.1088],
       [0.1936, 0.1861, 0.1744, 0.2261, 0.1147, 0.1387, 0.1317, 0.3132,
        0.1295, 0.1553],
       [0.1334, 0.1283, 0.1202, 0.1558, 0.079 , 0.0956, 0.0907, 0.1295,
        0.1487, 0.107 ],
       [0.16  , 0.1538, 0.1441, 0.1868, 0.0948, 0.1146, 0.1088, 0.1553,
        0.107 , 0.2139]]), &#x27;4&#x27;: array([[0.0331]]), &#x27;5&#x27;: array([[0.1384]]), &#x27;6&#x27;: array([[0.0477, 0.0278, 0.0779, 0.0361, 0.0232],
       [0.0278, 0.0449, 0.0756, 0.035 , 0.0225],
       [0.0779, 0.0756, 0.3533, 0.0982, 0.0632],
       [0.0361, 0.035 , 0.0982, 0.0758, 0.0293],
       [0.0232, 0.0225, 0.0632, 0.0293, 0.0314]]), &#x27;7&#x27;: array([[0.0729, 0.0462, 0.0605, 0.0497, 0.0596, 0.0447],
       [0.0462, 0.0815, 0.064 , 0.0526, 0.0631, 0.0473],
       [0.0605, 0.064 , 0.1394, 0.0688, 0.0825, 0.0619],
       [0.0497, 0.0526, 0.0688, 0.0943, 0.0678, 0.0509],
       [0.0596, 0.0631, 0.0825, 0.0678, 0.1355, 0.061 ],
       [0.0447, 0.0473, 0.0619, 0.0509, 0.061 , 0.0763]]), &#x27;8&#x27;: array([[0.0199]]), &#x27;9&#x27;: array([[0.0331, 0.0203],
       [0.0203, 0.0346]]), &#x27;10&#x27;: array([[0.0278, 0.0136, 0.0181, 0.0247, 0.0113],
       [0.0136, 0.0185, 0.0148, 0.0202, 0.0092],
       [0.0181, 0.0148, 0.0328, 0.0269, 0.0122],
       [0.0247, 0.0202, 0.0269, 0.0612, 0.0167],
       [0.0113, 0.0092, 0.0122, 0.0167, 0.0127]]), &#x27;11&#x27;: array([[0.1226, 0.0736, 0.1033, 0.061 , 0.0587, 0.0565, 0.0556, 0.0432,
        0.0541, 0.0642, 0.0416, 0.0413, 0.0415, 0.041 , 0.0854, 0.0509,
        0.0413, 0.0628, 0.0838, 0.0393, 0.0395, 0.0395],
       [0.0736, 0.1226, 0.1033, 0.061 , 0.0587, 0.0565, 0.0556, 0.0432,
        0.0541, 0.0642, 0.0416, 0.0413, 0.0415, 0.041 , 0.0854, 0.0509,
        0.0413, 0.0628, 0.0838, 0.0393, 0.0395, 0.0395],
       [0.1033, 0.1033, 0.2416, 0.0857, 0.0824, 0.0793, 0.0781, 0.0606,
        0.0759, 0.0902, 0.0584, 0.058 , 0.0583, 0.0575, 0.1198, 0.0714,
        0.0579, 0.0881, 0.1176, 0.0552, 0.0554, 0.0554],
       [0.061 , 0.061 , 0.0857, 0.0844, 0.0487, 0.0469, 0.0462, 0.0358,
        0.0449, 0.0533, 0.0345, 0.0343, 0.0345, 0.034 , 0.0708, 0.0422,
        0.0342, 0.0521, 0.0695, 0.0326, 0.0327, 0.0327],
       [0.0587, 0.0587, 0.0824, 0.0487, 0.078 , 0.0451, 0.0444, 0.0344,
        0.0431, 0.0512, 0.0332, 0.033 , 0.0331, 0.0327, 0.0681, 0.0406,
        0.0329, 0.0501, 0.0668, 0.0313, 0.0315, 0.0315],
       [0.0565, 0.0565, 0.0793, 0.0469, 0.0451, 0.0723, 0.0427, 0.0331,
        0.0415, 0.0493, 0.0319, 0.0317, 0.0319, 0.0314, 0.0656, 0.0391,
        0.0317, 0.0482, 0.0644, 0.0302, 0.0303, 0.0303],
       [0.0556, 0.0556, 0.0781, 0.0462, 0.0444, 0.0427, 0.0701, 0.0326,
        0.0409, 0.0486, 0.0315, 0.0313, 0.0314, 0.031 , 0.0645, 0.0385,
        0.0312, 0.0475, 0.0634, 0.0297, 0.0298, 0.0298],
       [0.0432, 0.0432, 0.0606, 0.0358, 0.0344, 0.0331, 0.0326, 0.0422,
        0.0317, 0.0377, 0.0244, 0.0242, 0.0244, 0.024 , 0.0501, 0.0298,
        0.0242, 0.0368, 0.0492, 0.0231, 0.0232, 0.0232],
       [0.0541, 0.0541, 0.0759, 0.0449, 0.0431, 0.0415, 0.0409, 0.0317,
        0.0663, 0.0472, 0.0306, 0.0304, 0.0305, 0.0301, 0.0628, 0.0374,
        0.0304, 0.0462, 0.0616, 0.0289, 0.029 , 0.029 ],
       [0.0642, 0.0642, 0.0902, 0.0533, 0.0512, 0.0493, 0.0486, 0.0377,
        0.0472, 0.0935, 0.0363, 0.0361, 0.0363, 0.0358, 0.0745, 0.0444,
        0.036 , 0.0548, 0.0732, 0.0343, 0.0345, 0.0345],
       [0.0416, 0.0416, 0.0584, 0.0345, 0.0332, 0.0319, 0.0315, 0.0244,
        0.0306, 0.0363, 0.0392, 0.0234, 0.0235, 0.0232, 0.0483, 0.0288,
        0.0233, 0.0355, 0.0474, 0.0222, 0.0223, 0.0223],
       [0.0413, 0.0413, 0.058 , 0.0343, 0.033 , 0.0317, 0.0313, 0.0242,
        0.0304, 0.0361, 0.0234, 0.0387, 0.0233, 0.023 , 0.048 , 0.0286,
        0.0232, 0.0353, 0.0471, 0.0221, 0.0222, 0.0222],
       [0.0415, 0.0415, 0.0583, 0.0345, 0.0331, 0.0319, 0.0314, 0.0244,
        0.0305, 0.0363, 0.0235, 0.0233, 0.0391, 0.0231, 0.0482, 0.0287,
        0.0233, 0.0355, 0.0473, 0.0222, 0.0223, 0.0223],
       [0.041 , 0.041 , 0.0575, 0.034 , 0.0327, 0.0314, 0.031 , 0.024 ,
        0.0301, 0.0358, 0.0232, 0.023 , 0.0231, 0.038 , 0.0475, 0.0283,
        0.023 , 0.035 , 0.0467, 0.0219, 0.022 , 0.022 ],
       [0.0854, 0.0854, 0.1198, 0.0708, 0.0681, 0.0656, 0.0645, 0.0501,
        0.0628, 0.0745, 0.0483, 0.048 , 0.0482, 0.0475, 0.1651, 0.059 ,
        0.0479, 0.0729, 0.0972, 0.0456, 0.0458, 0.0458],
       [0.0509, 0.0509, 0.0714, 0.0422, 0.0406, 0.0391, 0.0385, 0.0298,
        0.0374, 0.0444, 0.0288, 0.0286, 0.0287, 0.0283, 0.059 , 0.0586,
        0.0285, 0.0434, 0.0579, 0.0272, 0.0273, 0.0273],
       [0.0413, 0.0413, 0.0579, 0.0342, 0.0329, 0.0317, 0.0312, 0.0242,
        0.0304, 0.036 , 0.0233, 0.0232, 0.0233, 0.023 , 0.0479, 0.0285,
        0.0386, 0.0352, 0.047 , 0.0221, 0.0221, 0.0221],
       [0.0628, 0.0628, 0.0881, 0.0521, 0.0501, 0.0482, 0.0475, 0.0368,
        0.0462, 0.0548, 0.0355, 0.0353, 0.0355, 0.035 , 0.0729, 0.0434,
        0.0352, 0.0893, 0.0715, 0.0335, 0.0337, 0.0337],
       [0.0838, 0.0838, 0.1176, 0.0695, 0.0668, 0.0644, 0.0634, 0.0492,
        0.0616, 0.0732, 0.0474, 0.0471, 0.0473, 0.0467, 0.0972, 0.0579,
        0.047 , 0.0715, 0.1591, 0.0448, 0.045 , 0.045 ],
       [0.0393, 0.0393, 0.0552, 0.0326, 0.0313, 0.0302, 0.0297, 0.0231,
        0.0289, 0.0343, 0.0222, 0.0221, 0.0222, 0.0219, 0.0456, 0.0272,
        0.0221, 0.0335, 0.0448, 0.035 , 0.0211, 0.0211],
       [0.0395, 0.0395, 0.0554, 0.0327, 0.0315, 0.0303, 0.0298, 0.0232,
        0.029 , 0.0345, 0.0223, 0.0222, 0.0223, 0.022 , 0.0458, 0.0273,
        0.0221, 0.0337, 0.045 , 0.0211, 0.0353, 0.0212],
       [0.0395, 0.0395, 0.0554, 0.0327, 0.0315, 0.0303, 0.0298, 0.0232,
        0.029 , 0.0345, 0.0223, 0.0222, 0.0223, 0.022 , 0.0458, 0.0273,
        0.0221, 0.0337, 0.045 , 0.0211, 0.0212, 0.0353]]), &#x27;12&#x27;: array([[0.0041, 0.0025, 0.0025, 0.0025, 0.0025],
       [0.0025, 0.0042, 0.0025, 0.0025, 0.0025],
       [0.0025, 0.0025, 0.0041, 0.0025, 0.0025],
       [0.0025, 0.0025, 0.0025, 0.0042, 0.0025],
       [0.0025, 0.0025, 0.0025, 0.0025, 0.0041]]), &#x27;13&#x27;: array([[0.0138, 0.0082],
       [0.0082, 0.0137]]), &#x27;14&#x27;: array([[0.01  , 0.0046, 0.003 , 0.0034, 0.0169, 0.008 ],
       [0.0046, 0.0059, 0.0023, 0.0026, 0.0129, 0.0062],
       [0.003 , 0.0023, 0.0025, 0.0017, 0.0084, 0.004 ],
       [0.0034, 0.0026, 0.0017, 0.0032, 0.0095, 0.0045],
       [0.0169, 0.0129, 0.0084, 0.0095, 0.0789, 0.0225],
       [0.008 , 0.0062, 0.004 , 0.0045, 0.0225, 0.0179]]), &#x27;15&#x27;: array([[0.1537, 0.1136, 0.0962],
       [0.1136, 0.2334, 0.1186],
       [0.0962, 0.1186, 0.1674]]), &#x27;16&#x27;: array([[0.0914, 0.0537, 0.033 , 0.0532, 0.0363, 0.0473, 0.0651, 0.0331,
        0.0412, 0.0358, 0.0467, 0.0516, 0.0468, 0.057 , 0.0334, 0.0379],
       [0.0537, 0.0875, 0.0322, 0.0521, 0.0355, 0.0463, 0.0637, 0.0323,
        0.0404, 0.035 , 0.0457, 0.0505, 0.0458, 0.0558, 0.0327, 0.0371],
       [0.033 , 0.0322, 0.033 , 0.032 , 0.0218, 0.0284, 0.0391, 0.0199,
        0.0248, 0.0215, 0.0281, 0.031 , 0.0281, 0.0343, 0.0201, 0.0228],
       [0.0532, 0.0521, 0.032 , 0.0861, 0.0352, 0.0459, 0.0632, 0.0321,
        0.04  , 0.0348, 0.0454, 0.0501, 0.0455, 0.0553, 0.0325, 0.0368],
       [0.0363, 0.0355, 0.0218, 0.0352, 0.04  , 0.0313, 0.043 , 0.0219,
        0.0273, 0.0237, 0.0309, 0.0341, 0.031 , 0.0377, 0.0221, 0.0251],
       [0.0473, 0.0463, 0.0284, 0.0459, 0.0313, 0.068 , 0.0561, 0.0285,
        0.0356, 0.0309, 0.0403, 0.0445, 0.0404, 0.0492, 0.0288, 0.0327],
       [0.0651, 0.0637, 0.0391, 0.0632, 0.043 , 0.0561, 0.1287, 0.0392,
        0.0489, 0.0425, 0.0555, 0.0612, 0.0556, 0.0677, 0.0397, 0.045 ],
       [0.0331, 0.0323, 0.0199, 0.0321, 0.0219, 0.0285, 0.0392, 0.0332,
        0.0249, 0.0216, 0.0282, 0.0311, 0.0282, 0.0344, 0.0202, 0.0229],
       [0.0412, 0.0404, 0.0248, 0.04  , 0.0273, 0.0356, 0.0489, 0.0249,
        0.0517, 0.0269, 0.0352, 0.0388, 0.0352, 0.0429, 0.0252, 0.0285],
       [0.0358, 0.035 , 0.0215, 0.0348, 0.0237, 0.0309, 0.0425, 0.0216,
        0.0269, 0.039 , 0.0305, 0.0337, 0.0306, 0.0372, 0.0218, 0.0248],
       [0.0467, 0.0457, 0.0281, 0.0454, 0.0309, 0.0403, 0.0555, 0.0282,
        0.0352, 0.0305, 0.0664, 0.044 , 0.0399, 0.0486, 0.0285, 0.0323],
       [0.0516, 0.0505, 0.031 , 0.0501, 0.0341, 0.0445, 0.0612, 0.0311,
        0.0388, 0.0337, 0.044 , 0.0809, 0.0441, 0.0536, 0.0315, 0.0357],
       [0.0468, 0.0458, 0.0281, 0.0455, 0.031 , 0.0404, 0.0556, 0.0282,
        0.0352, 0.0306, 0.0399, 0.0441, 0.0667, 0.0487, 0.0286, 0.0324],
       [0.057 , 0.0558, 0.0343, 0.0553, 0.0377, 0.0492, 0.0677, 0.0344,
        0.0429, 0.0372, 0.0486, 0.0536, 0.0487, 0.0988, 0.0348, 0.0394],
       [0.0334, 0.0327, 0.0201, 0.0325, 0.0221, 0.0288, 0.0397, 0.0202,
        0.0252, 0.0218, 0.0285, 0.0315, 0.0286, 0.0348, 0.034 , 0.0231],
       [0.0379, 0.0371, 0.0228, 0.0368, 0.0251, 0.0327, 0.045 , 0.0229,
        0.0285, 0.0248, 0.0323, 0.0357, 0.0324, 0.0394, 0.0231, 0.0437]]), &#x27;17&#x27;: array([[0.034 , 0.0139, 0.0114, 0.016 , 0.0123, 0.0111],
       [0.0139, 0.0158, 0.0078, 0.0109, 0.0084, 0.0075],
       [0.0114, 0.0078, 0.0107, 0.009 , 0.0069, 0.0062],
       [0.016 , 0.0109, 0.009 , 0.0208, 0.0096, 0.0087],
       [0.0123, 0.0084, 0.0069, 0.0096, 0.0123, 0.0067],
       [0.0111, 0.0075, 0.0062, 0.0087, 0.0067, 0.01  ]])}
{&#x27;16&#x27;: array([[0.091, 0.045, 0.027, 0.044, 0.03 , 0.039, 0.076, 0.028, 0.034,
        0.03 , 0.039, 0.043, 0.039, 0.067, 0.028, 0.032],
       [0.045, 0.087, 0.027, 0.061, 0.03 , 0.039, 0.053, 0.027, 0.047,
        0.041, 0.053, 0.059, 0.053, 0.046, 0.038, 0.043],
       [0.027, 0.027, 0.033, 0.027, 0.025, 0.033, 0.033, 0.023, 0.021,
        0.018, 0.023, 0.026, 0.023, 0.029, 0.017, 0.019],
       [0.044, 0.061, 0.027, 0.086, 0.029, 0.038, 0.053, 0.027, 0.047,
        0.041, 0.053, 0.058, 0.053, 0.046, 0.038, 0.043],
       [0.03 , 0.03 , 0.025, 0.029, 0.04 , 0.037, 0.036, 0.026, 0.023,
        0.02 , 0.026, 0.028, 0.026, 0.031, 0.018, 0.021],
       [0.039, 0.039, 0.033, 0.038, 0.037, 0.068, 0.047, 0.033, 0.03 ,
        0.026, 0.034, 0.037, 0.034, 0.041, 0.024, 0.027],
       [0.076, 0.053, 0.033, 0.053, 0.036, 0.047, 0.129, 0.033, 0.041,
        0.035, 0.046, 0.051, 0.046, 0.079, 0.033, 0.037],
       [0.028, 0.027, 0.023, 0.027, 0.026, 0.033, 0.033, 0.033, 0.021,
        0.018, 0.023, 0.026, 0.024, 0.029, 0.017, 0.019],
       [0.034, 0.047, 0.021, 0.047, 0.023, 0.03 , 0.041, 0.021, 0.052,
        0.031, 0.041, 0.045, 0.041, 0.036, 0.029, 0.033],
       [0.03 , 0.041, 0.018, 0.041, 0.02 , 0.026, 0.035, 0.018, 0.031,
        0.039, 0.036, 0.039, 0.036, 0.031, 0.025, 0.029],
       [0.039, 0.053, 0.023, 0.053, 0.026, 0.034, 0.046, 0.023, 0.041,
        0.036, 0.066, 0.051, 0.047, 0.04 , 0.033, 0.038],
       [0.043, 0.059, 0.026, 0.058, 0.028, 0.037, 0.051, 0.026, 0.045,
        0.039, 0.051, 0.081, 0.051, 0.045, 0.037, 0.042],
       [0.039, 0.053, 0.023, 0.053, 0.026, 0.034, 0.046, 0.024, 0.041,
        0.036, 0.047, 0.051, 0.067, 0.041, 0.033, 0.038],
       [0.067, 0.046, 0.029, 0.046, 0.031, 0.041, 0.079, 0.029, 0.036,
        0.031, 0.04 , 0.045, 0.041, 0.099, 0.029, 0.033],
       [0.028, 0.038, 0.017, 0.038, 0.018, 0.024, 0.033, 0.017, 0.029,
        0.025, 0.033, 0.037, 0.033, 0.029, 0.034, 0.027],
       [0.032, 0.043, 0.019, 0.043, 0.021, 0.027, 0.037, 0.019, 0.033,
        0.029, 0.038, 0.042, 0.038, 0.033, 0.027, 0.044]])}
{&#x27;1&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;2&#x27;: array([[1. , 0.7, 0.7],
       [0.7, 1. , 0.7],
       [0.7, 0.7, 1. ]]), &#x27;3&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;4&#x27;: array([[1.]]), &#x27;5&#x27;: array([[1.]]), &#x27;6&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;7&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;8&#x27;: array([[1.]]), &#x27;9&#x27;: array([[1. , 0.7],
       [0.7, 1. ]]), &#x27;10&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;11&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 1. , 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1. , 0.7, 0.5, 0.5, 0.5,
        0.7, 0.5, 0.7, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 1. , 0.5, 0.5, 0.5,
        0.7, 0.5, 0.7, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 1. , 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 1. , 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 1. ,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.5, 0.5, 0.5,
        1. , 0.5, 0.7, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 1. , 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.7],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.5, 0.5, 0.5,
        0.7, 0.5, 1. , 0.7, 0.5, 0.7, 0.5, 0.5, 0.5],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.5, 0.5, 0.5,
        0.7, 0.5, 0.7, 1. , 0.5, 0.7, 0.5, 0.5, 0.5],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 1. , 0.5, 0.7, 0.7, 0.7],
       [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.5, 0.5, 0.5,
        0.7, 0.5, 0.7, 0.7, 0.5, 1. , 0.5, 0.5, 0.5],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.5, 0.5, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 1. ]]), &#x27;12&#x27;: array([[1. , 0.5, 0.7, 0.7, 0.7],
       [0.5, 1. , 0.5, 0.5, 0.5],
       [0.7, 0.5, 1. , 0.7, 0.7],
       [0.7, 0.5, 0.7, 1. , 0.7],
       [0.7, 0.5, 0.7, 0.7, 1. ]]), &#x27;13&#x27;: array([[1. , 0.7],
       [0.7, 1. ]]), &#x27;14&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. ]]), &#x27;15&#x27;: array([[1. , 0.7, 0.7],
       [0.7, 1. , 0.7],
       [0.7, 0.7, 1. ]]), &#x27;16&#x27;: array([[1. , 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5,
        0.7, 0.5, 0.5],
       [0.5, 1. , 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.5, 1. , 0.5, 0.7, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5],
       [0.5, 0.7, 0.5, 1. , 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.5, 0.7, 0.5, 1. , 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5],
       [0.5, 0.5, 0.7, 0.5, 0.7, 1. , 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5],
       [0.7, 0.5, 0.5, 0.5, 0.5, 0.5, 1. , 0.5, 0.5, 0.5, 0.5, 0.5, 0.5,
        0.7, 0.5, 0.5],
       [0.5, 0.5, 0.7, 0.5, 0.7, 0.7, 0.5, 1. , 0.5, 0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 1. , 0.7, 0.7, 0.7, 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 1. , 0.7, 0.7, 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 1. , 0.7, 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 1. , 0.7,
        0.5, 0.7, 0.7],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7, 1. ,
        0.5, 0.7, 0.7],
       [0.7, 0.5, 0.5, 0.5, 0.5, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5,
        1. , 0.5, 0.5],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7, 0.7,
        0.5, 1. , 0.7],
       [0.5, 0.7, 0.5, 0.7, 0.5, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7, 0.7,
        0.5, 0.7, 1. ]]), &#x27;17&#x27;: array([[1. , 0.7, 0.7, 0.7, 0.7, 0.7],
       [0.7, 1. , 0.7, 0.7, 0.7, 0.7],
       [0.7, 0.7, 1. , 0.7, 0.7, 0.7],
       [0.7, 0.7, 0.7, 1. , 0.7, 0.7],
       [0.7, 0.7, 0.7, 0.7, 1. , 0.7],
       [0.7, 0.7, 0.7, 0.7, 0.7, 1. ]])}
{&#x27;study&#x27;: array([&#x27;Alegret (2001)&#x27;, &#x27;Barichella (2003)&#x27;, &#x27;Berney (2002)&#x27;,
       &#x27;Burchiel (1999)&#x27;, &#x27;Chen (2003)&#x27;], dtype=object), &#x27;y1i&#x27;: array([-33.4, -20. , -21.1, -20. ,   nan]), &#x27;v1i&#x27;: array([14.3,  7.3,  7.3,  8. ,  nan]), &#x27;y2i&#x27;: array([  nan,   nan,   nan, -20. , -32.9]), &#x27;v2i&#x27;: array([ nan,  nan,  nan,   8., 125.]), &#x27;y3i&#x27;: array([ nan, -30.,  nan, -18.,  nan]), &#x27;v3i&#x27;: array([nan, 5.7, nan, 5. , nan]), &#x27;y4i&#x27;: array([nan, nan, nan, nan, nan]), &#x27;v4i&#x27;: array([nan, nan, nan, nan, nan]), &#x27;mdur&#x27;: array([16.1, 13.5, 13.6, 13.6, 12.1]), &#x27;mbase&#x27;: array([53.6, 45.3, 45.6, 48. , 65.7])}
{&#x27;study&#x27;: array([&#x27;Alegret (2001)&#x27;, &#x27;Barichella (2003)&#x27;, &#x27;Barichella (2003)&#x27;,
       &#x27;Berney (2002)&#x27;, &#x27;Burchiel (1999)&#x27;, &#x27;Burchiel (1999)&#x27;,
       &#x27;Burchiel (1999)&#x27;, &#x27;Chen (2003)&#x27;], dtype=object), &#x27;time&#x27;: array([1., 1., 3., 1., 1., 2., 3., 2.]), &#x27;yi&#x27;: array([-33.4, -20. , -30. , -21.1, -20. , -20. , -18. , -32.9]), &#x27;vi&#x27;: array([ 14.3,   7.3,   5.7,   7.3,   8. ,   8. ,   5. , 125. ]), &#x27;mdur&#x27;: array([16.1, 13.5, 13.5, 13.6, 13.6, 13.6, 13.6, 12.1]), &#x27;mbase&#x27;: array([53.6, 45.3, 45.3, 45.6, 48. , 48. , 48. , 65.7])}
[[ 14.3          0.           0.           0.           0.
    0.           0.           0.        ]
 [  0.           7.3          6.06935201   0.           0.
    0.           0.           0.        ]
 [  0.           6.06935201   5.7          0.           0.
    0.           0.           0.        ]
 [  0.           0.           0.           7.3          0.
    0.           0.           0.        ]
 [  0.           0.           0.           0.           8.
    7.76         5.9507741    0.        ]
 [  0.           0.           0.           0.           7.76
    8.           6.13481866   0.        ]
 [  0.           0.           0.           0.           5.9507741
    6.13481866   5.           0.        ]
 [  0.           0.           0.           0.           0.
    0.           0.         125.        ]]
[[1.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.     1.     0.9409 0.     0.     0.     0.     0.    ]
 [0.     0.9409 1.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.     1.     0.     0.     0.     0.    ]
 [0.     0.     0.     0.     1.     0.97   0.9409 0.    ]
 [0.     0.     0.     0.     0.97   1.     0.97   0.    ]
 [0.     0.     0.     0.     0.9409 0.97   1.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     1.    ]]
{&#x27;Alegret (2001)&#x27;: array([[14.3]]), &#x27;Barichella (2003)&#x27;: array([[7.3       , 6.06935201],
       [6.06935201, 5.7       ]]), &#x27;Berney (2002)&#x27;: array([[7.3]]), &#x27;Burchiel (1999)&#x27;: array([[8.        , 7.76      , 5.9507741 ],
       [7.76      , 8.        , 6.13481866],
       [5.9507741 , 6.13481866, 5.        ]]), &#x27;Chen (2003)&#x27;: array([[125.]]), &#x27;DBS for PD Study Grp. (2001)&#x27;: array([[4.2       , 4.26358863],
       [4.26358863, 4.6       ]]), &#x27;Dujardin (2001)&#x27;: array([[ 88.2       , 115.45015535],
       [115.45015535, 170.7       ]]), &#x27;Esselink (2004)&#x27;: array([[17.]]), &#x27;Funkiewiez (2003)&#x27;: array([[5.]]), &#x27;Herzog (2003)&#x27;: array([[ 6.8       ,  8.38923834,  9.62849225],
       [ 8.38923834, 11.        , 12.62491426],
       [ 9.62849225, 12.62491426, 15.4       ]]), &#x27;Iansek (2002)&#x27;: array([[41.]]), &#x27;Just (2002)&#x27;: array([[22.4      , 20.8367199],
       [20.8367199, 20.6      ]]), &#x27;Kleiner-Fisman (1999)&#x27;: array([[ 8.2       , 10.01498577],
       [10.01498577, 13.        ]]), &#x27;Krack (2003)&#x27;: array([[5.8       , 5.76966567],
       [5.76966567, 6.1       ]]), &#x27;Krause (2001)&#x27;: array([[3.8    , 3.686  , 3.57542],
       [3.686  , 3.8    , 3.686  ],
       [3.57542, 3.686  , 3.8    ]]), &#x27;Krause (2004)&#x27;: array([[13.        , 13.72472878],
       [13.72472878, 15.4       ]]), &#x27;Kumar (1998)&#x27;: array([[27.3]]), &#x27;Lagrange (2002)&#x27;: array([[10.7]]), &#x27;Limousin (1998)&#x27;: array([[2.6       , 2.21194032, 2.14558211],
       [2.21194032, 2.        , 1.94      ],
       [2.14558211, 1.94      , 2.        ]]), &#x27;Linazasoro (2003)&#x27;: array([[25.3]]), &#x27;Lopiano (2001)&#x27;: array([[20.1]]), &#x27;Macia (2004)&#x27;: array([[21.2]]), &#x27;Martinez-Martin (2002)&#x27;: array([[18.]]), &#x27;Molinuevo (2000)&#x27;: array([[16.3]]), &#x27;Moro (1999)&#x27;: array([[38.1       , 34.34252089, 32.33603776, 33.13719474],
       [34.34252089, 32.9       , 30.97779705, 31.74530229],
       [32.33603776, 30.97779705, 31.        , 31.76805534],
       [33.13719474, 31.74530229, 31.76805534, 34.6       ]]), &#x27;Ostergaard (2002)&#x27;: array([[12.7      , 10.3349203],
       [10.3349203,  9.5      ]]), &#x27;Pahwa (2003)&#x27;: array([[ 5.9       ,  6.04670101,  7.90029065],
       [ 6.04670101,  7.        ,  9.14581926],
       [ 7.90029065,  9.14581926, 12.7       ]]), &#x27;Patel (2003)&#x27;: array([[5.8]]), &#x27;Perozzo (2001)&#x27;: array([[12.4]]), &#x27;Pinter (1999) - Long FU&#x27;: array([[26.5       , 26.08347225],
       [26.08347225, 29.        ]]), &#x27;Pinter (1999) - Short FU&#x27;: array([[19.1]]), &#x27;Rodriguez-Oroz (2000)&#x27;: array([[22.9       , 20.75890652, 18.99639585],
       [20.75890652, 20.        , 18.3019234 ],
       [18.99639585, 18.3019234 , 17.8       ]]), &#x27;Romito (2003)&#x27;: array([[ 9.4       ,  8.77193263,  9.30302236, 10.20481063],
       [ 8.77193263,  8.7       ,  9.22673463, 10.12112795],
       [ 9.30302236,  9.22673463, 10.4       , 11.40812377],
       [10.20481063, 10.12112795, 11.40812377, 13.3       ]]), &#x27;Rousseaux (2004)&#x27;: array([[28.4]]), &#x27;Russman (2004) (21m)&#x27;: array([[20.]]), &#x27;Schneider (2003)&#x27;: array([[27.7]]), &#x27;Seif (2004) (17.5m)&#x27;: array([[20.3]]), &#x27;Simuni (2002)&#x27;: array([[1.6       , 1.59976498, 1.45763601],
       [1.59976498, 1.7       , 1.54896578],
       [1.45763601, 1.54896578, 1.5       ]]), &#x27;Straits-Troster (2000)&#x27;: array([[85.2]]), &#x27;Thobois (2002)&#x27;: array([[15.5       , 15.79194557],
       [15.79194557, 17.1       ]]), &#x27;Troster (2003)&#x27;: array([[9.8]]), &#x27;Valldeoriola (2002)&#x27;: array([[196.        , 187.03236612],
       [187.03236612, 201.6       ]]), &#x27;Vesper (2002)&#x27;: array([[5.5       , 4.25585773],
       [4.25585773, 3.5       ]]), &#x27;Vingerhoets (2002)&#x27;: array([[18.5       , 17.74993986, 17.26493814, 16.0420292 ],
       [17.74993986, 18.1       , 17.6054332 , 16.35840633],
       [17.26493814, 17.6054332 , 18.2       , 16.91085882],
       [16.0420292 , 16.35840633, 16.91085882, 16.7       ]]), &#x27;Volkman (2001)&#x27;: array([[20.9       , 22.78488499],
       [22.78488499, 26.4       ]]), &#x27;Weselburger (2002)&#x27;: array([[40.8]])}
{&#x27;Alegret (2001)&#x27;: array([[1.]]), &#x27;Barichella (2003)&#x27;: array([[1.    , 0.9409],
       [0.9409, 1.    ]]), &#x27;Berney (2002)&#x27;: array([[1.]]), &#x27;Burchiel (1999)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Chen (2003)&#x27;: array([[1.]]), &#x27;DBS for PD Study Grp. (2001)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Dujardin (2001)&#x27;: array([[1.    , 0.9409],
       [0.9409, 1.    ]]), &#x27;Esselink (2004)&#x27;: array([[1.]]), &#x27;Funkiewiez (2003)&#x27;: array([[1.]]), &#x27;Herzog (2003)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Iansek (2002)&#x27;: array([[1.]]), &#x27;Just (2002)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Kleiner-Fisman (1999)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Krack (2003)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Krause (2001)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Krause (2004)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Kumar (1998)&#x27;: array([[1.]]), &#x27;Lagrange (2002)&#x27;: array([[1.]]), &#x27;Limousin (1998)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Linazasoro (2003)&#x27;: array([[1.]]), &#x27;Lopiano (2001)&#x27;: array([[1.]]), &#x27;Macia (2004)&#x27;: array([[1.]]), &#x27;Martinez-Martin (2002)&#x27;: array([[1.]]), &#x27;Molinuevo (2000)&#x27;: array([[1.]]), &#x27;Moro (1999)&#x27;: array([[1.      , 0.97    , 0.9409  , 0.912673],
       [0.97    , 1.      , 0.97    , 0.9409  ],
       [0.9409  , 0.97    , 1.      , 0.97    ],
       [0.912673, 0.9409  , 0.97    , 1.      ]]), &#x27;Ostergaard (2002)&#x27;: array([[1.    , 0.9409],
       [0.9409, 1.    ]]), &#x27;Pahwa (2003)&#x27;: array([[1.      , 0.9409  , 0.912673],
       [0.9409  , 1.      , 0.97    ],
       [0.912673, 0.97    , 1.      ]]), &#x27;Patel (2003)&#x27;: array([[1.]]), &#x27;Perozzo (2001)&#x27;: array([[1.]]), &#x27;Pinter (1999) - Long FU&#x27;: array([[1.    , 0.9409],
       [0.9409, 1.    ]]), &#x27;Pinter (1999) - Short FU&#x27;: array([[1.]]), &#x27;Rodriguez-Oroz (2000)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Romito (2003)&#x27;: array([[1.      , 0.97    , 0.9409  , 0.912673],
       [0.97    , 1.      , 0.97    , 0.9409  ],
       [0.9409  , 0.97    , 1.      , 0.97    ],
       [0.912673, 0.9409  , 0.97    , 1.      ]]), &#x27;Rousseaux (2004)&#x27;: array([[1.]]), &#x27;Russman (2004) (21m)&#x27;: array([[1.]]), &#x27;Schneider (2003)&#x27;: array([[1.]]), &#x27;Seif (2004) (17.5m)&#x27;: array([[1.]]), &#x27;Simuni (2002)&#x27;: array([[1.    , 0.97  , 0.9409],
       [0.97  , 1.    , 0.97  ],
       [0.9409, 0.97  , 1.    ]]), &#x27;Straits-Troster (2000)&#x27;: array([[1.]]), &#x27;Thobois (2002)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Troster (2003)&#x27;: array([[1.]]), &#x27;Valldeoriola (2002)&#x27;: array([[1.    , 0.9409],
       [0.9409, 1.    ]]), &#x27;Vesper (2002)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Vingerhoets (2002)&#x27;: array([[1.      , 0.97    , 0.9409  , 0.912673],
       [0.97    , 1.      , 0.97    , 0.9409  ],
       [0.9409  , 0.97    , 1.      , 0.97    ],
       [0.912673, 0.9409  , 0.97    , 1.      ]]), &#x27;Volkman (2001)&#x27;: array([[1.  , 0.97],
       [0.97, 1.  ]]), &#x27;Weselburger (2002)&#x27;: array([[1.]])}
{&#x27;id&#x27;: array([ 1,  2,  3,  4,  5,  6,  7,  8,  9, 10, 11, 12]), &#x27;study&#x27;: array([&#x27;Alderman &amp; Powers (A)&#x27;, &#x27;Alderman &amp; Powers (B)&#x27;,
       &#x27;Alderman &amp; Powers (C)&#x27;, &#x27;Alderman &amp; Powers (D)&#x27;,
       &#x27;Alderman &amp; Powers (E)&#x27;, &#x27;Alderman &amp; Powers (F)&#x27;,
       &#x27;Alderman &amp; Powers (G)&#x27;, &#x27;Alderman &amp; Powers (H)&#x27;,
       &#x27;Evans &amp; Pike (A)&#x27;, &#x27;Evans &amp; Pike (A)&#x27;, &#x27;Evans &amp; Pike (B)&#x27;,
       &#x27;Evans &amp; Pike (B)&#x27;], dtype=object), &#x27;year&#x27;: array([1980, 1980, 1980, 1980, 1980, 1980, 1980, 1980, 1973, 1973, 1973,
       1973]), &#x27;n1i&#x27;: array([ 28,  39,  22,  48,  25,  37,  24,  16, 145, 145,  72,  72]), &#x27;n2i&#x27;: array([ 22,  40,  17,  43,  74,  35,  70,  19, 129, 129, 129, 129]), &#x27;outcome&#x27;: array([&#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;verbal&#x27;,
       &#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;verbal&#x27;, &#x27;math&#x27;, &#x27;verbal&#x27;, &#x27;math&#x27;],
      dtype=object), &#x27;yi&#x27;: array([ 0.22,  0.09,  0.14,  0.14, -0.01,  0.14,  0.18,  0.01,  0.13,
        0.12,  0.25,  0.06]), &#x27;vi&#x27;: array([0.0817, 0.0507, 0.1045, 0.0442, 0.0535, 0.0557, 0.0561, 0.1151,
       0.0147, 0.0147, 0.0218, 0.0216]), &#x27;hrs&#x27;: array([ 7. , 10. , 10.5, 10. ,  6. ,  5. , 11. , 45. , 21. , 21. , 21. ,
       21. ]), &#x27;ets&#x27;: array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]), &#x27;homework&#x27;: array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]), &#x27;type&#x27;: array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])}
[[0.0817 0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.    ]
 [0.     0.0507 0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.    ]
 [0.     0.     0.1045 0.     0.     0.     0.     0.     0.     0.
  0.     0.    ]
 [0.     0.     0.     0.0442 0.     0.     0.     0.     0.     0.
  0.     0.    ]
 [0.     0.     0.     0.     0.0535 0.     0.     0.     0.     0.
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.0557 0.     0.     0.     0.
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0561 0.     0.     0.
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.1151 0.     0.
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0147 0.0097
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0097 0.0147
  0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.0218 0.0143]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.0143 0.0216]]
[[0.0075 0.003  0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.003  0.0077 0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0057 0.0009 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0009 0.0008 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0021 0.0007 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0007 0.0014 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0029 0.0009 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0009 0.0015 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0148 0.0072]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0072 0.0304]]
[[1.   0.39 0.   0.   0.   0.   0.   0.   0.   0.  ]
 [0.39 1.   0.   0.   0.   0.   0.   0.   0.   0.  ]
 [0.   0.   1.   0.42 0.   0.   0.   0.   0.   0.  ]
 [0.   0.   0.42 1.   0.   0.   0.   0.   0.   0.  ]
 [0.   0.   0.   0.   1.   0.41 0.   0.   0.   0.  ]
 [0.   0.   0.   0.   0.41 1.   0.   0.   0.   0.  ]
 [0.   0.   0.   0.   0.   0.   1.   0.43 0.   0.  ]
 [0.   0.   0.   0.   0.   0.   0.43 1.   0.   0.  ]
 [0.   0.   0.   0.   0.   0.   0.   0.   1.   0.34]
 [0.   0.   0.   0.   0.   0.   0.   0.   0.34 1.  ]]
{&#x27;Pihlstrom et al.&#x27;: array([[1.  , 0.39],
       [0.39, 1.  ]]), &#x27;Lindhe et al.&#x27;: array([[1.  , 0.42],
       [0.42, 1.  ]]), &#x27;Knowles et al.&#x27;: array([[1.  , 0.41],
       [0.41, 1.  ]]), &#x27;Ramfjord et al.&#x27;: array([[1.  , 0.43],
       [0.43, 1.  ]]), &#x27;Becker et al.&#x27;: array([[1.  , 0.34],
       [0.34, 1.  ]])}
[[0.0075 0.003  0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.003  0.0077 0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0057 0.0009 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0009 0.0008 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0021 0.0007 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0007 0.0014 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0029 0.0008 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0008 0.0015 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0148 0.0085]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0085 0.0304]]
[[1.  0.4 0.  0.  0.  0.  0.  0.  0.  0. ]
 [0.4 1.  0.  0.  0.  0.  0.  0.  0.  0. ]
 [0.  0.  1.  0.4 0.  0.  0.  0.  0.  0. ]
 [0.  0.  0.4 1.  0.  0.  0.  0.  0.  0. ]
 [0.  0.  0.  0.  1.  0.4 0.  0.  0.  0. ]
 [0.  0.  0.  0.  0.4 1.  0.  0.  0.  0. ]
 [0.  0.  0.  0.  0.  0.  1.  0.4 0.  0. ]
 [0.  0.  0.  0.  0.  0.  0.4 1.  0.  0. ]
 [0.  0.  0.  0.  0.  0.  0.  0.  1.  0.4]
 [0.  0.  0.  0.  0.  0.  0.  0.  0.4 1. ]]
              authors  year  study  ...  n_hc  yi_iq  vi_iq
0      Badcock et al.  2005      1  ...    33   0.72  0.076
1         Braw et al.  2008      2  ...    44    NaN    NaN
2         Braw et al.  2008      2  ...    44    NaN    NaN
3         Braw et al.  2012      3  ...    37    NaN    NaN
4         Braw et al.  2012      3  ...    37    NaN    NaN
..                ...   ...    ...  ...   ...    ...    ...
61  Tsuchimine et al.  2013     29  ...    68   0.37  0.033
62  Tsuchimine et al.  2013     29  ...    62   0.43  0.038
63  Tsuchimine et al.  2013     29  ...    19   1.00  0.134
64     Asevedo et al.  2013     30  ...    27    NaN    NaN
65        Shum et al.  2004     31  ...    60    NaN    NaN

[66 rows x 14 columns]
[[1.   0.4  0.4  0.4  0.7  0.28 0.28 0.28]
 [0.4  1.   0.4  0.4  0.28 0.7  0.28 0.28]
 [0.4  0.4  1.   0.4  0.28 0.28 0.7  0.28]
 [0.4  0.4  0.4  1.   0.28 0.28 0.28 0.7 ]
 [0.7  0.28 0.28 0.28 1.   0.4  0.4  0.4 ]
 [0.28 0.7  0.28 0.28 0.4  1.   0.4  0.4 ]
 [0.28 0.28 0.7  0.28 0.4  0.4  1.   0.4 ]
 [0.28 0.28 0.28 0.7  0.4  0.4  0.4  1.  ]]
[[1.         0.46528323 0.38474188 0.42432936]
 [0.46528323 1.         0.34884769 0.38474188]
 [0.38474188 0.34884769 1.         0.31814238]
 [0.42432936 0.38474188 0.31814238 1.        ]]
[[1.   0.4  0.4  0.4  0.7  0.28 0.28 0.28]
 [0.4  1.   0.4  0.4  0.28 0.7  0.28 0.28]
 [0.4  0.4  1.   0.4  0.28 0.28 0.7  0.28]
 [0.4  0.4  0.4  1.   0.28 0.28 0.28 0.7 ]
 [0.7  0.28 0.28 0.28 1.   0.4  0.4  0.4 ]
 [0.28 0.7  0.28 0.28 0.4  1.   0.4  0.4 ]
 [0.28 0.28 0.7  0.28 0.4  0.4  1.   0.4 ]
 [0.28 0.28 0.28 0.7  0.4  0.4  0.4  1.  ]]
[[1.  0.4 0.4 0.4]
 [0.4 1.  0.4 0.4]
 [0.4 0.4 1.  0.4]
 [0.4 0.4 0.4 1. ]]
[[1. 0.]
 [0. 1.]]
[[1. 0. 0.]
 [0. 1. 0.]
 [0. 0. 1.]]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>vcalc (matrix and list rho, time and group)</dd>
<dt>R reference cases</dt><dd>36</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>36 of the 36 R cases matched, 0 did not; 1 of the 36 are R errors, which Python also raised with the same text in 1 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#vcalc">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/vcalc.html"><code>vcalc</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/vcalc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vcalc.html"><code>vcalc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vcalc.html"><code>vcalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcalc</code>.</p>
<p>R help page: <a href="topics/vcalc.html"><code>vcalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
