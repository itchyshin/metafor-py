```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `deltamethod`

```{raw} html
<p class="rd-title sig-summary">Apply the (Multivariate) Delta Method</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.deltamethod(</span><span class="sig-l">    x, vcov=None, fun=None, order=1, level=None, H0=0, digits=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L347-L526">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/deltamethod.html"><code>deltamethod</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: deltamethod(x, vcov, fun, order = 1, level, H0 = 0, digits).

``x`` is a coefficient vector (then ``vcov`` is required) or a fitted model; ``fun`` a function of the
coefficients; ``order`` 1, 2 or 3 (number of Taylor terms in the variance approximation).</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, a function with one parameter receives the estimates as a numpy array; a function with p parameters receives them as p separate floats (matched by position).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A DeltaMethod object. It is printed like R&#x27;s print method (str() or print_deltamethod); extractor functions include coef_deltamethod and vcov_deltamethod (also the methods .coef() and .vcov()).</p><h4 class="py-notes-h">Examples</h4><p>The deltamethod() calls of the R example fail in R itself at the pinned version (R metafor 5.3-4).</p></div>
```

## Description

```{raw} html
<p>Function to apply the (multivariate) delta method to a set of estimates.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

deltamethod(x, vcov=None, fun=None, order=1, level=None, H0=0, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>Either a vector of estimates (list or numpy array) or a fitted model from which the model coefficients and their variance-covariance matrix can be extracted.</td></tr><tr data-args="vcov" data-r="vcov"><td><code>vcov</code></td><td><code>vcov</code></td><td><code>None</code></td><td>When x is a vector of estimates, the corresponding variance-covariance matrix (a vector is read as the variances). Ignored, with a warning, when x is a model object.</td></tr><tr data-args="fun" data-r="fun"><td><code>fun</code></td><td><code>fun</code></td><td><code>None</code></td><td>A function to apply to the estimates (required).</td></tr><tr data-args="order" data-r="order"><td><code>order</code></td><td><code>order</code></td><td><code>1</code></td><td>1, 2, or 3 to determine whether the first-, second-, or third-order delta method should be used.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>Numeric value between 0 and 100 to specify the confidence interval level. If unspecified, this either defaults to 95 or, if possible, the corresponding value from the model object.</td></tr><tr data-args="H0" data-r="H0"><td><code>H0</code></td><td><code>H0</code></td><td><code>0</code></td><td>Value under the null hypothesis for the Wald-type test(s). Can also be a vector.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer (or dict with est, se, test, pval, ci) to specify the number of decimal places to which the printed results should be rounded.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>Let $\hat{\theta}$ denote a vector of $p$ estimates which can be specified via the x argument and let $\Sigma$ denote the corresponding $p \times p$ variance-covariance matrix, which can be specified via the vcov argument. If x is not a vector with estimates, then the function assumes that x is a model object and will try to extract the model coefficients and the corresponding variance-covariance matrix (in this case, the vcov argument is ignored).</p><p>Let $f(\cdot)$ be a function, specified via the fun argument, with $p$ inputs/arguments (or with a single argument that is assumed to be a vector of length $p$), which returns a numeric vector of $q$ transformed estimates. Then the function computes $f(\hat{\theta})$ and the corresponding variance-covariance matrix of the transformed estimates using the multivariate delta method (e.g., van der Vaart, 1998) with $\text{Var}[f(\hat{\theta})] = \nabla f(\hat{\theta})&#x27; \cdot \Sigma \cdot \nabla f(\hat{\theta})$ where $\nabla f(\hat{\theta})$ denotes the gradient of $f(\cdot)$ evaluated at $\hat{\theta}$. The function computes the gradient numerically using central finite differences of accuracy order 4 (R uses the derivative function of the calculus package).</p><p>The function may return a number, a list, a numpy array, or a dict (whose keys then become the names of the transformed estimates).</p><p>When order=2, then the second-order delta method is used. For this, the variance-covariance matrix of the transformed estimates is approximated by $\text{Var}[f(\hat{\theta})] = \nabla f(\hat{\theta})&#x27; \cdot \Sigma \cdot \nabla f(\hat{\theta}) + \tfrac{1}{2} \text{trace}(H \cdot \Sigma \cdot H \cdot \Sigma)$ where $H$ denotes the Hessian matrix evaluated at $\hat{\theta}$.</p><p>When order=3, then the third-order delta method is used. For this, the variance-covariance matrix of the transformed estimates is approximated by $\text{Var}[f(\hat{\theta})] = \text{Cov}(L,L) + \text{Cov}(Q,Q) + \text{Cov}(L,C) + \text{Cov}(C,L) + \text{Cov}(C,C)$ where $L$, $Q$, and $C$ denote the linear, quadratic, and cubic terms in the Taylor expansion of $f(\cdot)$.</p><p>The function also computes Wald-type tests and confidence intervals for the $q$ transformed estimates. The level argument can be used to control the confidence interval level.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;deltamethod&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>tab</code></td><td><code>tab</code></td><td>A dict with the row names and the columns estimate, se, zval, pval, ci.lb, ci.ub (transformed estimates, standard errors, test statistics, p-values, and lower/upper confidence interval bounds).</td></tr><tr><td><code>vcov_</code></td><td><code>vcov</code></td><td>The variance-covariance matrix of the transformed estimates (numpy array; the method .vcov() returns it with names).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>Some additional elements (level, digits, vcov_names).</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function. Extractor functions include <code>coef</code> and <code>vcov</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>van der Vaart, A. W. (1998). Asymptotic statistics. Cambridge, UK: Cambridge University Press.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="conv_delta.html"><code>conv_delta</code></a>: transform effect sizes and their variances with the delta method</li><li><a href="coef_deltamethod.html"><code>coef_deltamethod</code></a>: the estimates of a delta method result</li><li><a href="vcov_deltamethod.html"><code>vcov_deltamethod</code></a>: the covariance matrix of a delta method result</li><li><a href="print_deltamethod.html"><code>print_deltamethod</code></a>: print a delta method result</li></ul>
```

## Examples

```{raw} html
<p class="small own-example">A short example that calls <code>deltamethod</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import load_dataset, escalc, rma, deltamethod

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

# pooled log risk ratio; the delta method gives a standard error and interval for the risk ratio exp(b)
res = rma("yi", "vi", data=dat)
print(deltamethod(res, fun=lambda b: np.exp(b)))

# meta-regression with latitude and allocation method: difference between the two allocation coefficients
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(deltamethod(res, fun=lambda b1, b2, b3, b4: b3 - b4))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


estimate      se    zval    pval   ci.lb   ci.ub      
  0.4894  0.0880  5.5623  <.0001  0.3170  0.6619  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


estimate      se     zval    pval    ci.lb   ci.ub    
 -0.3260  0.3104  -1.0501  0.2937  -0.9343  0.2824    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```{raw} html
<p class="small">The example of the help page <code>deltamethod</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/deltamethod.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{raw} html
<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R's example: <code>transf.ztor()</code>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

from metafor import vec2mat
from metafor import deltamethod
from metafor import Factor
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

LV = ["acog.perf", "asom.perf", "conf.perf", "acog.asom", "acog.conf", "asom.conf"]

# copy data into 'dat'; construct dataset and var-cov matrix of the correlations
############################################################################
### copy data into 'dat'
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(load_dataset("dat.craft2003")))
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}
dat["var1.var2"] = Factor(dat["var1.var2"], levels=LV)
### construct dataset and var-cov matrix of the correlations
### turn var1.var2 into a factor with the desired order of levels
### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
print(res)
### restructure estimated mean correlations into a 4x4 matrix
R = vec2mat(np.ravel(res.beta))   # coef(res): the exported coef() rejects rma.mv fits ("must be an object of class rma")
print(np.round(R, 3))
### check that order in vcov(res) corresponds to order in R
print(np.round(res.vb, 4))
# regression model with 'perf' as outcome and 'acog', 'asom', 'conf' as predictors
### fit regression model with 'perf' as outcome and 'acog', 'asom', and 'conf' as predictors
print(matreg(1, [2, 3, 4], R=(R, ["perf", "acog", "asom", "conf"]), V=res.vb))
# L38 and L44 (deltamethod(coef(res), res.vb, fun=...)) fail in R itself, so they are not translated

# r-to-z transformed correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(load_dataset("dat.craft2003")), rtoz=True)
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}
dat["var1.var2"] = Factor(dat["var1.var2"], levels=LV)
### same analysis but using the deltamethod() function
### using a function that takes a vector as input
############################################################################
### construct dataset and var-cov matrix of the r-to-z transformed correlations
### turn var1.var2 into a factor with the desired order of levels
### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
print(res)
# L66 and L71 (deltamethod(res, fun=...)) fail in R itself, so they are not translated

### estimate the difference between r(acog,perf) and r(asom,perf)
### using a function that takes a vector as input
############################################################################
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Multivariate Meta-Analysis Model (k = 51; method: REML)

Variance Components:

outer factor: study     (nlvls = 9)
inner factor: var1.var2 (nlvls = 6)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    0.1611  0.4014      9     no  acog.perf 
tau^2.2    0.0604  0.2459      9     no  asom.perf 
tau^2.3    0.0468  0.2163      8     no  conf.perf 
tau^2.4    0.0047  0.0683      9     no  acog.asom 
tau^2.5    0.0125  0.1119      8     no  acog.conf 
tau^2.6    0.0111  0.1052      8     no  asom.conf 

           rho.acg.p  rho.asm.p  rho.cnf.  rho.acg.s  rho.acg.c  rho.asm.c   
acog.perf          1                                                         
asom.perf     0.9497          1                                              
conf.perf    -0.6178    -0.5969         1                                    
acog.asom     0.5491     0.4604   -0.9345          1                         
acog.conf     0.0432    -0.0495    0.7023    -0.6961          1              
asom.conf     0.3532     0.2688   -0.1311    -0.0891     0.4193          1   
           acg.p  asm.p  cnf.  acg.s  acg.c  asm.c 
acog.perf      -      9     8      9      8      8 
asom.perf     no      -     8      9      8      8 
conf.perf     no     no     -      8      8      8 
acog.asom     no     no    no      -      8      8 
acog.conf     no     no    no     no      -      8 
asom.conf     no     no    no     no     no      - 

Test for Residual Heterogeneity:
QE(df = 45) = 334.8358, p-val < .0001

Test of Moderators (coefficients 1:6):
QM(df = 6) = 596.7709, p-val < .0001

Model Results:

                    estimate      se     zval    pval    ci.lb    ci.ub      
var1.var2acog.perf   -0.0600  0.1408  -0.4264  0.6698  -0.3359   0.2159      
var1.var2asom.perf   -0.1423  0.0917  -1.5527  0.1205  -0.3220   0.0373      
var1.var2conf.perf    0.3167  0.0847   3.7393  0.0002   0.1507   0.4827  *** 
var1.var2acog.asom    0.5671  0.0367  15.4640  <.0001   0.4953   0.6390  *** 
var1.var2acog.conf   -0.4888  0.0509  -9.6048  <.0001  -0.5886  -0.3891  *** 
var1.var2asom.conf   -0.4750  0.0506  -9.3900  <.0001  -0.5741  -0.3758  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

[[ 1.    -0.06  -0.142  0.317]
 [-0.06   1.     0.567 -0.489]
 [-0.142  0.567  1.    -0.475]
 [ 0.317 -0.489 -0.475  1.   ]]
[[ 0.0198  0.0115 -0.0069  0.0017  0.0004  0.0018]
 [ 0.0115  0.0084 -0.0043  0.0009 -0.0002  0.001 ]
 [-0.0069 -0.0043  0.0072 -0.0017  0.0023 -0.0004]
 [ 0.0017  0.0009 -0.0017  0.0013 -0.0009 -0.0004]
 [ 0.0004 -0.0002  0.0023 -0.0009  0.0026  0.0011]
 [ 0.0018  0.001  -0.0004 -0.0004  0.0011  0.0026]]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/deltamethod.html#examples">the examples of the R help page <code>deltamethod</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong). Its group was also run in a translation test (4 tests, each against a stored R <code>metafor</code> 5.3-4 output file on simulated data; in the run for this documentation build 2 passed, 2 failed). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.deltamethod(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/deltamethod.html"><code>deltamethod</code></a> (<a href="https://wviechtb.github.io/metafor/reference/deltamethod.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/deltamethod.html"><code>deltamethod</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/deltamethod.html"><code>deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/deltamethod.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>deltamethod</code>.</p>
<p>R help page: <a href="topics/deltamethod.html"><code>deltamethod</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
