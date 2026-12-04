```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `coef`

```{raw} html
<p class="rd-title sig-summary">Extract the Model Coefficients and Coefficient Table from &#x27;rma&#x27; and &#x27;summary.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.coef(x, type=None, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L2005-L2036">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html"><code>coef.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: coef.rma(): named vector of the model coefficients (ls: list(beta, alpha); selmodel: list(beta, delta));
also coef.matreg().</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>coef returns the estimated model coefficient(s) as a NamedVec (a dict-like vector) named by the coefficient names. The coefficient table of R&#x27;s coef(summary(x)) is a data frame with the elements below; when the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval. coef(summary(res)) is not available in Python yet; the table columns are the fit&#x27;s attributes res.beta, res.se, res.zval, res.pval, res.ci_lb and res.ci_ub.</p><h4 class="py-notes-h">Examples</h4><p>The R examples translated line by line; the coefficient table of coef(summary(res)) is taken from the fit&#x27;s fields.</p></div>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

     intrcpt        ablat         year 
-3.545505079 -0.028011275  0.001907557 

Mixed-Effects Model (k = 13; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html#examples">the examples of the R help page <code>coef.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line).</p></div>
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
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.coef(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/coef.permutest.rma.uni.html"><code>coef.permutest.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/coef.permutest.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html"><code>coef.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/coef.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/coef.html"><code>coef</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/coef.rma.html"><code>coef.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/coef.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>coef.deltamethod</code>, <code>coef.matreg</code>, <code>coef.permutest.rma.uni</code>, <code>coef.rma</code>, <code>coef.summary.rma</code>.</p>
<p>R help page: <a href="topics/coef.rma.html"><code>coef.rma</code></a> (translated for Python on this page). Also documented on: <a href="topics/coef.permutest.rma.uni.html"><code>coef.permutest.rma.uni</code></a>, <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a>, <a href="topics/methods.matreg.html"><code>methods.matreg</code></a>.</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
