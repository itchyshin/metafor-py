---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `vec2mat`

```{raw} html
<p class="rd-title">Convert a Vector into a Square Matrix</p><p class="small">R help page <a href="vec2mat.html"><code>vec2mat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>vec2mat</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../vec2mat.html"><code>vec2mat</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (an <code>RArray</code>, which carries the row and column names given via <code>dimnames</code>).</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: <code>1:6</code> with <code>corr=False</code>, <code>0.2</code> to <code>0.7</code> with <code>corr=True</code>, <code>1:10</code> with <code>diag=True</code>, and <code>1:6</code> with dimension names A to D.</p></div>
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
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (16 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 7), corr=False))</code></p><pre class="out">[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(0.2, 0.7001, 0.1), corr=True))</code></p><pre class="out">[[1.  0.2 0.3 0.4]
 [0.2 1.  0.5 0.6]
 [0.3 0.5 1.  0.7]
 [0.4 0.6 0.7 1. ]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 11), diag=True))</code></p><pre class="out">[[ 1.  2.  3.  4.]
 [ 2.  5.  6.  7.]
 [ 3.  6.  8.  9.]
 [ 4.  7.  9. 10.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 7), corr=False, dimnames=[&quot;A&quot;, &quot;B&quot;, &quot;C&quot;, &quot;D&quot;]))</code></p><pre class="out">[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html#examples">the examples of the R help page <code>vec2mat</code></a>.</p>
```
