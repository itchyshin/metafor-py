```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `bldiag`

```{raw} html
<p class="rd-title sig-summary">Construct Block Diagonal Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.bldiag(*blocks, order=None, order_called=False)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/reshape.py#L1874-L1965">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/bldiag.html"><code>bldiag</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Construct a block-diagonal matrix.

Builds a block-diagonal matrix from individual matrices or a list of
matrices (R: ``bldiag()``). Off-diagonal blocks are filled with zeros.
Scalars and vectors become diagonal matrices, sparse inputs are
converted to dense matrices, and empty (0 x n or n x 0) matrices are
skipped.

Parameters
----------
*blocks : array_like or list of array_like
    Matrices, either as separate arguments (``bldiag(m1, m2)``) or as a
    single list (``bldiag([m1, m2])``).
order : array_like, optional
    A variable by which the rows and columns of the (square) result are
    reordered, for example a cluster or time variable of the stacked
    blocks. The rows and columns are permuted as in R by
    ``out[s, s] &lt;- out`` with ``s = order(order)``.
order_called : bool, default False
    In R the ordering is applied differently when ``order`` is given as
    the expression ``order(...)``; set this to True to mimic that case.

Returns
-------
ndarray
    The block-diagonal matrix.

See Also
--------
blsplit : Split a block-diagonal matrix into its blocks.
rma_mv : Model fitting function that accepts such a matrix for ``V``.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; b1 = np.array([[1.0, 0.5], [0.5, 1.0]])
&gt;&gt;&gt; b2 = np.array([[2.0]])
&gt;&gt;&gt; np.asarray(mf.bldiag(b1, b2)).tolist()
[[1.0, 0.5, 0.0], [0.5, 1.0, 0.0], [0.0, 0.0, 2.0]]
&gt;&gt;&gt; np.asarray(mf.bldiag([b1, b2])).shape
(3, 3)</pre></details><h4 class="py-notes-h">Details</h4><p>Off-diagonal blocks are filled with zeros. A typical use is to combine the variance-covariance matrices of the estimates within studies into the V matrix for rma_mv. The R function was posted to R-help by Berton Gunter (2 Sep 2005), with some further adjustments by Wolfgang Viechtbauer.</p><h4 class="py-notes-h">Value: the Python result</h4><p>A (block diagonal) matrix, as a numpy ndarray.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to construct a block diagonal matrix from (a list of) matrices.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

bldiag(*blocks, order=None, order_called=False)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="blocks" data-r="..."><td><code>*blocks</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Individual matrices (numpy arrays or nested lists) or a single list of matrices. Scalars and vectors become diagonal matrices, sparse inputs are converted to dense matrices, and empty matrices are skipped.</td></tr><tr data-args="order" data-r="order"><td><code>order</code></td><td><code>order</code></td><td><code>None</code></td><td>Optional variable based on which a square block diagonal matrix should be ordered (rows and columns are permuted as in R by out[s, s] &lt;- out with s = order(order)).</td></tr><tr data-args="order_called" data-r=""><td><code>order_called</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> R applies the ordering differently when order is given as the expression order(...); set this to True to mimic that case.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>A (block diagonal) matrix.</p>
```

## Author

```{raw} html
<p>Posted to R-help by Berton Gunter (2 Sep 2005) with some further adjustments by Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="blsplit.html"><code>blsplit</code></a>: split a block-diagonal matrix into its blocks</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/bldiag.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import bldiag

### copy data into 'dat'
dat = load_dataset("dat.berkey1998")
v1i = np.asarray(dat["v1i"], float)
v2i = np.asarray(dat["v2i"], float)

def split_v(by, numeric):
    # R: lapply(split(dat[c("v1i","v2i")], by), as.matrix); names are the sorted unique levels
    by = np.asarray(by, dtype=object)
    levs = sorted(set(by.tolist()))
    key = (lambda l: str(int(l))) if numeric else (lambda l: str(l))
    return {key(l): np.column_stack([v1i[by == l], v2i[by == l]]) for l in levs}

### construct list with the variance-covariance matrices of the effect sizes within the studies
V = split_v(dat["trial"], True)
print(V)

### construct block diagonal matrix
Vb = bldiag(V)
print(Vb)

### if we split based on 'author', the list elements in V are in a different order than the data
V = split_v(dat["author"], False)
print(V)

### can use 'order' argument to reorder the block-diagonal matrix into the correct order
Vb = bldiag(V, order=np.asarray(dat["author"], dtype=object))
print(Vb)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (32 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(V)</code></p><pre class="out">{&#x27;1&#x27;: array([[0.0075, 0.003 ],
       [0.003 , 0.0077]]), &#x27;2&#x27;: array([[0.0057, 0.0009],
       [0.0009, 0.0008]]), &#x27;3&#x27;: array([[0.0021, 0.0007],
       [0.0007, 0.0014]]), &#x27;4&#x27;: array([[0.0029, 0.0009],
       [0.0009, 0.0015]]), &#x27;5&#x27;: array([[0.0148, 0.0072],
       [0.0072, 0.0304]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(Vb)</code></p><pre class="out">[[0.0075 0.003  0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.003  0.0077 0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0057 0.0009 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0009 0.0008 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0021 0.0007 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0007 0.0014 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0029 0.0009 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0009 0.0015 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0148 0.0072]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0072 0.0304]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(V)</code></p><pre class="out">{&#x27;Becker et al.&#x27;: array([[0.0148, 0.0072],
       [0.0072, 0.0304]]), &#x27;Knowles et al.&#x27;: array([[0.0021, 0.0007],
       [0.0007, 0.0014]]), &#x27;Lindhe et al.&#x27;: array([[0.0057, 0.0009],
       [0.0009, 0.0008]]), &#x27;Pihlstrom et al.&#x27;: array([[0.0075, 0.003 ],
       [0.003 , 0.0077]]), &#x27;Ramfjord et al.&#x27;: array([[0.0029, 0.0009],
       [0.0009, 0.0015]])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(Vb)</code></p><pre class="out">[[0.0075 0.003  0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.003  0.0077 0.     0.     0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0057 0.0009 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.0009 0.0008 0.     0.     0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0021 0.0007 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.0007 0.0014 0.     0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0029 0.0009 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.0009 0.0015 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0148 0.0072]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.0072 0.0304]]</pre></details>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.bldiag(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/bldiag.html"><code>bldiag</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/bldiag.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/bldiag.html"><code>bldiag</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/bldiag.html"><code>bldiag</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/bldiag.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>bldiag</code>.</p>
<p>R help page: <a href="topics/bldiag.html"><code>bldiag</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
