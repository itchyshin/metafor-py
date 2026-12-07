---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `se`

```{raw} html
<p class="rd-title">Extract the Standard Errors from Fitted Models</p><p class="small">R help page <a href="se.html"><code>se</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/se.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>se</code>, <code>se.default</code>, <code>se.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../se.html"><code>se</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../se_default.html"><code>se_default</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../se_rma.html"><code>se_rma</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A vector with the standard errors (a NamedVec with the coefficient names). For location-scale models the result has parts beta and alpha, and for selection models beta and delta.</p></div>
```

## Description

```{raw} html
<p>Function to extract the standard errors from fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

se(object, **ddd)
# Default S3 method
se_default(object, **ddd)
# S3 method for class 'rma'
se_rma(object, type=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model (from rma(), rma_uni(), rma_mh(), rma_peto(), rma_glmm() or rma_mv()). The default method also accepts other objects with a vcov() method (for example Matreg fits).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (passed on to vcov() by the default method).</td></tr><tr data-args="type" data-r="..."><td><code>type</code></td><td><code>...</code></td><td><code>None</code></td><td><strong>In R passed through <code>...</code> (as <code>type</code>).</strong> For location-scale models and selection models, &quot;beta&quot;, &quot;alpha&quot; or &quot;delta&quot; returns only the standard errors of that part.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>A vector with the standard errors.</p>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/se.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, coef
from metafor import se

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
print(res)
### extract the model coefficients
print(coef(res).format())
### extract the standard errors
print(se(res).format())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (29 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(coef(res).format())</code></p><pre class="out">     intrcpt        ablat         year 
-3.545505079 -0.028011275  0.001907557 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(se(res).format())</code></p><pre class="out">    intrcpt       ablat        year 
29.09587983  0.01023404  0.01468382 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/se.html#examples">the examples of the R help page <code>se</code></a>.</p>
```
