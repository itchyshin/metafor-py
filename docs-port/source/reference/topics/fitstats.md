---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `fitstats`

```{raw} html
<p class="rd-title">Fit Statistics and Information Criteria for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="fitstats.html"><code>fitstats</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>fitstats</code>, <code>fitstats.rma</code>, <code>logLik.rma</code>, <code>deviance.rma</code>, <code>AIC.rma</code>, <code>BIC.rma</code>, <code>nobs.rma</code>, <code>df.residual.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../fitstats.html"><code>fitstats</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../df_residual.html"><code>df_residual</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../nobs.html"><code>nobs</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../logLik.html"><code>logLik</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../deviance.html"><code>deviance</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../AIC.html"><code>AIC</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../BIC.html"><code>BIC</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>fitstats returns a dict mapping each model name (or &quot;ML&quot;/&quot;REML&quot; for a single model) to a named vector with logLik, deviance, AIC, BIC, and AICc; in R it is a data frame with one column per model. logLik returns the (restricted) log-likelihood of the model evaluated at the estimated coefficient(s) as a number (R: an object of class logLik). deviance returns a number with the corresponding deviance. AIC and BIC return either a number with the corresponding AIC, AICc, or BIC or, for several models, a dict with the number of parameters in each model (df) and the AIC, AICc, or BIC (R: a data frame). df_residual returns the residual degrees of freedom. nobs returns the number of observations (effect size estimates) or, when all=True, a named vector with the counts studies, data, subset, not.na, effective, and df.residual.</p></div>
```

## Description

```{raw} html
<p>Functions to extract the log-likelihood, deviance, AIC, BIC, and AICc values from fitted models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

fitstats(x, *others, REML=None, names=None)
# S3 method for class 'rma'
fitstats(x, *others, REML=None, names=None)
# S3 method for class 'rma'
logLik(x, REML=None)
# S3 method for class 'rma'
deviance(x, REML=None)
# S3 method for class 'rma'
AIC(x, *others, k=2, correct=False, names=None, REML=False)
# S3 method for class 'rma'
BIC(x, *others, names=None, REML=False)
# S3 method for class 'rma'
df_residual(x, **ddd)
# S3 method for class 'rma'
nobs(x, all=False, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model (from rma_uni, rma_mh, rma_peto, rma_glmm, or rma_mv).<br><span class="small">Python: Named x in Python.</span></td></tr><tr data-args="others ddd" data-r="..."><td><code>*others</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Optionally more fitted models (only for fitstats, AIC, and BIC).</td></tr><tr data-args="REML" data-r="REML"><td><code>REML</code></td><td><code>REML</code></td><td><code>None</code></td><td>Whether the regular or restricted likelihood function should be used to obtain the fit statistics and information criteria. None uses the method of estimation (i.e., True if the model was fitted with method=&quot;REML&quot; and False otherwise).<br><span class="small">Python: Fitstats, logLik, deviance.</span></td></tr><tr data-args="k" data-r="k"><td><code>k</code></td><td><code>k</code></td><td><code>2</code></td><td>Penalty per parameter. k=2 is the classical AIC.<br><span class="small">Python: Accepted, but not used yet: the stored AIC (penalty 2) is always returned.</span></td></tr><tr data-args="correct" data-r="correct"><td><code>correct</code></td><td><code>correct</code></td><td><code>False</code></td><td>Whether the regular (default) or corrected AIC (i.e., AICc) should be returned.<br><span class="small">Python: AIC only.</span></td></tr><tr data-args="all" data-r="all"><td><code>all</code></td><td><code>all</code></td><td><code>False</code></td><td>Whether various ways to count the number of observations should be returned.<br><span class="small">Python: Nobs only.</span></td></tr><tr data-args="names" data-r=""><td><code>names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Names for the models (column names for fitstats, row names for AIC and BIC). The default is obj1, obj2, ... (R uses the names of the model objects in the call).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>For <code>fitstats</code>, a data frame with the (restricted) log-likelihood, deviance, AIC, BIC, and AICc values for each model passed to the function.</p><p>For <code>logLik</code>, an object of class <code>&quot;logLik&quot;</code>, providing the (restricted) log-likelihood of the model evaluated at the estimated coefficient(s).</p><p>For <code>deviance</code>, a numeric value with the corresponding deviance.</p><p>For <code>AIC</code> and <code>BIC</code>, either a numeric value with the corresponding AIC, AICc, or BIC or a data frame with rows corresponding to the models and columns representing the number of parameters in the model (<code>df</code>) and the AIC, AICc, or BIC.</p><p>For <code>df.residual</code>, the residual degrees-of-freedom.</p><p>For <code>nobs</code>, the number of observations (effect size estimates) or a vector based on various ways to count the number of observations (when <code>all=TRUE</code>).</p>
```

## Note

```{raw} html
<p>Variance components in the model (e.g., $\tau^2$ in random/mixed-effects models fitted with rma_uni) are counted as additional parameters in the calculation of the AIC, BIC, and AICc. Also, the fixed effects are counted as parameters in the calculation of the AIC, BIC, and AICc even when using REML estimation.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/fitstats.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res1 = rma("yi", "vi", data=dat, method="ML")
### random-effects model
### mixed-effects model with absolute latitude and publication year as moderators
res2 = rma("yi", "vi", mods="~ ablat + year", data=dat, method="ML")
### compare fit statistics
print(fitstats(res1, res2, names=["res1", "res2"]))
### log-likelihoods
print(logLik(res1)); print(logLik(res2))
### deviances
print(deviance(res1)); print(deviance(res2))
### AIC, AICc, and BIC values
print(AIC(res1, res2, names=["res1", "res2"]))
print(AIC(res1, res2, correct=True, names=["res1", "res2"]))
print(BIC(res1, res2, names=["res1", "res2"]))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (13 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(fitstats(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">              res1      res2
logLik   -12.66508 -7.646115
deviance  37.11602 27.078099
AIC       29.33015 23.292231
BIC       30.46005 25.552028
AICc      30.53015 28.292231</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(logLik(res1))</code></p><pre class="out">-12.665076348276836</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(logLik(res2))</code></p><pre class="out">-7.646115373297084</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(deviance(res1))</code></p><pre class="out">37.11602097006506</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(deviance(res2))</code></p><pre class="out">27.078099020105554</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(AIC(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;AIC&#x27;: array([29.3301527 , 23.29223075]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(AIC(res1, res2, correct=True, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;AICc&#x27;: array([30.5301527 , 28.29223075]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(BIC(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;BIC&#x27;: array([30.46005141, 25.55202818]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html#examples">the examples of the R help page <code>fitstats</code></a>.</p>
```
