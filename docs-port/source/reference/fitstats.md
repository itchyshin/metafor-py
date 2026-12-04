```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fitstats`

```{raw} html
<p class="rd-title sig-summary">Fit Statistics and Information Criteria for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fitstats(x, *others, REML=None, names=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1578-L1594">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html"><code>fitstats</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: fitstats.rma(): a (5 x n) matrix with rows logLik, deviance, AIC, BIC, AICc; returned as
{column name: {row name: value}} (columns are &#x27;ML&#x27;/&#x27;REML&#x27; for one model).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>fitstats returns a dict mapping each model name (or &quot;ML&quot;/&quot;REML&quot; for a single model) to a named vector with logLik, deviance, AIC, BIC, and AICc; in R it is a data frame with one column per model. logLik returns the (restricted) log-likelihood of the model evaluated at the estimated coefficient(s) as a number (R: an object of class logLik). deviance returns a number with the corresponding deviance. AIC and BIC return either a number with the corresponding AIC, AICc, or BIC or, for several models, a dict with the number of parameters in each model (df) and the AIC, AICc, or BIC (R: a data frame). df_residual returns the residual degrees of freedom. nobs returns the number of observations (effect size estimates) or, when all=True, a named vector with the counts studies, data, subset, not.na, effective, and df.residual.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model (from rma_uni, rma_mh, rma_peto, rma_glmm, or rma_mv).<br><span class="small">Python: Named x in Python.</span></td></tr><tr data-args="others" data-r="..."><td><code>*others</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Optionally more fitted models (only for fitstats, AIC, and BIC).</td></tr><tr data-args="REML" data-r="REML"><td><code>REML</code></td><td><code>REML</code></td><td><code>None</code></td><td>Whether the regular or restricted likelihood function should be used to obtain the fit statistics and information criteria. None uses the method of estimation (i.e., True if the model was fitted with method=&quot;REML&quot; and False otherwise).<br><span class="small">Python: Fitstats, logLik, deviance.</span></td></tr><tr data-args="" data-r="k"><td><em>not an argument of fitstats</em></td><td><code>k</code></td><td><code>n/a</code></td><td>Penalty per parameter. k=2 is the classical AIC.<br><span class="small">Python: Accepted, but not used yet: the stored AIC (penalty 2) is always returned.</span><br><span class="small">Python: taken by <a href="AIC.html"><code>AIC</code></a> (<code>k</code>, default <code>2</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="correct"><td><em>not an argument of fitstats</em></td><td><code>correct</code></td><td><code>n/a</code></td><td>Whether the regular (default) or corrected AIC (i.e., AICc) should be returned.<br><span class="small">Python: AIC only.</span><br><span class="small">Python: taken by <a href="AIC.html"><code>AIC</code></a> (<code>correct</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="all"><td><em>not an argument of fitstats</em></td><td><code>all</code></td><td><code>n/a</code></td><td>Whether various ways to count the number of observations should be returned.<br><span class="small">Python: Nobs only.</span><br><span class="small">Python: taken by <a href="nobs.html"><code>nobs</code></a> (<code>all</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="names" data-r=""><td><code>names</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Names for the models (column names for fitstats, row names for AIC and BIC). The default is obj1, obj2, ... (R uses the names of the model objects in the call).</td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

              res1      res2
logLik   -12.66508 -7.646115
deviance  37.11602 27.078099
AIC       29.33015 23.292231
BIC       30.46005 25.552028
AICc      30.53015 28.292231
-12.665076348276836
-7.646115373297084
37.11602097006506
27.078099020105554
{'df': array([2., 4.]), 'AIC': array([29.3301527 , 23.29223075]), '.rownames': ['res1', 'res2']}
{'df': array([2., 4.]), 'AICc': array([30.5301527 , 28.29223075]), '.rownames': ['res1', 'res2']}
{'df': array([2., 4.]), 'BIC': array([30.46005141, 25.55202818]), '.rownames': ['res1', 'res2']}
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html#examples">the examples of the R help page <code>fitstats</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line). For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)</dd>
<dt>R reference cases</dt><dd>1144</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1103 of the 1144 R cases matched, 41 did not; 32 of the 1144 are R errors, which Python also raised with the same text in 32; largest relative gap among passing value cases 3.3e-08 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>sigma() is missing for rma_uni and rma_ls (32 cases). Location-scale fits: se.alpha differs by 8e-7 relative (ML) and 2.5e-5 (REML) (4 cases). vcov(type obs or resid) under na.exclude returns fewer rows than R (2 cases). The na.action argument is accepted although R disregards it (3 cases, a implementation extension).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Names are compared only where the Python result carries names; 363 of the 1144 cases are not checked for names. </p>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>169 of the 175 R cases matched, 6 did not; 17 of the 175 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 6.1e-11 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match: 5 with type, length or names of a returned item differ; 1 with numeric difference beyond the tolerance; largest relative gap listed among them 3.6e-05; first ids predict/vcov, anova/X-contrast, anova/att-ls</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
<div class="notice"><p><strong>Caution.</strong> logLik, deviance, AIC, BIC, nobs and df_residual are not named in the recorded test reports against R <code>metafor</code> 5.3-4, so they have no group result of their own (fitstats returns logLik, deviance, AIC, BIC and AICc together; its group result is for the result-methods group as a whole, and the reports do not say whether these statistics are inside that count). Against R 5.3-4 they were checked in one worked example only (the REML example on the Examples pages): logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R&#x27;s rounded printed text, which matches; nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an rma_mv ML fit (2.9e-8 relative).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fitstats(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html"><code>fitstats</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/fitstats.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/fitstats.html"><code>fitstats</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/fitstats.html"><code>fitstats</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>fitstats</code>, <code>fitstats.rma</code>.</p>
<p>R help page: <a href="topics/fitstats.html"><code>fitstats</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
