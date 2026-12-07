---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `coef.rma`

```{raw} html
<p class="rd-title">Extract the Model Coefficients and Coefficient Table from &#x27;rma&#x27; and &#x27;summary.rma&#x27; Objects</p><p class="small">R help page <a href="coef.rma.html"><code>coef.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>coef.rma</code>, <code>coef.summary.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../coef.html"><code>coef</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>coef returns the estimated model coefficient(s) as a NamedVec (a dict-like vector) named by the coefficient names. The coefficient table of R&#x27;s coef(summary(x)) is a data frame with the elements below; when the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval. coef(summary(res)) is not available in Python yet; the table columns are the fit&#x27;s attributes res.beta, res.se, res.zval, res.pval, res.ci_lb and res.ci_ub.</p><h4 class="py-notes-h">Examples</h4><p>The R examples translated line by line; the coefficient table of coef(summary(res)) is taken from the fit&#x27;s fields.</p></div>
```

## Description

```{raw} html
<p>Function to extract the estimated model coefficients from fitted models. For the result of summary, R also extracts the coefficients, standard errors, test statistics, p-values and confidence interval bounds.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
coef(x, type=None, **ddd)
# S3 method for class 'summary.rma'
coef(x, type=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model, or the result of summary.<br><span class="small">Python: coef(summary(res)) is not available in Python yet; the table columns are the fit&#x27;s attributes res.beta, res.se, res.zval, res.pval, res.ci_lb and res.ci_ub.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Not used.</span></td></tr><tr data-args="type" data-r=""><td><code>type</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> For location-scale models: &quot;beta&quot; returns only the location coefficients and &quot;alpha&quot; only the scale coefficients. By default both are returned (as a dict with keys &quot;beta&quot; and &quot;alpha&quot;).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>Either a vector with the estimated model coefficient(s) or a data frame with the following elements:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>estimate</code></td><td><code>estimate</code></td><td>Estimated model coefficient(s).</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>Corresponding standard error(s).</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>Corresponding test statistic(s).</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>Corresponding p-value(s).</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>Corresponding lower bound of the confidence interval(s).</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>Corresponding upper bound of the confidence interval(s).</td></tr></tbody></table><p>When the model was fitted with <code>test=&quot;t&quot;</code>, <code>test=&quot;knha&quot;</code>, <code>test=&quot;hksj&quot;</code>, or <code>test=&quot;adhoc&quot;</code>, then <code>zval</code> is called <code>tval</code> in the data frame that is returned by the function.</p>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/coef.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, coef

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)

### extract model coefficients
print(coef(res).format())

### extract model coefficient table
# Python: there is no coef(summary(res)); the coefficient table is part of the printed model
print(res)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (26 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(coef(res).format())</code></p><pre class="out">     intrcpt        ablat         year 
-3.545505079 -0.028011275  0.001907557 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html#examples">the examples of the R help page <code>coef.rma</code></a>.</p>
```
