---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `weights.rma`

```{raw} html
<p class="rd-title">Compute Weights for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="weights.rma.html"><code>weights.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>weights.rma.uni</code>, <code>weights.rma.mh</code>, <code>weights.rma.peto</code>, <code>weights.rma.glmm</code>, <code>weights.rma.mv</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../weights.html"><code>weights</code></a> <span class="badge ok" title="Measured, 1 case set aside">Measured, 1 case set aside</span></li><li><a href="../weights_mv.html"><code>weights_mv</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>Either a vector (numpy array; for weights_mv a vector keyed by the study labels) with the diagonal elements of the weight matrix or the entire weight matrix (for weights_mv returned as a tuple (matrix, slab)). When only the diagonal elements are returned, they are given in % (and they add up to 100%).</p><p>When the entire weight matrix is requested, this is always a diagonal matrix for rma_uni, rma_mh and rma_peto fits.</p><p>For rma_mv fits, the structure of the weight matrix depends on the model fitted (i.e., the random effects included and the variance-covariance matrix of the sampling errors) but is often more complex and not just diagonal.</p><p>For intercept-only rma_mv models, one can also take the sum over the rows in the weight matrix, which are actually the weights assigned to the estimates when estimating the model intercept. These weights can be obtained with type=&quot;rowsum&quot; (as with type=&quot;diagonal&quot;, they are also given in %). See <a href="https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models">https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models</a> for a discussion of this.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Functions to compute the weights given to the estimates during the model fitting for rma_uni, rma_mh, rma_peto, and rma_mv fits.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
weights(x, *a, **kw)
# S3 method for class 'rma.mh'
weights(x, *a, **kw)
# S3 method for class 'rma.peto'
weights(x, *a, **kw)
# S3 method for class 'rma.glmm'
weights(x, *a, **kw)
# S3 method for class 'rma.mv'
weights_mv(x, type="diagonal", na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model: an RmaUni, RmaMh or RmaPeto object for weights, or an RmaMv object for weights_mv. The method is not (yet) implemented for RmaGlmm objects.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;diagonal&quot;</code></td><td>character string to specify whether to return only the diagonal of the weight matrix (&quot;diagonal&quot;) or the entire weight matrix (&quot;matrix&quot;). For rma_mv fits, this can also be &quot;rowsum&quot; for &#x27;row-sum weights&#x27; (for intercept-only models).</td></tr><tr data-args="a kw" data-r="..."><td><code>*a</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Python has no other arguments here; na_action is explicit.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled: &quot;na.omit&quot;, &quot;na.exclude&quot; (pads the result with missing values for the omitted studies), &quot;na.pass&quot; or &quot;na.fail&quot;. This replaces R&#x27;s global option getOption(&quot;na.action&quot;).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>Either a vector with the diagonal elements of the weight matrix or the entire weight matrix. When only the diagonal elements are returned, they are given in % (and they add up to 100%).</p><p>When the entire weight matrix is requested, this is always a diagonal matrix for objects of class <code>&quot;rma.uni&quot;</code>, <code>&quot;rma.mh&quot;</code>, <code>&quot;rma.peto&quot;</code>.</p><p>For <code>&quot;rma.mv&quot;</code>, the structure of the weight matrix depends on the model fitted (i.e., the random effects included and the variance-covariance matrix of the sampling errors) but is often more complex and not just diagonal.</p><p>For intercept-only <code>&quot;rma.mv&quot;</code> models, one can also take the sum over the rows in the weight matrix, which are actually the weights assigned to the estimates when estimating the model intercept. These weights can be obtained with <code>type=&quot;rowsum&quot;</code> (as with <code>type=&quot;diagonal&quot;</code>, they are also given in %). See here (<a href="https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models">https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models</a>) for a discussion of this.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219–254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/weights.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, weights

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### extract the model fitting weights (in %)
print(weights(res))
### extract the weight matrix
print(np.round(np.asarray(weights(res, type="matrix"), dtype=float), 4))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (29 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(weights(res))</code></p><pre class="out">[ 3.36642046  4.81062111  2.79197411 11.23120343  9.06811406 12.48173125
  4.40081421 12.80196696  8.78482418  7.99192034 11.92384093  2.28358084
  8.06298812]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(weights(res, type=&quot;matrix&quot;), dtype=float), 4))</code></p><pre class="out">[[2.2916 0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     3.2747 0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     1.9006 0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     7.6454 0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     6.1729 0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     8.4967 0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     2.9958 0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     8.7147 0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     5.9801 0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     5.4403
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  8.1169 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     1.5545 0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     5.4887]]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html#examples">the examples of the R help page <code>weights.rma</code></a>.</p>
```
