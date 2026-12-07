---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `update.rma`

```{raw} html
<p class="rd-title">Model Updating for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="update.rma.html"><code>update.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>update</code>, <code>update.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../update_rma.html"><code>update_rma</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../fit_call.html"><code>fit_call</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../update.html"><code>update</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note</h4><p>Based on R&#x27;s update.default, with changes made by Wolfgang Viechtbauer so that the formula updating works with the (somewhat non-standard) interface of the rma.uni, rma.glmm, and rma.mv functions.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>R stores the call in every fitted object.</li><li>In Python the call is stored when the model is fitted through fit_call(fn, *args, **kwargs), for example res = fit_call(rma, &quot;yi&quot;, &quot;vi&quot;, data=dat); update_rma() raises an error for an object without a stored call.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>If evaluate=True, the refitted model (with its updated call stored); otherwise the updated call, an RmaCall object that can be called to fit the model.</p></div>
```

## Description

```{raw} html
<p>Function to update and (by default) refit &quot;rma&quot; models. It does this by extracting the call stored in the object, updating the call, and (by default) evaluating that call.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
update_rma(x, formula_=None, evaluate=True, **extras)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>An object of class &quot;rma&quot;.<br><span class="small">Python: A fitted model created through fit_call(), so that its call is stored.</span></td></tr><tr data-args="formula_" data-r="formula."><td><code>formula_</code></td><td><code>formula.</code></td><td><code>None</code></td><td>Changes to the formula. See &#x27;Details&#x27;.<br><span class="small">Python: A formula string such as &quot;~ ablat + year&quot; or &quot;~ . - year&quot;; ignored for rma_mh and rma_peto fits, as in R.</span></td></tr><tr data-args="extras args kwargs" data-r="..."><td><code>**extras</code>, <code>*args</code>, <code>**kwargs</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Additional arguments to the call, or arguments with changed values.<br><span class="small">Python: Any keyword argument of the fitting function, for example method=&quot;ML&quot; or mods=&quot;~ ablat&quot;.</span></td></tr><tr data-args="evaluate" data-r="evaluate"><td><code>evaluate</code></td><td><code>evaluate</code></td><td><code>True</code></td><td>Logical to specify whether to evaluate the new call or just return the call.</td></tr><tr data-args="fn" data-r=""><td><code>fn</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="object" data-r=""><td><code>object</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>For models fitted with rma_uni, rma_glmm, and rma_mv, the formula argument can be used to update the set of moderators included in the model (see the example script).</p>
```

## Value

```{raw} html
<p>If <code>evaluate=TRUE</code> the fitted object, otherwise the updated call.</p>
```

## Author

```{raw} html
<p>Based on <code>update.default</code>, with changes made by Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>) so that the formula updating works with the (somewhat non-standard) interface of the <code>rma.uni</code>, <code>rma.glmm</code>, and <code>rma.mv</code> functions.</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../fit_call.html"><code>fit_call</code></a>: fit a model and keep the call, so that it can be refitted later</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/update.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rma_glmm
from metafor import fit_call, update_rma

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### fit random-effects model (method="REML" is default); fit_call() registers the call for update_rma()
res = fit_call(rma, "yi", "vi", data=dat, digits=3)
print(res)

### fit mixed-effects model with two moderators (absolute latitude and publication year)
res = update_rma(res, "~ ablat + year")   # Python: R update() is update_rma()
print(res)

### remove 'year' moderator
res = update_rma(res, "~ . - year")
print(res)

### fit model with ML estimation
print(update_rma(res, method="ML"))

### example with rma.glmm()
res = fit_call(rma_glmm, measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, digits=3)
res = update_rma(res, mods="~ ablat")
print(res)

### fit conditional model with approximate likelihood
print(update_rma(res, model="CM.AL"))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (141 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.313 (SE = 0.166)
tau (square root of estimated tau^2 value):      0.560
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.233, p-val &lt; .001

Model Results:

estimate     se    zval   pval   ci.lb   ci.ub      
  -0.715  0.180  -3.974  &lt;.001  -1.067  -0.362  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.111 (SE = 0.084)
tau (square root of estimated tau^2 value):             0.333
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.325, p-val = 0.002

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.204, p-val = 0.002

Model Results:

         estimate      se    zval   pval    ci.lb   ci.ub     
intrcpt    -3.546  29.096  -0.122  0.903  -60.572  53.481     
ablat      -0.028   0.010  -2.737  0.006   -0.048  -0.008  ** 
year        0.002   0.015   0.130  0.897   -0.027   0.031     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.076 (SE = 0.059)
tau (square root of estimated tau^2 value):             0.276
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.733, p-val = 0.001

Test of Moderators (coefficient 2):
QM(df = 1) = 16.357, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.251  0.249   1.009  0.313  -0.237   0.740      
ablat      -0.029  0.007  -4.044  &lt;.001  -0.043  -0.015  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(update_rma(res, method=&quot;ML&quot;))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.034 (SE = 0.028)
tau (square root of estimated tau^2 value):             0.185
I^2 (residual heterogeneity / unaccounted variability): 49.33%
H^2 (unaccounted variability / sampling variability):   1.97
R^2 (amount of heterogeneity accounted for):            87.73%

Test for Residual Heterogeneity:
QE(df = 11) = 30.733, p-val = 0.001

Test of Moderators (coefficient 2):
QM(df = 1) = 28.911, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.282  0.187   1.507  0.132  -0.085   0.649      
ablat      -0.030  0.005  -5.377  &lt;.001  -0.040  -0.019  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Unconditional Model with Fixed Study Effects

tau^2 (estimated amount of residual heterogeneity):     0
tau (square root of estimated tau^2 value):             0
I^2 (residual heterogeneity / unaccounted variability): 0.00%
H^2 (unaccounted variability / sampling variability):   1.00

Tests for Residual Heterogeneity:
Wld(df = 11) = 25.095, p-val = 0.009
LRT(df = 11) = 25.014, p-val = 0.009

Test of Moderators (coefficient 2):
QM(df = 1) = 143.181, p-val &lt; .001

Model Results:

         estimate     se     zval   pval   ci.lb   ci.ub      
intrcpt     0.399  0.082    4.851  &lt;.001   0.238   0.560  *** 
ablat      -0.033  0.003  -11.966  &lt;.001  -0.039  -0.028  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(update_rma(res, model=&quot;CM.AL&quot;))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Conditional Model with Approximate Likelihood

tau^2 (estimated amount of residual heterogeneity):     0.032
tau (square root of estimated tau^2 value):             0.179
I^2 (residual heterogeneity / unaccounted variability): 45.97%
H^2 (unaccounted variability / sampling variability):   1.85

Tests for Residual Heterogeneity:
Wld(df = 11) = 29.895, p-val = 0.002
LRT(df = 11) = 30.013, p-val = 0.002

Test of Moderators (coefficient 2):
QM(df = 1) = 31.169, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.293  0.187   1.568  0.117  -0.073   0.659      
ablat      -0.030  0.005  -5.583  &lt;.001  -0.040  -0.019  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html#examples">the examples of the R help page <code>update.rma</code></a>.</p>
```
