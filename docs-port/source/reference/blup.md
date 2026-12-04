```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `blup`

```{raw} html
<p class="rd-title sig-summary">Best Linear Unbiased Predictions for RmaUni Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.blup(x, level=None, transf=None, targs=None, na_action=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L507-L515">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/blup.html"><code>blup</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: blup.rma.uni().  ``na_action`` plays R&#x27;s ``options(na.action)``; by default the value the model was
fitted with (&quot;na.omit&quot; unless given).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class ListRma (R class &quot;list.rma&quot;), printed with print(); as_data_frame_list_rma() turns it into a table.</p></div>
```

## Description

```{raw} html
<p>Function to compute the best linear unbiased predictions (BLUPs) of the study-specific true effects for fitted rma_uni() models. Corresponding standard errors and prediction interval bounds are also provided.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

blup(x, level=None, transf=None, targs=None, na_action=None)
# S3 method for class 'rma.uni'
blup(x, level=None, transf=None, targs=None, na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of class RmaUni.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the prediction interval level (values below 1 are taken as proportions, e.g. 0.95). If unspecified, the default is to take the value from the object.</td></tr><tr data-args="" data-r="digits"><td><em>not available</em></td><td><code>digits</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: Not available in Python yet; give digits when printing the result instead.</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the predicted values and interval bounds (e.g., transf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> What to do with studies that have missing values. &quot;na.omit&quot; leaves them out of the fit; &quot;na.exclude&quot; also leaves them out of the fit but keeps a row for them, filled with missing values, in results that have one row per study; &quot;na.pass&quot; passes them on; &quot;na.fail&quot; stops with an error. Where the default is None, the setting that the model was fitted with is used. R has no such argument: it reads the setting from its na.action option.</td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="fitted.html"><code>fitted</code></a>: fitted values of the studies</li><li><a href="ranef.html"><code>ranef</code></a>: predictions of the random effects alone</li><li><a href="rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


     pred  pi.lb  pi.ub 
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
13 0.8635 0.5359 1.3915
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/blup.html#examples">the examples of the R help page <code>blup</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)&quot;, matched: 10 of 15 recorded R cases and the record lists gaps (see the gap line).</p></div>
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
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.blup(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/blup.html"><code>blup</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/blup.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/blup.html"><code>blup</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/blup.html"><code>blup</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/blup.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>blup</code>, <code>blup.rma.uni</code>.</p>
<p>R help page: <a href="topics/blup.html"><code>blup</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
