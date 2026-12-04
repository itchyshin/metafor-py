```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_vcovmat`

```{raw} html
<p class="rd-title sig-summary">Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_vcovmat(m, rownames=None, colnames=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L196-L202">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">A matrix of class &#x27;vcovmat&#x27; (what vcov(type=&#x27;obs&#x27;/&#x27;fitted&#x27;/&#x27;resid&#x27;) returns in R).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (numpy array) corresponding to the requested variance-covariance matrix.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of as_vcovmat</em></td><td><code>object</code></td><td><code>n/a</code></td><td>a fitted rma model.<br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>x</code>, default <code>required</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="type"><td><em>not an argument of as_vcovmat</em></td><td><code>type</code></td><td><code>n/a</code></td><td>string to specify the type of variance-covariance matrix to return: type=&quot;fixed&quot; returns the variance-covariance matrix of the fixed effects (the default), type=&quot;obs&quot; (or equivalently, type=&quot;marginal&quot;) returns the marginal variance-covariance matrix of the effect size estimates, type=&quot;fitted&quot; returns the variance-covariance matrix of the fitted values, type=&quot;resid&quot; returns the variance-covariance matrix of the residuals. The values &quot;beta&quot; and &quot;alpha&quot; (location and scale coefficients of location-scale models) are also accepted, as in R.<br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>type</code>, default <code>&quot;fixed&quot;</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>type</code>, default <code>&quot;fixed&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of as_vcovmat</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr><tr data-args="m" data-r=""><td><code>m</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="rownames" data-r=""><td><code>rownames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="colnames" data-r=""><td><code>colnames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of as_vcovmat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>x</code>, default <code>required</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (19 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_vcovmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.rma</code>.</p>
<p>R help page: <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>vcov.rma</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
