```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fitted`

```{raw} html
<p class="rd-title sig-summary">Fitted Values for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fitted(x, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L2131-L2139">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html"><code>fitted.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: fitted.rma() (rma.ls: dict(location, scale)).  ``na_action`` plays R&#x27;s ``options(na.action)``; by
default the value the model was fitted with (&quot;na.omit&quot; unless given).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A numpy array with the fitted values (studies with missing values are left out). For location-scale models, a dict with entries &quot;location&quot; and &quot;scale&quot;.</p></div>
```

## Description

```{raw} html
<p>Function to compute the fitted values for fitted rma models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
fitted(x, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (ignored).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>A vector with the fitted values.</p>
```

## Note

```{raw} html
<p>The predict function also provides standard errors and confidence intervals for the fitted values. Best linear unbiased predictions (BLUPs) that combine the fitted values based on the fixed effects and the estimated contributions of the random effects can be obtained with blup (only for rma_uni fits).</p><p>For models not involving moderators, the fitted values are all identical to the estimated value of the model intercept.</p>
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
<ul class="see-also"><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="blup.html"><code>blup</code></a>: best linear unbiased predictions of the true effects of the studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/fitted.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### compute the fitted values
print(fitted(res))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

[-1.06208094 -1.36829741 -0.98316771 -1.230852   -0.14604249 -1.05254316
 -0.31411014 -0.1326896  -0.54773813 -0.98126015 -0.28419131 -0.71389822
 -0.70054533]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html#examples">the examples of the R help page <code>fitted.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 169 of 175 recorded R cases; the record lists gaps (see the gap line). Some related entries on the Compared with R page have no comparison on record. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>169 of the 175 R cases matched, 6 did not; 17 of the 175 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 6.1e-11 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match: 5 with type, length or names of a returned item differ; 1 with numeric difference beyond the tolerance; largest relative gap listed among them 3.6e-05; first ids predict/vcov, anova/X-contrast, anova/att-ls</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_uni_methods">this group on the Verification page</a>.</p>
<div class="notice"><p><strong>Caution.</strong> logLik, deviance, AIC, BIC, nobs and df_residual are not named in the recorded test reports against R <code>metafor</code> 5.3-4, so they have no group result of their own (fitstats returns logLik, deviance, AIC, BIC and AICc together; its group result is for the result-methods group as a whole, and the reports do not say whether these statistics are inside that count). Against R 5.3-4 they were checked in one worked example only (the REML example on the Examples pages): logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R&#x27;s rounded printed text, which matches; nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an rma_mv ML fit (2.9e-8 relative).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fitted(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html"><code>fitted.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/fitted.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/fitted.html"><code>fitted</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/fitted.rma.html"><code>fitted.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>fitted.rma</code>.</p>
<p>R help page: <a href="topics/fitted.rma.html"><code>fitted.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
