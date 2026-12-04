```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `formula_rma`

```{raw} html
<p class="rd-title sig-summary">Extract the Model Formula from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.formula_rma(x, type=&quot;mods&quot;, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_rma_model_object_utilities.py#L91-L102">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html"><code>formula.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: formula(x, type = c(&quot;mods&quot;, &quot;yi&quot;, &quot;scale&quot;)).  Returns the formula string, or None (R: NULL).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>The requested formula, as a string (e.g., &quot;~ ablat + alloc&quot;), or None if the model has no such formula (R: NULL).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="model_matrix_rma.html"><code>model_matrix_rma</code></a>: the model matrix of the fitted model</li><li><a href="update_rma.html"><code>update_rma</code></a>: refit a model after changing some of its arguments</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

~ ablat + alloc
yi ~ ablat + alloc
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html#examples">the examples of the R help page <code>formula.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 94 of 94).</strong> This name&#x27;s group (9 exported names) passed a translation test: 94 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 94 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.formula_rma(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html"><code>formula.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/formula.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/formula.html"><code>formula</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/formula.rma.html"><code>formula.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>formula.rma</code>.</p>
<p>R help page: <a href="topics/formula.rma.html"><code>formula.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>formula.rma</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
