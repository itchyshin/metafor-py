---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `bldiag`

```{raw} html
<p class="rd-title">Construct Block Diagonal Matrix</p><p class="small">R help page <a href="bldiag.html"><code>bldiag</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/bldiag.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>bldiag</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../bldiag.html"><code>bldiag</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details</h4><p>Off-diagonal blocks are filled with zeros. A typical use is to combine the variance-covariance matrices of the estimates within studies into the V matrix for rma_mv. The R function was posted to R-help by Berton Gunter (2 Sep 2005), with some further adjustments by Wolfgang Viechtbauer.</p><h4 class="py-notes-h">Value: the Python result</h4><p>A (block diagonal) matrix, as a numpy ndarray.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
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
<ul class="see-also"><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../blsplit.html"><code>blsplit</code></a>: split a block-diagonal matrix into its blocks</li></ul>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/bldiag.html#examples">the examples of the R help page <code>bldiag</code></a>.</p>
```
