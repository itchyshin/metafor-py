```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vec2mat`

```{raw} html
<p class="rd-title sig-summary">Convert a Vector into a Square Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vec2mat(x, diag=False, corr=None, dimnames=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L254-L284">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html"><code>vec2mat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Fill a symmetric matrix from the lower triangle given column by column (R: vec2mat()).

``diag=True``: ``x`` includes the diagonal. ``corr`` (default ``not diag``) sets the diagonal to 1.
Returns an ``RArray`` (with ``dimnames`` as row and column names when given).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (an <code>RArray</code>, which carries the row and column names given via <code>dimnames</code>).</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: <code>1:6</code> with <code>corr=False</code>, <code>0.2</code> to <code>0.7</code> with <code>corr=True</code>, <code>1:10</code> with <code>diag=True</code>, and <code>1:6</code> with dimension names A to D.</p></div>
```

## Description

```{raw} html
<p>Function to convert a vector into a square matrix by filling up the lower triangular part of the matrix.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

vec2mat(x, diag=False, corr=None, dimnames=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector of the correct length.<br><span class="small">Python: A list or numpy array; None values become NaN.</span></td></tr><tr data-args="diag" data-r="diag"><td><code>diag</code></td><td><code>diag</code></td><td><code>False</code></td><td>logical to specify whether the vector also contains the diagonal values of the lower triangular part of the matrix (the default is <code>False</code>).</td></tr><tr data-args="corr" data-r="corr"><td><code>corr</code></td><td><code>corr</code></td><td><code>None</code></td><td>logical to specify whether the diagonal of the matrix should be replaced with 1&#x27;s (the default is to do this when <code>diag=False</code>).</td></tr><tr data-args="dimnames" data-r="dimnames"><td><code>dimnames</code></td><td><code>dimnames</code></td><td><code>None</code></td><td>optional vector of the correct length with the dimension names of the matrix.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The values in <code>x</code> are filled into the lower triangular part of a square matrix with the appropriate dimensions (which are determined based on the length of <code>x</code>). If <code>diag=True</code>, then <code>x</code> is assumed to also contain the diagonal values of the lower triangular part of the matrix. If <code>corr=True</code>, then the diagonal of the matrix is replaced with 1&#x27;s. The values are filled column by column, as in R, and the upper triangle mirrors the lower one.</p>
```

## Value

```{raw} html
<p>A matrix.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/vec2mat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import vec2mat

print(vec2mat(np.arange(1, 7), corr=False))
print(vec2mat(np.arange(0.2, 0.7001, 0.1), corr=True))
print(vec2mat(np.arange(1, 11), diag=True))
print(vec2mat(np.arange(1, 7), corr=False, dimnames=["A", "B", "C", "D"]))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]
[[1.  0.2 0.3 0.4]
 [0.2 1.  0.5 0.6]
 [0.3 0.5 1.  0.7]
 [0.4 0.6 0.7 1. ]]
[[ 1.  2.  3.  4.]
 [ 2.  5.  6.  7.]
 [ 3.  6.  8.  9.]
 [ 4.  7.  9. 10.]]
[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html#examples">the examples of the R help page <code>vec2mat</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>bldiag, blsplit, vec2mat</dd>
<dt>R reference cases</dt><dd>36</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>36 of the 36 R cases matched, 0 did not; 10 of the 36 are R errors, which Python also raised with the same text in 10 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Second record for bldiag and blsplit, from the robust and profile suite; vec2mat is covered here only. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape_blocks_rp">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vec2mat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html"><code>vec2mat</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/vec2mat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vec2mat.html"><code>vec2mat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vec2mat.html"><code>vec2mat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vec2mat</code>.</p>
<p>R help page: <a href="topics/vec2mat.html"><code>vec2mat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
