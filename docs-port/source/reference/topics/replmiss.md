---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `replmiss`

```{raw} html
<p class="rd-title">Replace Missing Values in a Vector</p><p class="small">R help page <a href="replmiss.html"><code>replmiss</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>replmiss</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../replmiss.html"><code>replmiss</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>Vector x with the missing values replaced based on the scalar or vector y. An error is raised if the lengths of x and y differ and y is not a single value.</p></div>
```

## Description

```{raw} html
<p>Function to replace missing (NaN or None) values in a vector.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

replmiss(x, y, data=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>vector that may include one or more missing values, or a column name of data. Matrices, data frames, lists and factors are also accepted (elementwise replacement).</td></tr><tr data-args="y" data-r="y"><td><code>y</code></td><td><code>y</code></td><td><code>required</code></td><td>either a scalar or a vector of the same length as x with the value(s) to replace missing values with. If y is empty, x is returned unchanged.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the variables given to the arguments above.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>Vector <code>x</code> with the missing values replaced based on the scalar or vector <code>y</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/replmiss.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import replmiss

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
x = replmiss(x, 0)
print(x)

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
y = np.array([2, 3, 6, 5, 8, 1, 2])
x = replmiss(x, y)
print(x)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (2 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(x)</code></p><pre class="out">[4. 2. 7. 0. 1. 0. 5.]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(x)</code></p><pre class="out">[4. 2. 7. 5. 1. 1. 5.]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html#examples">the examples of the R help page <code>replmiss</code></a>.</p>
```
