```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `blsplit`

```{raw} html
<p class="rd-title sig-summary">Split Block Diagonal Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.blsplit(x, cluster=None, fun=None, args=None, sort=False)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L2010-L2126">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/blsplit.html"><code>blsplit</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Split a block-diagonal matrix into a list of sub-matrices.

Splits a (block-diagonal) matrix into the blocks belonging to each value
of a clustering variable (R: ``blsplit()``).

Parameters
----------
x : array_like
    A square symmetric matrix (typically block diagonal). Sparse
    matrices are accepted.
cluster : array_like
    Clustering variable (one value per row of ``x``) used for the
    split.
fun : callable or str, optional
    A function (or the name of a numpy function) applied to each
    sub-matrix.
args : dict, list, tuple or None, optional
    Additional arguments for ``fun``: a dict gives named arguments, a
    list or tuple gives positional arguments.
sort : bool, default False
    Whether to sort the result by the unique cluster values. If False,
    blocks are in order of first appearance.

Returns
-------
dict
    Sub-matrices (or the results of ``fun``) keyed by the cluster
    label (as a string; the key ``None`` stands for a missing cluster
    value).

Raises
------
ValueError
    If ``cluster`` is missing, or ``x`` is not a symmetric matrix.

See Also
--------
bldiag : Construct a block-diagonal matrix.
vcalc : Construct a variance-covariance matrix of dependent estimates.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; V = mf.bldiag(np.array([[1.0, 0.5], [0.5, 1.0]]), np.array([[2.0]]))
&gt;&gt;&gt; blocks = mf.blsplit(V, cluster=[1, 1, 2])
&gt;&gt;&gt; list(blocks)
[&#x27;1&#x27;, &#x27;2&#x27;]
&gt;&gt;&gt; np.asarray(blocks[&quot;1&quot;]).tolist()
[[1.0, 0.5], [0.5, 1.0]]
&gt;&gt;&gt; {k: v.tolist() for k, v in mf.blsplit(V, [1, 1, 2], fun=np.diag).items()}
{&#x27;1&#x27;: [1.0, 1.0], &#x27;2&#x27;: [2.0]}</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A dict of one or more sub-matrices (or the results of fun), keyed by the cluster value as a string (the key None stands for a missing cluster value).</p><h4 class="py-notes-h">Examples</h4><p>All R examples are translated.</p></div>
```

## Description

```{raw} html
<p>Function to split a block diagonal matrix into a list of sub-matrices.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

blsplit(x, cluster=None, fun=None, args=None, sort=False)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a block diagonal matrix.<br><span class="small">Python: A numpy array; sparse matrices are accepted.</span></td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>vector to specify the clustering variable to use for splitting.<br><span class="small">Python: Must be given.</span></td></tr><tr data-args="fun" data-r="fun"><td><code>fun</code></td><td><code>fun</code></td><td><code>None</code></td><td>optional argument to specify a function to apply to each sub-matrix.<br><span class="small">Python: A callable or the name of a numpy function.</span></td></tr><tr data-args="args" data-r="args"><td><code>args</code></td><td><code>args</code></td><td><code>None</code></td><td>optional argument to specify any additional argument(s) for the function specified via fun.<br><span class="small">Python: A dict gives named arguments; a list or tuple gives positional arguments.</span></td></tr><tr data-args="sort" data-r="sort"><td><code>sort</code></td><td><code>sort</code></td><td><code>False</code></td><td>logical to specify whether to sort the list by the unique cluster values (the default is False).<br><span class="small">Python: If False, blocks are in order of first appearance.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>A list of one or more sub-matrices.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="bldiag.html"><code>bldiag</code></a>: build a block-diagonal matrix</li><li><a href="vcalc.html"><code>vcalc</code></a>: build a covariance matrix for dependent effect sizes</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/blsplit.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import vcalc, blsplit

def cov2cor(m):
    m = np.asarray(m, float)
    d = np.sqrt(np.diag(m))
    return m / np.outer(d, d)

def first2(d):
    # R: x[1:2]; R names are the cluster values ("1", "2"); relabel in case the package keys them as "1.0"
    return {str(int(float(k))): v for k, v in list(d.items())[:2]}

### copy data into 'dat'
dat = load_dataset("dat.assink2016")

### assume that the effect sizes within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)

### split V matrix into list of sub-matrices
Vs = blsplit(V, cluster=np.asarray(dat["study"], float))
print(first2(Vs))
print({k: cov2cor(v) for k, v in first2(Vs).items()})

### illustrate the use of the fun and args arguments
print(first2(blsplit(V, cluster=np.asarray(dat["study"], float), fun=cov2cor)))
print(first2(blsplit(V, cluster=np.asarray(dat["study"], float), fun=np.round, args=[3])))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (38 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(first2(Vs))</code></p><pre class="out">{&#x27;1&#x27;: array([[0.074     , 0.03256182, 0.03579642, 0.02523284, 0.02969485,
        0.04858296],
       [0.03256182, 0.0398    , 0.02625218, 0.01850511, 0.02177744,
        0.03562949],
       [0.03579642, 0.02625218, 0.0481    , 0.02034336, 0.02394075,
        0.03916883],
       [0.02523284, 0.01850511, 0.02034336, 0.0239    , 0.01687579,
        0.02761004],
       [0.02969485, 0.02177744, 0.02394075, 0.01687579, 0.0331    ,
        0.03249242],
       [0.04858296, 0.03562949, 0.03916883, 0.02761004, 0.03249242,
        0.0886    ]]), &#x27;2&#x27;: array([[0.0115    , 0.00560928, 0.00518748],
       [0.00560928, 0.0076    , 0.00421711],
       [0.00518748, 0.00421711, 0.0065    ]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print({k: cov2cor(v) for k, v in first2(Vs).items()})</code></p><pre class="out">{&#x27;1&#x27;: array([[1. , 0.6, 0.6, 0.6, 0.6, 0.6],
       [0.6, 1. , 0.6, 0.6, 0.6, 0.6],
       [0.6, 0.6, 1. , 0.6, 0.6, 0.6],
       [0.6, 0.6, 0.6, 1. , 0.6, 0.6],
       [0.6, 0.6, 0.6, 0.6, 1. , 0.6],
       [0.6, 0.6, 0.6, 0.6, 0.6, 1. ]]), &#x27;2&#x27;: array([[1. , 0.6, 0.6],
       [0.6, 1. , 0.6],
       [0.6, 0.6, 1. ]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(first2(blsplit(V, cluster=np.asarray(dat[&quot;study&quot;], float), fun=cov2cor)))</code></p><pre class="out">{&#x27;1&#x27;: array([[1. , 0.6, 0.6, 0.6, 0.6, 0.6],
       [0.6, 1. , 0.6, 0.6, 0.6, 0.6],
       [0.6, 0.6, 1. , 0.6, 0.6, 0.6],
       [0.6, 0.6, 0.6, 1. , 0.6, 0.6],
       [0.6, 0.6, 0.6, 0.6, 1. , 0.6],
       [0.6, 0.6, 0.6, 0.6, 0.6, 1. ]]), &#x27;2&#x27;: array([[1. , 0.6, 0.6],
       [0.6, 1. , 0.6],
       [0.6, 0.6, 1. ]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(first2(blsplit(V, cluster=np.asarray(dat[&quot;study&quot;], float), fun=np.round, args=[3])))</code></p><pre class="out">{&#x27;1&#x27;: array([[0.074, 0.033, 0.036, 0.025, 0.03 , 0.049],
       [0.033, 0.04 , 0.026, 0.019, 0.022, 0.036],
       [0.036, 0.026, 0.048, 0.02 , 0.024, 0.039],
       [0.025, 0.019, 0.02 , 0.024, 0.017, 0.028],
       [0.03 , 0.022, 0.024, 0.017, 0.033, 0.032],
       [0.049, 0.036, 0.039, 0.028, 0.032, 0.089]]), &#x27;2&#x27;: array([[0.012, 0.006, 0.005],
       [0.006, 0.008, 0.004],
       [0.005, 0.004, 0.006]])}</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>blsplit, bldiag</dd>
<dt>R reference cases</dt><dd>107</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>107 of the 107 R cases matched, 0 did not; 8 of the 107 are R errors, which Python also raised with the same text in 8; largest relative gap among passing value cases 1.6e-15 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>bldiag, blsplit, vec2mat</dd>
<dt>R reference cases</dt><dd>36</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>36 of the 36 R cases matched, 0 did not; 10 of the 36 are R errors, which Python also raised with the same text in 10 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/rp); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rp); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rp); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rp))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Second record for bldiag and blsplit, from the robust and profile suite; vec2mat is covered here only. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, and the default grid of profile() is set with R&#x27;s qnorm(0.995), bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 442 of its 450 compared cases (441 of 450 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (profile|ls/bcg-mods-scale/alpha=1, profile|ls/bcg-mods-scale/alpha=2, profile|ls/bcg-scale-ablat/alpha=2, profile|sel/bcg-beta/tau2=1, profile|sel/bcg-halfnorm/tau2=1, profile|sel/bcg-logistic/delta=1, profile|sel/hack-negexp/delta=1) and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (442 of 450 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (449 of 450 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape_blocks">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.blsplit(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/blsplit.html"><code>blsplit</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/blsplit.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/blsplit.html"><code>blsplit</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/blsplit.html"><code>blsplit</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/blsplit.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>blsplit</code>.</p>
<p>R help page: <a href="topics/blsplit.html"><code>blsplit</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
