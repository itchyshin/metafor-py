```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcov`

```{raw} html
<p class="rd-title sig-summary">Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcov(x, type=&quot;fixed&quot;, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L2065-L2128">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: vcov.rma() (all rma classes), vcov.matreg() and vcov.deltamethod().</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (numpy array) corresponding to the requested variance-covariance matrix.</p></div>
```

## Description

```{raw} html
<p>Function to extract various types of variance-covariance matrices from fitted rma models. By default, the variance-covariance matrix of the fixed effects is returned.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
vcov(x, type="fixed", **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;fixed&quot;</code></td><td>string to specify the type of variance-covariance matrix to return: type=&quot;fixed&quot; returns the variance-covariance matrix of the fixed effects (the default), type=&quot;obs&quot; (or equivalently, type=&quot;marginal&quot;) returns the marginal variance-covariance matrix of the effect size estimates, type=&quot;fitted&quot; returns the variance-covariance matrix of the fitted values, type=&quot;resid&quot; returns the variance-covariance matrix of the residuals. The values &quot;beta&quot; and &quot;alpha&quot; (location and scale coefficients of location-scale models) are also accepted, as in R.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr><tr data-args="" data-r=""><td><code>m</code><br><em>not an argument of vcov</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>m</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>rownames</code><br><em>not an argument of vcov</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>rownames</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>colnames</code><br><em>not an argument of vcov</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>colnames</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Note that type=&quot;obs&quot; currently only works for models fitted with rma_uni and rma_mv.</p><p>For models fitted with rma_uni, the marginal variance-covariance matrix of the effect size estimates is a diagonal matrix with $\hat{\tau}^2 + v_i$ along the diagonal, where $\hat{\tau}^2$ is the estimated amount of (residual) heterogeneity (set to 0 in equal-effects models) and $v_i$ is the sampling variance of the $i$th study.</p><p>For models fitted with rma_mv, the structure can be more complex and depends on the random effects included in the model.</p><p>For location-scale models, type=&quot;fixed&quot; returns a ListRma with the matrices of the location (beta) and scale (alpha) coefficients.</p>
```

## Value

```{raw} html
<p>A matrix corresponding to the requested variance-covariance matrix.</p>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/vcov.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, vcov

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### var-cov matrix of the fixed effects (i.e., the model coefficients)
print(vcov(res))
### marginal var-cov matrix of the observed log risk ratios
print(np.round(np.asarray(vcov(res, type="marginal"), dtype=float), 3))
### var-cov matrix of the fitted values
print(np.round(np.asarray(vcov(res, type="fitted"), dtype=float), 3))
### var-cov matrix of the residuals
print(np.round(np.asarray(vcov(res, type="resid"), dtype=float), 3))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim

[[ 8.46570223e+02 -1.78375158e-01 -4.27217686e-01]
 [-1.78375158e-01  1.04735594e-04  8.89397020e-05]
 [-4.27217686e-01  8.89397020e-05  2.15614447e-04]]
[[0.436 0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.305 0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.526 0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.131 0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.162 0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.118 0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.334 0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.115 0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.167 0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.184 0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.123 0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.643
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.182]]
[[ 0.075  0.066  0.037 -0.024  0.009  0.059  0.006 -0.014  0.018  0.034
   0.003  0.012 -0.011]
 [ 0.066  0.072  0.04   0.011 -0.009  0.056 -0.004 -0.023  0.012  0.038
  -0.007  0.014 -0.   ]
 [ 0.037  0.04   0.026  0.014  0.004  0.032  0.006 -0.002  0.013  0.025
   0.005  0.015  0.008]
 [-0.024  0.011  0.014  0.106 -0.022 -0.006 -0.005  0.003 -0.     0.018
  -0.004  0.021  0.047]
 [ 0.009 -0.009  0.004 -0.022  0.04   0.006  0.031  0.036  0.022  0.004
   0.032  0.012  0.008]
 [ 0.059  0.056  0.032 -0.006  0.006  0.048  0.005 -0.01   0.016  0.03
   0.003  0.013 -0.002]
 [ 0.006 -0.004  0.006 -0.005  0.031  0.005  0.026  0.03   0.019  0.006
   0.026  0.013  0.012]
 [-0.014 -0.023 -0.002  0.003  0.036 -0.01   0.03   0.042  0.019 -0.001
   0.032  0.014  0.02 ]
 [ 0.018  0.012  0.013 -0.     0.022  0.016  0.019  0.019  0.017  0.013
   0.019  0.014  0.01 ]
 [ 0.034  0.038  0.025  0.018  0.004  0.03   0.006 -0.001  0.013  0.024
   0.005  0.015  0.01 ]
 [ 0.003 -0.007  0.005 -0.004  0.032  0.003  0.026  0.032  0.019  0.005
   0.027  0.013  0.013]
 [ 0.012  0.014  0.015  0.021  0.012  0.013  0.013  0.014  0.014  0.015
   0.013  0.015  0.017]
 [-0.011 -0.     0.008  0.047  0.008 -0.002  0.012  0.02   0.01   0.01
   0.013  0.017  0.029]]
[[ 0.361 -0.066 -0.037  0.024 -0.009 -0.059 -0.006  0.014 -0.018 -0.034
  -0.003 -0.012  0.011]
 [-0.066  0.233 -0.04  -0.011  0.009 -0.056  0.004  0.023 -0.012 -0.038
   0.007 -0.014  0.   ]
 [-0.037 -0.04   0.501 -0.014 -0.004 -0.032 -0.006  0.002 -0.013 -0.025
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html#examples">the examples of the R help page <code>vcov.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)&quot;, matched: 10 of 15 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)&quot;, matched: 10 of 11 recorded R cases and the record lists gaps (see the gap line).</p></div>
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
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)</dd>
<dt>R reference cases</dt><dd>15</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 15 R cases matched, 5 did not; 0 of the 15 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>5 case(s) did not match: 5 with numeric difference beyond the tolerance; largest relative gap listed among them 1.4e-04; first ids lsanova/bcg-att, lsconfint/bcg-alpha1, lsvcov/bcg</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 11 R cases matched, 1 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 4.7e-09 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match: 1 with numeric difference beyond the tolerance; largest relative gap listed among them 1.5e-02; first ids selconfint/bcg-delta1</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcov(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/vcov.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vcov.html"><code>vcov</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.deltamethod</code>, <code>vcov.matreg</code>, <code>vcov.rma</code>.</p>
<p>R help page: <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> (translated for Python on this page). Also documented on: <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a>, <a href="topics/methods.matreg.html"><code>methods.matreg</code></a>.</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
