---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `blup`

```{raw} html
<p class="rd-title">Best Linear Unbiased Predictions for RmaUni Objects</p><p class="small">R help page <a href="blup.html"><code>blup</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/blup.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>blup</code>, <code>blup.rma.uni</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../blup.html"><code>blup</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class ListRma (R class &quot;list.rma&quot;), printed with print(); as_data_frame_list_rma() turns it into a table.</p></div>
```

## Description

```{raw} html
<p>Function to compute the best linear unbiased predictions (BLUPs) of the study-specific true effects for fitted rma_uni() models. Corresponding standard errors and prediction interval bounds are also provided.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

blup(
    x, level=None, digits=None, transf=None, targs=None, na_action=None, **ddd
)
# S3 method for class 'rma.uni'
blup(
    x, level=None, digits=None, transf=None, targs=None, na_action=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of class RmaUni.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the prediction interval level (values below 1 are taken as proportions, e.g. 0.95). If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: Not available in Python yet; give digits when printing the result instead.</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the predicted values and interval bounds (e.g., transf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> What to do with studies that have missing values. &quot;na.omit&quot; leaves them out of the fit; &quot;na.exclude&quot; also leaves them out of the fit but keeps a row for them, filled with missing values, in results that have one row per study; &quot;na.pass&quot; passes them on; &quot;na.fail&quot; stops with an error. Where the default is None, the setting that the model was fitted with is used. R has no such argument: it reads the setting from its na.action option.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>An object of class <code>&quot;list.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pred</code></td><td><code>pred</code></td><td>predicted values.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard errors.</td></tr><tr><td><code>pi_lb</code></td><td><code>pi.lb</code></td><td>lower bound of the prediction intervals.</td></tr><tr><td><code>pi_ub</code></td><td><code>pi.ub</code></td><td>upper bound of the prediction intervals.</td></tr><tr><td><code>slab</code></td><td><code>...</code></td><td>some additional elements/values (study labels).</td></tr></tbody></table><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>The standard random effects model assumes $y_i | \theta_i \sim N(\theta_i, v_i)$ and $\theta_i \sim N(\mu, \tau^2)$. So $\theta_i$ denotes the true effect in the ith study and $y_i$ the corresponding observed effect. While $y_i$ is an estimate of $\theta_i$, we can use information from the random-effects model to obtain better estimates of the $\theta_i$ values. These are the so-called best linear unbiased predictions (BLUPs) of the study-specific true effects, also sometimes called shrunken estimates, as they represent a compromise between the observed effect in the ith study (i.e., $y_i$) and the estimated average effect obtained from the random-effects model (i.e., $\hat{\mu}$). They can also be regarded as &#x27;empirical Bayes&#x27; estimates under certain assumptions.</p><p>To be precise, it should be noted that the function actually computes empirical BLUPs (eBLUPs), since the predicted values are a function of the estimated value of $\tau^2$.</p><p>By default, a standard normal distribution is used to construct corresponding prediction intervals. When the model was fitted with test=&quot;t&quot;, test=&quot;knha&quot;, test=&quot;hksj&quot;, or test=&quot;adhoc&quot;, then a t-distribution with $k-p$ degrees of freedom is used.</p><p>Equal-effects models do not contain random study effects. The BLUPs for these models will therefore be equal to the fitted values, that is, those obtained with fitted and predict.</p><p>When using the transf argument, the transformation is applied to the predicted values and the corresponding interval bounds. The standard errors are then set equal to nan and are omitted from the printed output.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Kackar, R. N., &amp; Harville, D. A. (1981). Unbiasedness of two-stage estimation and prediction procedures for mixed linear models. Communications in Statistics, Theory and Methods, 10(13), 1249-1261. <a href="https://doi.org/10.1080/03610928108828108">https://doi.org/10.1080/03610928108828108</a></li><li>Raudenbush, S. W., &amp; Bryk, A. S. (1985). Empirical Bayes meta-analysis. Journal of Educational Statistics, 10(2), 75-98. <a href="https://doi.org/10.3102/10769986010002075">https://doi.org/10.3102/10769986010002075</a></li><li>Robinson, G. K. (1991). That BLUP is a good thing: The estimation of random effects. Statistical Science, 6(1), 15-32. <a href="https://doi.org/10.1214/ss/1177011926">https://doi.org/10.1214/ss/1177011926</a></li><li>van Aert, R. C. M., Schmid, C. H., Svensson, D., &amp; Jackson, D. (2021). Study specific prediction intervals for random-effects meta-analysis: A tutorial. Research Synthesis Methods, 12(4), 429-447. <a href="https://doi.org/10.1002/jrsm.1490">https://doi.org/10.1002/jrsm.1490</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="../fitted.html"><code>fitted</code></a>: fitted values of the studies</li><li><a href="../ranef.html"><code>ranef</code></a>: predictions of the random effects alone</li><li><a href="../rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/blup.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{raw} html
<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R's example: <code>plot()</code>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, blup

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)

### BLUPs of the true risk ratios for each study
print(blup(res, transf=np.exp))

### illustrate shrinkage of BLUPs towards the (estimated) population average
res = rma("yi", "vi", data=dat)
blups = np.asarray(blup(res)["pred"], float)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (15 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(blup(res, transf=np.exp))</code></p><pre class="out">     pred  pi.lb  pi.ub 
1  0.4492 0.2012 1.0032 
2  0.2860 0.1431 0.5716 
3  0.3727 0.1590 0.8740 
4  0.2471 0.1887 0.3236 
5  0.7502 0.4958 1.1352 
6  0.4563 0.3883 0.5362 
7  0.2882 0.1400 0.5936 
8  1.0029 0.8871 1.1338 
9  0.6024 0.3911 0.9279 
10 0.2873 0.1775 0.4651 
11 0.7021 0.5665 0.8702 
12 0.7522 0.3064 1.8469 
13 0.8635 0.5359 1.3915 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/blup.html#examples">the examples of the R help page <code>blup</code></a>.</p>
```
