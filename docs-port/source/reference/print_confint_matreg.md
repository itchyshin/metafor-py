```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `print_confint_matreg`

```{raw} html
<p class="rd-title sig-summary">Extractor Functions for Matreg Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.print_confint_matreg(x, digits=None, file=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_matreg_methods.py#L166-L167">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python these are called as methods of the fitted object: res.coef(), res.vcov(), res.sigma(), res.logLik(), res.AIC(), res.BIC(); the module-level coef(), vcov(), logLik(), AIC() and BIC() functions are for fitted rma models.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Depending on the function, either a vector, a matrix, or a scalar with the extracted value(s).</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of print_confint_matreg</em></td><td><code>object</code></td><td><code>n/a</code></td><td>a fitted model of class Matreg (from matreg()).<br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="REML"><td><em>not an argument of print_confint_matreg</em></td><td><code>REML</code></td><td><code>n/a</code></td><td>logical whether the returned value should be based on ML or REML estimation.<br><span class="small">Python: taken by <a href="sigma.html"><code>sigma</code></a> (<code>REML</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="k"><td><em>not available</em></td><td><code>k</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value to specify the penalty per parameter. The default (k=2) is the classical AIC.<br><span class="small">Python: Not available in Python yet; the AIC is always the classical one (k=2).</span></td></tr><tr data-args="" data-r="correct"><td><em>not available</em></td><td><code>correct</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the regular (default) or corrected (i.e., AICc) should be extracted.<br><span class="small">Python: Not available in Python yet.</span></td></tr><tr data-args="" data-r="parm"><td><em>not an argument of print_confint_matreg</em></td><td><code>parm</code></td><td><code>n/a</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored.<br><span class="small">Python: Accepted and ignored (with a warning), as in R.</span><br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>parm</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="level"><td><em>not an argument of print_confint_matreg</em></td><td><code>level</code></td><td><code>n/a</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.<br><span class="small">Python: taken by <a href="confint_matreg.html"><code>confint_matreg</code></a> (<code>level</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class ConfintMatreg (R class &quot;confint.matreg&quot;).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> File-like object to print to (default sys.stdout).</td></tr></tbody></table>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  <.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Residual standard error: 2.5375 on 28 degrees of freedom
Multiple R-squared: 0.8399,  Adjusted R-squared: 0.8227
F-statistic: 48.9600 on 3 and 28 DF,  p-value: <.0001

[34.00287512 -0.03747873 -2.87857541  2.08371013]
[[ 6.98364837e+00  8.16982913e-03 -2.11045374e+00 -2.93165581e+00]
 [ 8.16982913e-03  9.22641348e-05 -6.09100873e-03 -5.18775773e-03]
 [-2.11045374e+00 -6.09100873e-03  8.18971675e-01  9.08534063e-01]
 [-2.93165581e+00 -5.18775773e-03  9.08534063e-01  1.89453244e+00]]
[2.64265934 0.00960542 0.90497054 1.37642015]
2.537511939942703

        estimate   ci.lb   ci.ub 
intrcpt  34.0029 28.5896 39.4161 
hp       -0.0375 -0.0572 -0.0178 
wt       -2.8786 -4.7323 -1.0248 
am        2.0837 -0.7358  4.9032 

-73.06742037265235
156.1348407453047
163.46352025930332
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html#examples">the examples of the R help page <code>methods.matreg</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 27 of 27).</strong> This name&#x27;s group (13 exported names) passed a translation test: 27 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 27 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.print_confint_matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/MatregConfint-class.html"><code>MatregConfint-class</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.confint.matreg</code>.</p>
<p>R help page: <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.matreg</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
