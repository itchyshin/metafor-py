```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `sigma`

```{raw} html
<p class="rd-title sig-summary">Extractor Functions for Matreg Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.sigma(x, REML=None, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1690-L1711">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: sigma.matreg() for matreg fits (REML = TRUE default); every other rma object goes through
stats::sigma.default(): sqrt(deviance(x) / (nobs(x) - sum(!is.na(coef(x))))).</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python these are called as methods of the fitted object: res.coef(), res.vcov(), res.sigma(), res.logLik(), res.AIC(), res.BIC(); the module-level coef(), vcov(), logLik(), AIC() and BIC() functions are for fitted rma models.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Depending on the function, either a vector, a matrix, or a scalar with the extracted value(s).</p></div>
```

## Description

```{raw} html
<p>Various extractor functions for objects of class Matreg (R class &quot;matreg&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'matreg'
x.coef()
# S3 method for class 'matreg'
x.vcov()
# S3 method for class 'matreg'
x.sigma(REML=True)
# S3 method for class 'matreg'
x.logLik(REML=False)
# S3 method for class 'matreg'
x.AIC(REML=False)
# S3 method for class 'matreg'
x.BIC(REML=False)
# S3 method for class 'matreg'
confint_matreg(object, parm=None, level=None, digits=None)
# S3 method for class 'confint.matreg'
print_confint_matreg(x, digits=None, file=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of sigma</em></td><td><code>object</code></td><td><code>n/a</code></td><td>a fitted model of class Matreg (from matreg()).<br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="REML" data-r="REML"><td><code>REML</code></td><td><code>REML</code></td><td><code>None</code></td><td>logical whether the returned value should be based on ML or REML estimation.</td></tr><tr data-args="" data-r="k"><td><em>not available</em></td><td><code>k</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value to specify the penalty per parameter. The default (k=2) is the classical AIC.<br><span class="small">Python: Not available in Python yet; the AIC is always the classical one (k=2).</span></td></tr><tr data-args="" data-r="correct"><td><em>not available</em></td><td><code>correct</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the regular (default) or corrected (i.e., AICc) should be extracted.<br><span class="small">Python: Not available in Python yet.</span></td></tr><tr data-args="" data-r="parm"><td><em>not an argument of sigma</em></td><td><code>parm</code></td><td><code>n/a</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored.<br><span class="small">Python: Accepted and ignored (with a warning), as in R.</span><br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>parm</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="level"><td><em>not an argument of sigma</em></td><td><code>level</code></td><td><code>n/a</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.<br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>level</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="digits"><td><em>not an argument of sigma</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>digits</code>, default <code>None</code>), <a href="format_confint_matreg.html"><code>format_confint_matreg</code></a> (<code>digits</code>, default <code>None</code>), <a href="print_confint_matreg.html"><code>print_confint_matreg</code></a> (<code>digits</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class ConfintMatreg (R class &quot;confint.matreg&quot;).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span><br><span class="small">Python: also accepted here: <code>file</code> (File-like object to print to (default sys.stdout).)</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The coef method extracts the estimated (standardized) regression coefficients from Matreg objects. The vcov method extracts the corresponding variance-covariance matrix (note: the se() function can also be used to extract the standard errors). The confint_matreg() function extracts the confidence intervals.</p><p>Under the &#x27;Regular R Matrix&#x27; case (see matreg), the sigma method extracts the square root of the estimated error variance (by default, based on the unbiased estimate of the error variance). The logLik, AIC, and BIC methods extract the corresponding values (note: for compatibility with the behavior for lm objects in R, these values are based by default on ML estimation).</p>
```

## Value

```{raw} html
<p>Depending on the function, either a vector, a matrix, or a scalar with the extracted value(s).</p>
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
<ul class="see-also"><li><a href="matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li><li><a href="predict_matreg.html"><code>predict_matreg</code></a>: predicted values from a matrix regression</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.matreg.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import matreg, confint, getmfopt
from metafor import confint_matreg, summary_matreg

# four columns of R's 'mtcars' table (R datasets package), typed in so that the example runs on its own
_cols = ["mpg", "hp", "wt", "am"]
mtcars = np.column_stack([
    [21, 21, 22.8, 21.4, 18.7, 18.1, 14.3, 24.4, 22.8, 19.2, 17.8, 16.4, 17.3, 15.2, 10.4, 10.4,
     14.7, 32.4, 30.4, 33.9, 21.5, 15.5, 15.2, 13.3, 19.2, 27.3, 26, 30.4, 15.8, 19.7, 15, 21.4],            # mpg
    [110, 110, 93, 110, 175, 105, 245, 62, 95, 123, 123, 180, 180, 180, 205, 215,
     230, 66, 52, 65, 97, 150, 150, 245, 175, 66, 91, 113, 264, 175, 335, 109],                              # hp
    [2.62, 2.875, 2.32, 3.215, 3.44, 3.46, 3.57, 3.19, 3.15, 3.44, 3.44, 4.07, 3.73, 3.78, 5.25, 5.424,
     5.345, 2.2, 1.615, 1.835, 2.465, 3.52, 3.435, 3.84, 3.845, 1.935, 2.14, 1.513, 3.17, 2.77, 3.57, 2.78],  # wt
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1],          # am
])

# lines 10-19 of the R example fit the same model with lm(); the package has no lm(), so nothing to translate there.

### fit a regression model with lm() to the 'mtcars' dataset
### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)

### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mtcars.mean(axis=0), n=mtcars.shape[0])
print(summary_matreg(res))
print(res.coef())
print(res.vcov())
print(np.sqrt(np.diag(res.vcov())))   # se(res)
print(res.sigma())
print(confint_matreg(res))
print(res.logLik())
print(res.AIC())
print(res.BIC())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (31 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_matreg(res))</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  &lt;.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Residual standard error: 2.5375 on 28 degrees of freedom
Multiple R-squared: 0.8399,  Adjusted R-squared: 0.8227
F-statistic: 48.9600 on 3 and 28 DF,  p-value: &lt;.0001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.coef())</code></p><pre class="out">[34.00287512 -0.03747873 -2.87857541  2.08371013]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.vcov())</code></p><pre class="out">[[ 6.98364837e+00  8.16982913e-03 -2.11045374e+00 -2.93165581e+00]
 [ 8.16982913e-03  9.22641348e-05 -6.09100873e-03 -5.18775773e-03]
 [-2.11045374e+00 -6.09100873e-03  8.18971675e-01  9.08534063e-01]
 [-2.93165581e+00 -5.18775773e-03  9.08534063e-01  1.89453244e+00]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.sqrt(np.diag(res.vcov())))</code></p><pre class="out">[2.64265934 0.00960542 0.90497054 1.37642015]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.sigma())</code></p><pre class="out">2.537511939942703</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(confint_matreg(res))</code></p><pre class="out">        estimate   ci.lb   ci.ub 
intrcpt  34.0029 28.5896 39.4161 
hp       -0.0375 -0.0572 -0.0178 
wt       -2.8786 -4.7323 -1.0248 
am        2.0837 -0.7358  4.9032 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.logLik())</code></p><pre class="out">-73.06742037265235</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.AIC())</code></p><pre class="out">156.1348407453047</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.BIC())</code></p><pre class="out">163.46352025930332</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>sigma() on rma_uni and rma_ls fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>32</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>32 of the 32 R cases matched, 0 did not; 0 of the 32 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 9.0e-13 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/mh); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1144 of 1144 cases in all): each case is counted for the function its R call ends in. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (u-ML-ls|fit, u-ML-ls|ranef, u-ML-ls|vcov, u-REML-ls|fit, u-REML-ls|print, u-REML-ls|summary, u-REML-ls|vcov) and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2336 of 2345 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2343 of 2345 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#meth_sigma">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.sigma(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/sigma.html"><code>sigma</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>sigma.matreg</code>.</p>
<p>R help page: <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
