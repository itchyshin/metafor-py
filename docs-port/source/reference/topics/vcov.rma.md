---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `vcov.rma`

```{raw} html
<p class="rd-title">Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="vcov.rma.html"><code>vcov.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>vcov</code>, <code>vcov.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../vcov.html"><code>vcov</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../as_vcovmat.html"><code>as_vcovmat</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../vcov_mat.html"><code>vcov_mat</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (numpy array) corresponding to the requested variance-covariance matrix.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;fixed&quot;</code></td><td>string to specify the type of variance-covariance matrix to return: type=&quot;fixed&quot; returns the variance-covariance matrix of the fixed effects (the default), type=&quot;obs&quot; (or equivalently, type=&quot;marginal&quot;) returns the marginal variance-covariance matrix of the effect size estimates, type=&quot;fitted&quot; returns the variance-covariance matrix of the fitted values, type=&quot;resid&quot; returns the variance-covariance matrix of the residuals. The values &quot;beta&quot; and &quot;alpha&quot; (location and scale coefficients of location-scale models) are also accepted, as in R.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr><tr data-args="m" data-r=""><td><code>m</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="rownames" data-r=""><td><code>rownames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="colnames" data-r=""><td><code>colnames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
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
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (81 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(vcov(res))</code></p><pre class="out">[[ 8.46570223e+02 -1.78375158e-01 -4.27217686e-01]
 [-1.78375158e-01  1.04735594e-04  8.89397020e-05]
 [-4.27217686e-01  8.89397020e-05  2.15614447e-04]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;marginal&quot;), dtype=float), 3))</code></p><pre class="out">[[0.436 0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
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
  0.182]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;fitted&quot;), dtype=float), 3))</code></p><pre class="out">[[ 0.075  0.066  0.037 -0.024  0.009  0.059  0.006 -0.014  0.018  0.034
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
   0.013  0.017  0.029]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;resid&quot;), dtype=float), 3))</code></p><pre class="out">[[ 0.361 -0.066 -0.037  0.024 -0.009 -0.059 -0.006  0.014 -0.018 -0.034
  -0.003 -0.012  0.011]
 [-0.066  0.233 -0.04  -0.011  0.009 -0.056  0.004  0.023 -0.012 -0.038
   0.007 -0.014  0.   ]
 [-0.037 -0.04   0.501 -0.014 -0.004 -0.032 -0.006  0.002 -0.013 -0.025
  -0.005 -0.015 -0.008]
 [ 0.024 -0.011 -0.014  0.025  0.022  0.006  0.005 -0.003  0.    -0.018
   0.004 -0.021 -0.047]
 [-0.009  0.009 -0.004  0.022  0.122 -0.006 -0.031 -0.036 -0.022 -0.004
  -0.032 -0.012 -0.008]
 [-0.059 -0.056 -0.032  0.006 -0.006  0.07  -0.005  0.01  -0.016 -0.03
  -0.003 -0.013  0.002]
 [-0.006  0.004 -0.006  0.005 -0.031 -0.005  0.308 -0.03  -0.019 -0.006
  -0.026 -0.013 -0.012]
 [ 0.014  0.023  0.002 -0.003 -0.036  0.01  -0.03   0.073 -0.019  0.001
  -0.032 -0.014 -0.02 ]
 [-0.018 -0.012 -0.013  0.    -0.022 -0.016 -0.019 -0.019  0.15  -0.013
  -0.019 -0.014 -0.01 ]
 [-0.034 -0.038 -0.025 -0.018 -0.004 -0.03  -0.006  0.001 -0.013  0.16
  -0.005 -0.015 -0.01 ]
 [-0.003  0.007 -0.005  0.004 -0.032 -0.003 -0.026 -0.032 -0.019 -0.005
   0.096 -0.013 -0.013]
 [-0.012 -0.014 -0.015 -0.021 -0.012 -0.013 -0.013 -0.014 -0.014 -0.015
  -0.013  0.628 -0.017]
 [ 0.011  0.    -0.008 -0.047 -0.008  0.002 -0.012 -0.02  -0.01  -0.01
  -0.013 -0.017  0.153]]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html#examples">the examples of the R help page <code>vcov.rma</code></a>.</p>
```
