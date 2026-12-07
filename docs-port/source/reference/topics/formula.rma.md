---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `formula.rma`

```{raw} html
<p class="rd-title">Extract the Model Formula from &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="formula.rma.html"><code>formula.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>formula</code>, <code>formula.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../formula_rma.html"><code>formula_rma</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../formula.html"><code>formula</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>The requested formula, as a string (e.g., &quot;~ ablat + alloc&quot;), or None if the model has no such formula (R: NULL).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to extract the model formula from fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
formula_rma(x, type="mods", **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model (R class &quot;rma&quot;).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;mods&quot;</code></td><td>the formula which should be returned; either &quot;mods&quot; (default), &quot;yi&quot; (in case argument yi was used to specify a formula), or &quot;scale&quot; (only for location-scale models). Can be abbreviated.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>The requested formula.</p>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../model_matrix_rma.html"><code>model_matrix_rma</code></a>: the model matrix of the fitted model</li><li><a href="../update_rma.html"><code>update_rma</code></a>: refit a model after changing some of its arguments</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/formula.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

# no numbers recorded by R (formula output)
from metafor import formula_rma
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"),
             slab=[a + ", " + str(y) for a, y in zip(load_dataset("dat.bcg")["author"], load_dataset("dat.bcg")["year"])])
### copy BCG vaccine data into 'dat'
### calculate log risk ratios and corresponding sampling variances
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(formula_rma(res, type="mods"))
res = rma("yi ~ ablat + alloc", "vi", data=dat)
print(formula_rma(res, type="yi"))

### mixed-effects meta-regression model
### specify moderators via 'yi' argument
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (2 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(formula_rma(res, type=&quot;mods&quot;))</code></p><pre class="out">~ ablat + alloc</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(formula_rma(res, type=&quot;yi&quot;))</code></p><pre class="out">yi ~ ablat + alloc</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html#examples">the examples of the R help page <code>formula.rma</code></a>.</p>
```
