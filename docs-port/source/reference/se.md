```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `se`

```{raw} html
<p class="rd-title sig-summary">Extract the Standard Errors from Fitted Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.se(object, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L589-L593">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/se.html"><code>se</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: se(object, ...): standard errors of the model coefficients (se.rma for rma objects, se.default else).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A vector with the standard errors (a NamedVec with the coefficient names). For location-scale models the result has parts beta and alpha, and for selection models beta and delta.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model (from rma(), rma_uni(), rma_mh(), rma_peto(), rma_glmm() or rma_mv()). The default method also accepts other objects with a vcov() method (for example Matreg fits).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (passed on to vcov() by the default method).<br><span class="small">Python: also accepted here: <code>type</code> (For location-scale models and selection models, &quot;beta&quot;, &quot;alpha&quot; or &quot;delta&quot; returns only the standard errors of that part.)</span></td></tr><tr data-args="" data-r=""><td><code>type</code><br><em>not an argument of se</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> For location-scale models and selection models, &quot;beta&quot;, &quot;alpha&quot; or &quot;delta&quot; returns only the standard errors of that part.<br><span class="small">Python: taken by <a href="se_rma.html"><code>se_rma</code></a> (<code>type</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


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

     intrcpt        ablat         year 
-3.545505079 -0.028011275  0.001907557 
    intrcpt       ablat        year 
29.09587983  0.01023404  0.01468382
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/se.html#examples">the examples of the R help page <code>se</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong). Its group was also run in a translation test (4 tests, each against a stored R <code>metafor</code> 5.3-4 output file on simulated data; in the run for this documentation build 2 passed, 2 failed). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.</p><p>The name appears in project notes (overall summary of the recorded R comparison): 3 line(s); project notes (rma.glmm and utilities comparison record): 7 line(s); project notes (independent check of conv_fivenum and selmodel stepcon, round 17): 4 line(s); project notes (independent check of conv_fivenum and selmodel stepcon, round 18): 7 line(s); test record of the newly translated groups (R-reference tests run for this site build): 1 line(s); project notes (fresh comparison with R 5.3-4, 3 December 2026): 2 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.se(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/se.html"><code>se</code></a> (<a href="https://wviechtb.github.io/metafor/reference/se.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/se.html"><code>se</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/se.html"><code>se</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/se.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>se</code>, <code>se.default</code>, <code>se.rma</code>.</p>
<p>R help page: <a href="topics/se.html"><code>se</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
