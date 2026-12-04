```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fit_call`

```{raw} html
<p class="rd-title sig-summary">Model Updating for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fit_call(fn, *args, **kwargs)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_rma_model_object_utilities.py#L482-L503">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html"><code>update.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Fit ``fn(*args, **kwargs)`` and record the matched call on the result (R keeps ``res$call``).  Argument names
of the model-fitting functions may be abbreviated as in R (see :func:`_match_formals`).</pre></details><h4 class="py-notes-h">Note</h4><p>Based on R&#x27;s update.default, with changes made by Wolfgang Viechtbauer so that the formula updating works with the (somewhat non-standard) interface of the rma.uni, rma.glmm, and rma.mv functions.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>R stores the call in every fitted object.</li><li>In Python the call is stored when the model is fitted through fit_call(fn, *args, **kwargs), for example res = fit_call(rma, &quot;yi&quot;, &quot;vi&quot;, data=dat); update_rma() raises an error for an object without a stored call.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>If evaluate=True, the refitted model (with its updated call stored); otherwise the updated call, an RmaCall object that can be called to fit the model.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of fit_call</em></td><td><code>object</code></td><td><code>n/a</code></td><td>An object of class &quot;rma&quot;.<br><span class="small">Python: A fitted model created through fit_call(), so that its call is stored.</span><br><span class="small">Python: taken by <a href="update_rma.html"><code>update_rma</code></a> (<code>x</code>, default <code>required</code>), <a href="update.html"><code>update</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="formula."><td><em>not an argument of fit_call</em></td><td><code>formula.</code></td><td><code>n/a</code></td><td>Changes to the formula. See &#x27;Details&#x27;.<br><span class="small">Python: A formula string such as &quot;~ ablat + year&quot; or &quot;~ . - year&quot;; ignored for rma_mh and rma_peto fits, as in R.</span><br><span class="small">Python: taken by <a href="update_rma.html"><code>update_rma</code></a> (<code>formula_</code>, default <code>None</code>), <a href="update.html"><code>update</code></a> (<code>formula_</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="args kwargs" data-r="..."><td><code>*args</code>, <code>**kwargs</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Additional arguments to the call, or arguments with changed values.<br><span class="small">Python: Any keyword argument of the fitting function, for example method=&quot;ML&quot; or mods=&quot;~ ablat&quot;.</span></td></tr><tr data-args="" data-r="evaluate"><td><em>not an argument of fit_call</em></td><td><code>evaluate</code></td><td><code>n/a</code></td><td>Logical to specify whether to evaluate the new call or just return the call.<br><span class="small">Python: taken by <a href="update_rma.html"><code>update_rma</code></a> (<code>evaluate</code>, default <code>True</code>), <a href="update.html"><code>update</code></a> (<code>evaluate</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="fn" data-r=""><td><code>fn</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of fit_call</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="update_rma.html"><code>update_rma</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="fit_call.html"><code>fit_call</code></a>: fit a model and keep the call, so that it can be refitted later</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.313 (SE = 0.166)
tau (square root of estimated tau^2 value):      0.560
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.233, p-val < .001

Model Results:

estimate     se    zval   pval   ci.lb   ci.ub      
  -0.715  0.180  -3.974  <.001  -1.067  -0.362  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.076 (SE = 0.059)
tau (square root of estimated tau^2 value):             0.276
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.733, p-val = 0.001

Test of Moderators (coefficient 2):
QM(df = 1) = 16.357, p-val < .001

Model Results:
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html#examples">the examples of the R help page <code>update.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 94 of 94).</strong> This name&#x27;s group (9 exported names) passed a translation test: 94 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 94 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fit_call(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html"><code>update.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/update.rma.html"><code>update.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R help page: <a href="topics/update.rma.html"><code>update.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>update.rma</code> under Inference Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
