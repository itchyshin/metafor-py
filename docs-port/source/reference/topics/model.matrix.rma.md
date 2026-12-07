---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `model.matrix.rma`

```{raw} html
<p class="rd-title">Extract the Model Matrix from &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="model.matrix.rma.html"><code>model.matrix.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>model.matrix.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../model_matrix.html"><code>model_matrix</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../model_matrix_rma.html"><code>model_matrix_rma</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note</h4><p>The function is named model_matrix_rma; the name model_matrix in the package refers to a different helper that builds a matrix from a formula.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The model matrix as a 2-d numpy array (an RDataFrame when asdf=True). For location-scale models, a dict with entries &quot;location&quot; and &quot;scale&quot;.</p></div>
```

## Description

```{raw} html
<p>Function to extract the model matrix from fitted rma models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
model_matrix_rma(x, asdf=False, na_action=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="asdf" data-r="asdf"><td><code>asdf</code></td><td><code>asdf</code></td><td><code>False</code></td><td>logical to specify whether the model matrix should be turned into a data frame (the default is False).</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (ignored).</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled (R&#x27;s options(na.action)): &quot;na.omit&quot; gives the matrix without them, &quot;na.exclude&quot; and &quot;na.pass&quot; keep their rows, &quot;na.fail&quot; raises an error.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>The model matrix.</p>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../fitted.html"><code>fitted</code></a>: fitted values of the studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/model.matrix.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma
from metafor import model_matrix_rma

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### extract the model matrix
print(model_matrix_rma(res))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (13 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(model_matrix_rma(res))</code></p><pre class="out">[[1.000e+00 4.400e+01 1.948e+03]
 [1.000e+00 5.500e+01 1.949e+03]
 [1.000e+00 4.200e+01 1.960e+03]
 [1.000e+00 5.200e+01 1.977e+03]
 [1.000e+00 1.300e+01 1.973e+03]
 [1.000e+00 4.400e+01 1.953e+03]
 [1.000e+00 1.900e+01 1.973e+03]
 [1.000e+00 1.300e+01 1.980e+03]
 [1.000e+00 2.700e+01 1.968e+03]
 [1.000e+00 4.200e+01 1.961e+03]
 [1.000e+00 1.800e+01 1.974e+03]
 [1.000e+00 3.300e+01 1.969e+03]
 [1.000e+00 3.300e+01 1.976e+03]]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html#examples">the examples of the R help page <code>model.matrix.rma</code></a>.</p>
```
