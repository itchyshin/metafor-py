```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `model_matrix`

```{raw} html
<p class="rd-title sig-summary">Extract the Model Matrix from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.model_matrix(x, *args, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L219-L227">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html"><code>model.matrix.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: model.matrix(object, asdf = FALSE) for a fitted model (all rma classes).

A formula string as first argument evaluates it as before (``model_matrix_rhs(rhs, data, k)``).</pre></details><h4 class="py-notes-h">Note</h4><p>The function is named model_matrix_rma; the name model_matrix in the package refers to a different helper that builds a matrix from a formula.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The model matrix as a 2-d numpy array (an RDataFrame when asdf=True). For location-scale models, a dict with entries &quot;location&quot; and &quot;scale&quot;.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="" data-r="asdf"><td><em>not an argument of model_matrix</em></td><td><code>asdf</code></td><td><code>n/a</code></td><td>logical to specify whether the model matrix should be turned into a data frame (the default is False).<br><span class="small">Python: taken by <a href="model_matrix_rma.html"><code>model_matrix_rma</code></a> (<code>asdf</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (ignored).<br><span class="small">Python: also accepted here: <code>na_action</code> (How studies with missing values are handled (R&#x27;s options(na.action)): &quot;na.omit&quot; gives the matrix without them, &quot;na.exclude&quot; and &quot;na.pass&quot; keep their rows, &quot;na.fail&quot; raises an error.)</span></td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="fitted.html"><code>fitted</code></a>: fitted values of the studies</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

[[1.000e+00 4.400e+01 1.948e+03]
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
 [1.000e+00 3.300e+01 1.976e+03]]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html#examples">the examples of the R help page <code>model.matrix.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name does not appear in any of the recorded test reports against R <code>metafor</code> 5.3-4 (a worked example or cross-check noted on this page is separate from those reports).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.model_matrix(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html"><code>model.matrix.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/model.matrix.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/model_matrix.html"><code>model_matrix</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/model.matrix.rma.html"><code>model.matrix.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>model.matrix.rma</code>.</p>
<p>R help page: <a href="topics/model.matrix.rma.html"><code>model.matrix.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
