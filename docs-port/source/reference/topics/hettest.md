---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `hettest`

```{raw} html
<p class="rd-title">Test for Heteroscedastic Heterogeneity</p><p class="small">R help page <a href="hettest.html"><code>hettest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/hettest.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>hettest</code>, <code>print.hettest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../hettest.html"><code>hettest</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../render_hettest.html"><code>render_hettest</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../residuals.html"><code>residuals</code></a>: raw, Pearson or Cholesky residuals</li><li><a href="../render_hettest.html"><code>render_hettest</code></a>: the printed text of a heteroscedasticity test</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;hettest&quot; (attributes can also be read with result[&quot;name&quot;]). The results are formatted with render_hettest.</p></div>
```

## Description

```{raw} html
<p>Function to test if the heterogeneity in the true effects is heteroscedastic.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

hettest(
    x, vi=None, sei=None, method="REML", test="score", boot=True, progbar=True,
    digits=None, control=None, data=None, subset=None, **ddd
)
# S3 method for class 'hettest'
render_hettest(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a list or numpy array with the effect size estimates or a fitted rma model.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>list or numpy array with the corresponding sampling variances. Ignored if x is a model object.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>list or numpy array with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: Selecting a subset of studies is not available in Python yet; subset the vectors before calling the function.</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: A data argument is not available in Python yet; pass the vectors themselves.</span></td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;REML&quot;</code></td><td>character string to specify whether the test should be based on maximum likelihood (&quot;ML&quot;) or restricted maximum likelihood (&quot;REML&quot;) estimation. The default is &quot;REML&quot;. Ignored if x is a model object.</td></tr><tr data-args="test" data-r="test"><td><code>test</code></td><td><code>test</code></td><td><code>&quot;score&quot;</code></td><td>character string (case insensitive) to specify which test to run. See &#x27;Details&#x27;.<br><span class="small">Python: Several tests can be requested at once by giving a list of strings.</span></td></tr><tr data-args="boot" data-r="boot"><td><code>boot</code></td><td><code>boot</code></td><td><code>True</code></td><td>logical to specify whether bootstrapping should be used (the default is True). Can also be a number to specify the number of bootstrap samples to take.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>True</code></td><td>logical to specify whether a progress bar should be shown when using bootstrapping (the default is True).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>optional dict of control values. See &#x27;Note&#x27;.<br><span class="small">Python: Use the names tau2i_init, threshold and maxiter (R&#x27;s tau2i.init is also accepted).</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, for example seed (seed of the bootstrap random number generator, for reproducibility) and mom.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The standard random-effects model (that can be fitted with the rma_uni function) assumes that the heterogeneity in the true effects is homoscedastic. This function can be used to test this assumption.</p><p>Via argument x, one can either pass a list or numpy array with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or a fitted rma model. When passing a model object to argument x, the model must be a standard random-effects model that was fitted with either maximum likelihood (ML) or restricted maximum likelihood (REML) estimation.</p><p>When x is a vector with the effect size estimates, then argument method can be used to select whether the test should be based on ML or REML estimation. The latter is the default. On the other hand, if x is a model object, then the estimation method that was used for fitting the model determines on which estimation method the test is based.</p><p>The test to run is determined by the test argument and can either be: test=&quot;lrt&quot; for a likelihood ratio test, test=&quot;wald&quot; for a Wald-type test, test=&quot;score&quot; for a score test.</p><p>The likelihood ratio test compares the fit of the standard random-effects model with a saturated random-effects model where each study has a study-specific $\tau^2_i$ value. The Wald-type test directly tests all $k-1$ contrasts between the estimated $\tau^2_i$ values. Finally, the score test evaluates whether allowing study-specific $\tau^2_i$ values would improve model fit based on the score vector and the information matrix evaluated under the standard random-effects model, without requiring estimation of the saturated model. This tends to make this test more stable, yielding better control of the Type I error rate, and therefore is the default option.</p><p>However, the assumed null distribution for all of these tests (a chi-square distribution with $k-1$ degrees of freedom) is not correct. Therefore, when boot=True (the default), the function uses parametric bootstrapping to obtain a p-value for a given test. By default, 1000 bootstrap samples are taken, but one can also specify the number of samples to take via the boot argument. When progbar=True, a progress bar is shown to indicate the progress of the bootstrapping.</p><p>One can also use the function to carry out several goodness-of-fit tests based on the Pearson residuals obtained from the standard random-effects model (see also residuals, which can compute such residuals). If the assumptions underlying the model are correct (including the assumption that the heterogeneity is homoscedastic), then the Pearson residuals are asymptotically standard normal. Accordingly, one can use the Kolmogorov-Smirnov (KS) test or the Anderson-Darling (AD) test to test if this assumption holds. Alternatively, one can use these tests to test if the squared Pearson residuals are chi-square distributed with one degree of freedom. Therefore, additional options for the test argument are: test=&quot;ksn&quot; to test if the Pearson residuals are standard normal using the KS test, test=&quot;ksx2&quot; to test if the squared Pearson residuals are chi-squared distributed with one degree of freedom using the KS test, test=&quot;adn&quot; to test if the Pearson residuals are standard normal using the AD test, test=&quot;adx2&quot; to test if the squared Pearson residuals are chi-squared distributed with one degree of freedom using the AD test.</p><p>In the present context, we cannot rely on known properties of these tests to obtain the corresponding p-values. Therefore, bootstrapping is always used for these tests to examine how extreme the observed statistics of the KS and AD tests are under their corresponding bootstrap distributions.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;hettest&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>statistic</code></td><td><code>statistic</code></td><td>the test statistic (one per requested test).</td></tr><tr><td><code>df</code></td><td><code>df</code></td><td>the degrees of freedom.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the p-value.</td></tr><tr><td><code>tau2i</code></td><td><code>tau2i</code></td><td>the estimated $\tau^2_i$ values from the saturated random-effects model.</td></tr><tr><td><code>se_tau2i</code></td><td><code>se.tau2i</code></td><td>the corresponding standard errors (only when running a Wald-type test).</td></tr><tr><td><code>statistic_boot</code></td><td><code>statistic.boot</code></td><td>the bootstrap values of the test statistic (only when bootstrapping).</td></tr><tr><td><code>method, test, boot, iter</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>The saturated random-effects model is fitted with an iterative algorithm, alternating between the computation of the $\tau^2_i$ estimates and the estimate of $\mu$. By default, the initial $\tau^2_i$ values are set equal to the $\tau^2$ estimate from the standard random-effects model. This process continues for a maximum of 1000 iterations until the change in all of the estimated $\tau^2_i$ values is smaller than $10^{-8}$ from one iteration to the next. The starting $\tau^2_i$ values, threshold, and maximum number of iterations can be adjusted via the control argument by setting control={&quot;tau2i_init&quot;: values, &quot;threshold&quot;: value, &quot;maxiter&quot;: value}.</p><p>When bootstrapping, the iterative algorithm must be run for each bootstrap sample. In rare cases, the algorithm may not converge. The output shows for how many bootstrap samples the calculations could be completed (this should usually be &#x27;1000 / 1000&#x27;).</p><p>The print method arguments of R&#x27;s print.hettest (x, digits=x$digits, ...) correspond to render_hettest(x, digits=None).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/hettest.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")
### fit a standard random-effects model
res = rma("yi", "vi", data=dat)
print(res)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### test for heteroscedastic heterogeneity
np.random.seed(1234)  # R: set.seed(1234)
print(hettest(res))
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (27 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0499 (SE = 0.0197)
tau (square root of estimated tau^2 value):      0.2235
I^2 (total heterogeneity / total variability):   58.37%
H^2 (total variability / sampling variability):  2.40

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2219  0.0460  4.8209  &lt;.0001  0.1317  0.3122  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(hettest(res))</code></p><pre class="out">Test for Heteroscedastic Heterogeneity

Estimation method: Restricted maximum likelihood
Test type:         Score test
Bootstrapping:     Yes (1000/1000 iterations)

X^2(df = 47) = 73.2355, p = 0.0650</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/hettest.html#examples">the examples of the R help page <code>hettest</code></a>.</p>
```
