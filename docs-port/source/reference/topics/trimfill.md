---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `trimfill`

```{raw} html
<p class="rd-title">Trim and Fill Analysis for &#x27;rma.uni&#x27; Objects</p><p class="small">R help page <a href="trimfill.html"><code>trimfill</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>trimfill</code>, <code>trimfill.rma.uni</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../trimfill.html"><code>trimfill</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An RmaUniTrimfill object (an rma_uni fit, R class c(&quot;rma.uni.trimfill&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)). It contains the same components as objects created by rma_uni, except that the data are augmented by the trim and fill method. The following components are also added. The results of the fitted model after the data augmentation are printed like any rma_uni fit. Calling funnel on the object provides a funnel plot of the observed and imputed data.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to carry out a trim and fill analysis for rma_uni fits (objects of R class &quot;rma.uni&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

trimfill(
    x, side=None, estimator="L0", maxiter=100, verbose=False, ilim=None, **ddd
)
# S3 method for class 'rma.uni'
trimfill(
    x, side=None, estimator="L0", maxiter=100, verbose=False, ilim=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted rma_uni model (an RmaUni object) without moderators.</td></tr><tr data-args="side" data-r="side"><td><code>side</code></td><td><code>side</code></td><td><code>None</code></td><td>optional character string (either &quot;left&quot; or &quot;right&quot;) to specify on which side of the funnel plot the missing studies should be imputed. If left unspecified, the side is chosen within the function depending on the results of the regression test (see regtest for details on this test).</td></tr><tr data-args="estimator" data-r="estimator"><td><code>estimator</code></td><td><code>estimator</code></td><td><code>&quot;L0&quot;</code></td><td>character string (either &quot;L0&quot;, &quot;R0&quot;, or &quot;Q0&quot;) to specify the estimator for the number of missing studies (the default is &quot;L0&quot;).</td></tr><tr data-args="maxiter" data-r="maxiter"><td><code>maxiter</code></td><td><code>maxiter</code></td><td><code>100</code></td><td>integer to specify the maximum number of iterations for the trim and fill method (the default is 100).</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the iterative algorithm used as part of the trim and fill method (the default is False).</td></tr><tr data-args="ilim" data-r="ilim"><td><code>ilim</code></td><td><code>ilim</code></td><td><code>None</code></td><td>limits for the imputed values (a two-element vector). If unspecified, no limits are used.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, passed on to the model refits (for example level).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The trim and fill method is a nonparametric (rank-based) data augmentation technique proposed by Duval and Tweedie (2000a, 2000b; see also Duval, 2005). The method can be used to estimate the number of studies missing from a meta-analysis due to suppression of the most extreme results on one side of the funnel plot. The method then augments the observed data so that the funnel plot is more symmetric and recomputes the pooled estimate based on the complete data. The trim and fill method can only be used in the context of an equal- or a random-effects model (i.e., in models without moderators). The method should not be regarded as a way of yielding a more &#x27;valid&#x27; estimate of the pooled effect, but as a way of examining the sensitivity of the results to one particular selection mechanism (i.e., one particular form of publication bias).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.uni.trimfill&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)</code>. The object is a list containing the same components as objects created by <code>rma.uni</code>, except that the data are augmented by the trim and fill method. The following components are also added:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>k0</code></td><td><code>k0</code></td><td>estimated number of missing studies.</td></tr><tr><td><code>side</code></td><td><code>side</code></td><td>either &quot;left&quot; or &quot;right&quot;, indicating on which side of the funnel plot the missing studies (if any) were imputed.</td></tr><tr><td><code>se_k0</code></td><td><code>se.k0</code></td><td>standard error of k0.</td></tr><tr><td><code>p_k0</code></td><td><code>p.k0</code></td><td>p-value for the test of $H_0$: no missing studies on the chosen side (only when estimator=&quot;R0&quot;; NaN otherwise).</td></tr><tr><td><code>yi</code></td><td><code>yi</code></td><td>the observed effect size estimates plus the imputed values (if there are any).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>the corresponding sampling variances</td></tr><tr><td><code>fill</code></td><td><code>fill</code></td><td>a boolean array indicating which of the values in yi are the observed (False) and the imputed (True) data.</td></tr></tbody></table><p>The results of the fitted model after the data augmentation are printed with the <code>print</code> function. Calling <code>funnel</code> on the object provides a funnel plot of the observed and imputed data.</p>
```

## Note

```{raw} html
<p>Three different estimators for the number of missing studies were proposed by Duval and Tweedie (2000a, 2000b). Based on these articles and Duval (2005), &quot;R0&quot; and &quot;L0&quot; are recommended. An advantage of estimator &quot;R0&quot; is that it provides a test of the null hypothesis that the number of missing studies (on the chosen side) is zero.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the ilim argument to enforce those limits when imputing values (i.e., imputed values cannot exceed those limits then).</p><p>The model used during the trim and fill procedure is the same as used by the original model object. Hence, if an equal-effects model is passed to the function, then an equal-effects model is also used during the trim and fill procedure and the results provided are also based on an equal-effects model. This would be an &#x27;equal-equal&#x27; approach. Similarly, if a random-effects model is passed to the function, then the same model is used as part of the trim and fill procedure and for the final analysis. This would be a &#x27;random-random&#x27; approach. However, one can also easily fit a different model for the final analysis than was used for the trim and fill procedure. See Examples for an illustration of an &#x27;equal-random&#x27; approach.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Duval, S. J., &amp; Tweedie, R. L. (2000a). Trim and fill: A simple funnel-plot-based method of testing and adjusting for publication bias in meta-analysis. Biometrics, 56(2), 455–463. <a href="https://doi.org/10.1111/j.0006-341x.2000.00455.x">https://doi.org/10.1111/j.0006-341x.2000.00455.x</a></li><li>Duval, S. J., &amp; Tweedie, R. L. (2000b). A nonparametric &quot;trim and fill&quot; method of accounting for publication bias in meta-analysis. Journal of the American Statistical Association, 95(449), 89–98. <a href="https://doi.org/10.1080/01621459.2000.10473905">https://doi.org/10.1080/01621459.2000.10473905</a></li><li>Duval, S. J. (2005). The trim and fill method. In H. R. Rothstein, A. J. Sutton, &amp; M. Borenstein (Eds.) Publication bias in meta-analysis: Prevention, assessment, and adjustments (pp. 127–144). Chichester, England: Wiley.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../funnel.html"><code>funnel</code></a>: funnel plot of the effect sizes against their precision</li><li><a href="../regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="../ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="../tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="../fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="../selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/trimfill.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, trimfill, funnel

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### meta-analysis of the log risk ratios using an equal-effects model
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
print(taf)
funnel(taf, cex=1.2, legend={"show": "cis"})

### estimator "R0" also provides test of H0: no missing studies (on the chosen side)
taf = trimfill(res, estimator="R0")
print(taf)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
taf = trimfill(res)
print(taf)
funnel(taf, cex=1.2, legend={"show": "cis"})

### the examples above are equal-equal and random-random approaches

### illustration of an equal-random approach
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
filled = {"yi": np.asarray(taf.yi, dtype=float), "vi": np.asarray(taf.vi, dtype=float), "fill": np.asarray(taf.fill)}
print(filled)
print(rma("yi", "vi", data=filled))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (86 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 4 (SE = 2.3853)

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  &lt;.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 4 (SE = 3.1623)
Test of H0: no missing studies on the right side:      p-val = 0.0312

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  &lt;.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 1 (SE = 2.4528)

Random-Effects Model (k = 14; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3313 (SE = 0.1701)
tau (square root of estimated tau^2 value):      0.5756
I^2 (total heterogeneity / total variability):   92.14%
H^2 (total variability / sampling variability):  12.72

Test for Heterogeneity:
Q(df = 13) = 154.6750, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.6571  0.1785  -3.6805  0.0002  -1.0070  -0.3072  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(filled)</code></p><pre class="out">{&#x27;yi&#x27;: array([-0.88931133, -1.58538866, -1.34807315, -1.44155119, -0.21754732,
       -0.78611559, -1.62089822,  0.01195233, -0.46941765, -1.3713448 ,
       -0.33935883,  0.4459134 , -0.01731395,  0.78929282,  0.85949921,
        1.00333667,  1.03884624]), &#x27;vi&#x27;: array([0.32558477, 0.19458112, 0.41536797, 0.02001003, 0.05121017,
       0.00690562, 0.22301725, 0.00396158, 0.05643421, 0.07302479,
       0.01241221, 0.53250585, 0.07140466, 0.07302479, 0.02001003,
       0.19458112, 0.22301725]), &#x27;fill&#x27;: array([False, False, False, False, False, False, False, False, False,
       False, False, False, False,  True,  True,  True,  True])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, data=filled))</code></p><pre class="out">Random-Effects Model (k = 17; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7164 (SE = 0.2944)
tau (square root of estimated tau^2 value):      0.8464
I^2 (total heterogeneity / total variability):   96.03%
H^2 (total variability / sampling variability):  25.19

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.3422  0.2223  -1.5392  0.1237  -0.7780  0.0936    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html#examples">the examples of the R help page <code>trimfill</code></a>.</p>
```
