```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `robust`

```{raw} html
<p class="rd-title sig-summary">Cluster-Robust Tests and Confidence Intervals for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.robust(</span><span class="sig-l">    x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/robust.py#L21-L37">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/robust.html"><code>robust</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/cluster-robust.html">cluster-robust inference</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: robust() for rma_uni and rma_mv fits (robust.rma.uni / robust.rma.mv), all options.

``cluster``: a column name of ``x.data`` or a vector with one value per row of the original data.
``adjust``: True (CR1, factor n/(n-p)), False (CR0), or &#x27;Stata&#x27;/&#x27;Stata1&#x27;/&#x27;Stata2&#x27;.
``clubSandwich=True``: CR2 (or ``vcov=`` CR0/CR1/CR1p/CR1S/CR3) with Satterthwaite (or ``coef_test=``,
``conf_test=``, ``wald_test=``) small-sample tests, computed as the R package clubSandwich does.
Implemented in robust_methods.py; the earlier rma.mv-only version is kept as ``_pilot_robust_mv``.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A copy of the model (class RobustRmaUni or RobustRmaMv) whose estimates are replaced by the cluster-robust results. The R names are available as attributes with dots replaced by underscores. The results are printed with the usual print method of the model.</p><h4 class="py-notes-h">Examples</h4><p>Cluster-robust inference (CR1 and clubSandwich CR2) for dat.bangertdrowns2004, dat.konstantopoulos2011 and dat.berkey1998.</p></div>
```

## Description

```{raw} html
<p>Function to obtain cluster-robust tests and confidence intervals (also known as robust variance estimation) of the model coefficients for fitted models from rma_uni and rma_mv.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

robust(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw)
# S3 method for class 'rma.uni'
robust(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw)
# S3 method for class 'rma.mv'
robust(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model from rma_uni (RmaUni) or rma_mv (RmaMv).</td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>vector to specify the clustering variable to use for constructing the sandwich estimator of the variance-covariance matrix. Either a list, numpy array or pandas Series with one value per row of the original data, or the name (string) of a column of the data used in the model fit.<br><span class="small">Python: Required; an error is raised when it is not given.</span></td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>True</code></td><td>logical to specify whether a small-sample correction should be applied to the variance-covariance matrix.<br><span class="small">Python: Besides True/False (CR1/CR0), the strings &quot;Stata&quot;, &quot;Stata1&quot; and &quot;Stata2&quot; are accepted, as in R.</span></td></tr><tr data-args="clubSandwich" data-r="clubSandwich"><td><code>clubSandwich</code></td><td><code>clubSandwich</code></td><td><code>False</code></td><td>logical to specify whether the methods of the R package clubSandwich should be used to obtain the cluster-robust tests and confidence intervals.<br><span class="small">Python: The clubSandwich computations (CR2 and the other estimators, Satterthwaite and HTZ tests) are carried out natively in Python; the R package is not needed. Options vcov, coef_test, conf_test and wald_test can be passed as extra keyword arguments.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments: vcov, coef_test, conf_test and wald_test (used when clubSandwich is true) and verbose.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function constructs a cluster-robust estimate of the variance-covariance matrix of the model coefficients based on a sandwich-type estimator and then computes tests and confidence intervals of the model coefficients. This function will often be part of a general workflow for meta-analyses involving complex dependency structures.</p><p>By default, tests of individual coefficients and confidence intervals are based on a t-distribution with n - p degrees of freedom, while the omnibus test uses an F-distribution with m and n - p degrees of freedom, where n is the number of clusters, p denotes the total number of model coefficients (including the intercept if it is present), and m denotes the number of coefficients tested by the omnibus test. This is sometimes called the &#x27;residual&#x27; method for approximating the (denominator) degrees of freedom.</p><p>When adjust=True (the default), the cluster-robust estimate of the variance-covariance matrix is multiplied by the factor n/(n - p), which serves as a small-sample adjustment that tends to improve the performance of the method when the number of clusters is small. This is sometimes called the &#x27;CR1&#x27; adjustment/estimator (in contrast to &#x27;CR0&#x27; when adjust=False).</p><p>For an even better small-sample adjustment, one can set clubSandwich=True, in which case the cluster-robust tests and confidence intervals are obtained with the methods of the clubSandwich package. The variance-covariance matrix of the model coefficients is then estimated using the &#x27;bias-reduced linearization&#x27; adjustment proposed by Bell and McCaffrey (2002) and further developed in Tipton (2015) and Pustejovsky and Tipton (2018). This is sometimes called the &#x27;CR2&#x27; adjustment/estimator. The degrees of freedom of the t-tests are then estimated using a Satterthwaite approximation. F-tests are then based on an approximate Hotelling&#x27;s T-squared reference distribution, with denominator degrees of freedom estimated using a method by Zhang (2012, 2013), as further described in Tipton and Pustejovsky (2015).</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;robust.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>estimated coefficients of the model.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>robust standard errors of the coefficients.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>test statistics of the coefficients.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>vb</code></td><td><code>vb</code></td><td>robust variance-covariance matrix of the estimated coefficients.</td></tr><tr><td><code>QM</code></td><td><code>QM</code></td><td>test statistic of the omnibus test of moderators.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>corresponding p-value.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print.rma.uni</code> and <code>print.rma.mv</code> functions (depending on the type of model).</p><p>Predicted/fitted values based on <code>&quot;robust.rma&quot;</code> objects can be obtained with the <code>predict</code> function. Tests for sets of model coefficients or linear combinations thereof can be obtained with the <code>anova</code> function.</p>
```

## Note

```{raw} html
<p>The variable specified via cluster is assumed to be of the same length as the data originally passed to rma_uni or rma_mv (and if cluster is given as a column name, it is looked up in the data used in the original model fit). Any subsetting and removal of studies with missing values that was applied during the model fitting is also automatically applied to the variable specified via the cluster argument.</p><p>The idea of the robust (sandwich-type) estimator for models with unspecified heteroscedasticity can be traced back to Eicker (1967), Huber (1967), and White (1980, 1984). Hence, the method in general is often referred to as the Eicker-Huber-White method. Some small-sample improvements to the method are described by MacKinnon and White (1985). The extension to the cluster-robust estimator can be found in Froot (1989) and Williams (2000), which is also related to the GEE approach by Liang and Zeger (1986). Cameron and Miller (2015) provide an extensive overview of cluster-robust methods. Sidik and Jonkman (2005, 2006) introduced robust methods in the meta-analytic context for standard random/mixed-effects models. The use of cluster-robust methods for multivariate/multilevel meta-analytic models was introduced by Hedges, Tipton, and Johnson (2010).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Bell, R. M., &amp; McCaffry, D. F. (2002). Bias reduction in standard errors for linear regression with multi-stage samples. Survey Methodology, 28(2), 169–181. <a href="https://www150.statcan.gc.ca/n1/en/catalogue/12-001-X20020029058">https://www150.statcan.gc.ca/n1/en/catalogue/12-001-X20020029058</a></li><li>Cameron, A. C., &amp; Miller, D. L. (2015). A practitioner&#x27;s guide to cluster-robust inference. Journal of Human Resources, 50(2), 317–372. <a href="https://doi.org/10.3368/jhr.50.2.317">https://doi.org/10.3368/jhr.50.2.317</a></li><li>Eicker, F. (1967). Limit theorems for regressions with unequal and dependent errors. In L. M. LeCam &amp; J. Neyman (Eds.), Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability (pp. 59–82). Berkeley: University of California Press.</li><li>Froot, K. A. (1989). Consistent covariance matrix estimation with cross-sectional dependence and heteroskedasticity in financial data. Journal of Financial and Quantitative Analysis, 24(3), 333–355. <a href="https://doi.org/10.2307/2330815">https://doi.org/10.2307/2330815</a></li><li>Hedges, L. V., Tipton, E., &amp; Johnson, M. C. (2010). Robust variance estimation in meta-regression with dependent effect size estimates. Research Synthesis Methods, 1(1), 39–65. <a href="https://doi.org/10.1002/jrsm.5">https://doi.org/10.1002/jrsm.5</a></li><li>Huber, P. (1967). The behavior of maximum-likelihood estimates under nonstandard conditions. In L. M. LeCam &amp; J. Neyman (Eds.), Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability (pp. 221–233). University of California Press.</li><li>Liang, K. Y., &amp; Zeger, S. L. (1986). Longitudinal data analysis using generalized linear models. Biometrika, 73(1), 13–22. <a href="https://doi.org/10.1093/biomet/73.1.13">https://doi.org/10.1093/biomet/73.1.13</a></li><li>MacKinnon, J. G., &amp; White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. Journal of Econometrics, 29(3), 305–325. <a href="https://doi.org/10.1016/0304-4076(85)90158-7">https://doi.org/10.1016/0304-4076(85)90158-7</a></li><li>Pustejovsky, J. E., &amp; Tipton, E. (2018). Small-sample methods for cluster-robust variance estimation and hypothesis testing in fixed effects models. Journal of Business &amp; Economic Statistics, 36(4), 672–683. <a href="https://doi.org/10.1080/07350015.2016.1247004">https://doi.org/10.1080/07350015.2016.1247004</a></li><li>Tipton, E. (2015). Small sample adjustments for robust variance estimation with meta-regression. Psychological Methods, 20(3), 375–393. <a href="https://doi.org/10.1037/met0000011">https://doi.org/10.1037/met0000011</a></li><li>Tipton, E., &amp; Pustejovsky, J. E. (2015). Small-sample adjustments for tests of moderators and model fit using robust variance estimation in meta-regression. Journal of Educational and Behavioral Statistics, 40(6), 604–634. <a href="https://doi.org/10.3102/1076998615606099">https://doi.org/10.3102/1076998615606099</a></li><li>Sidik, K., &amp; Jonkman, J. N. (2005). A note on variance estimation in random effects meta-regression. Journal of Biopharmaceutical Statistics, 15(5), 823–838. <a href="https://doi.org/10.1081/BIP-200067915">https://doi.org/10.1081/BIP-200067915</a></li><li>Sidik, K., &amp; Jonkman, J. N. (2006). Robust variance estimation for random effects meta-analysis. Computational Statistics &amp; Data Analysis, 50(12), 3681–3701. <a href="https://doi.org/10.1016/j.csda.2005.07.019">https://doi.org/10.1016/j.csda.2005.07.019</a></li><li>White, H. (1980). A heteroskedasticity-consistent covariance matrix estimator and a direct test for heteroskedasticity. Econometrica, 48(4), 817–838. <a href="https://doi.org/10.2307/1912934">https://doi.org/10.2307/1912934</a></li><li>White, H. (1984). Asymptotic theory for econometricians. Orlando, FL: Academic Press.</li><li>Williams, R. L. (2000). A note on robust variance estimation for cluster-correlated data. Biometrics, 56(2), 645–646. <a href="https://doi.org/10.1111/j.0006-341x.2000.00645.x">https://doi.org/10.1111/j.0006-341x.2000.00645.x</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Zhang, J.-T. (2012). An approximate Hotelling T2-test for heteroscedastic one-way MANOVA. Open Journal of Statistics, 2(1), 1–11. <a href="https://doi.org/10.4236/ojs.2012.21001">https://doi.org/10.4236/ojs.2012.21001</a></li><li>Zhang, J.-T. (2013). Tests of linear hypotheses in the ANOVA under heteroscedasticity. International Journal of Advanced Statistics and Probability, 1, 9–24. <a href="https://doi.org/10.14419/ijasp.v1i2.908">https://doi.org/10.14419/ijasp.v1i2.908</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/robust.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import rma, rma_mv, robust, vcalc

############################################################################

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")

### fit random-effects model
res = rma("yi", "vi", data=dat)
print(res)

### use cluster-robust inference methods
print(robust(res, cluster=dat["id"]))

### use methods from the clubSandwich package
# Python: skipped, clubSandwich=TRUE fails in R itself (package not installed)

### fit meta-regression model
res = rma("yi", "vi", mods="~ length", data=dat)
print(res)

### use cluster-robust inference methods
print(robust(res, cluster=dat["id"]))

### use methods from the clubSandwich package
# Python: skipped, clubSandwich=TRUE fails in R itself (package not installed)

############################################################################

### copy data from Konstantopoulos (2011) into 'dat'
dat = load_dataset("dat.konstantopoulos2011")

### fit multilevel random-effects model
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat)
print(res)

### use cluster-robust inference methods
print(robust(res, cluster=dat["district"]))

### use methods from the clubSandwich package
# Python: skipped, clubSandwich=TRUE fails in R itself (package not installed)

############################################################################

### copy data from Berkey et al. (1998) into 'dat'
dat = load_dataset("dat.berkey1998")

### variables v1i and v2i correspond to the 2x2 var-cov matrices of the studies;
### so use these variables to construct the V matrix (note: since v1i and v2i are
### var-cov matrices and not correlation matrices, set vi=1 for all rows)
V = vcalc(1, cluster="author", rvars=["v1i", "v2i"], data=dat)

### fit multivariate model
res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
print(res)

### use cluster-robust inference methods
print(robust(res, cluster=dat["trial"]))

### use methods from the clubSandwich package
# Python: skipped, clubSandwich=TRUE fails in R itself (package not installed)
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (215 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 48; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(robust(res, cluster=dat[&quot;id&quot;]))</code></p><pre class="out">Random-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0499 (SE = 0.0197)
tau (square root of estimated tau^2 value):      0.2235
I^2 (total heterogeneity / total variability):   58.37%
H^2 (total variability / sampling variability):  2.40

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val &lt; .0001

Number of estimates:   48
Number of clusters:    48
Estimates per cluster: 1

Model Results:

estimate      se¹    tval¹  df¹    pval¹   ci.lb¹   ci.ub¹      
  0.2219  0.0460   4.8283   47   &lt;.0001   0.1295   0.3144   *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR1,
   approx t-test and confidence interval, df: residual method)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 46; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0441 (SE = 0.0188)
tau (square root of estimated tau^2 value):             0.2100
I^2 (residual heterogeneity / unaccounted variability): 55.26%
H^2 (unaccounted variability / sampling variability):   2.24
R^2 (amount of heterogeneity accounted for):            5.08%

Test for Residual Heterogeneity:
QE(df = 44) = 96.2810, p-val &lt; .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 4.2266, p-val = 0.0398

Model Results:

         estimate      se    zval    pval    ci.lb   ci.ub    
intrcpt    0.0692  0.0825  0.8384  0.4018  -0.0925  0.2309    
length     0.0149  0.0073  2.0559  0.0398   0.0007  0.0292  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(robust(res, cluster=dat[&quot;id&quot;]))</code></p><pre class="out">Mixed-Effects Model (k = 46; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0441 (SE = 0.0188)
tau (square root of estimated tau^2 value):             0.2100
I^2 (residual heterogeneity / unaccounted variability): 55.26%
H^2 (unaccounted variability / sampling variability):   2.24
R^2 (amount of heterogeneity accounted for):            5.08%

Test for Residual Heterogeneity:
QE(df = 44) = 96.2810, p-val &lt; .0001

Number of estimates:   46
Number of clusters:    46
Estimates per cluster: 1

Test of Moderators (coefficient 2):¹
F(df1 = 1, df2 = 44) = 6.4843, p-val = 0.0145

Model Results:

         estimate      se¹    tval¹  df¹    pval¹    ci.lb¹   ci.ub¹    
intrcpt    0.0692  0.0651   1.0628   44   0.2937   -0.0620   0.2004     
length     0.0149  0.0059   2.5464   44   0.0145    0.0031   0.0268   * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR1,
   approx t/F-tests and confidence intervals, df: residual method)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 56; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed           factor 
sigma^2.1  0.0651  0.2551     11     no         district 
sigma^2.2  0.0327  0.1809     56     no  district/school 

Test for Heterogeneity:
Q(df = 55) = 578.8640, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.1847  0.0846  2.1845  0.0289  0.0190  0.3504  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(robust(res, cluster=dat[&quot;district&quot;]))</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 56; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed           factor 
sigma^2.1  0.0651  0.2551     11     no         district 
sigma^2.2  0.0327  0.1809     56     no  district/school 

Test for Heterogeneity:
Q(df = 55) = 578.8640, p-val &lt; .0001

Number of estimates:   56
Number of clusters:    11
Estimates per cluster: 3-11 (mean: 5.09, median: 4)

Model Results:

estimate      se¹    tval¹  df¹    pval¹    ci.lb¹   ci.ub¹    
  0.1847  0.0845   2.1859   10   0.0537   -0.0036   0.3730   . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR1,
   approx t-test and confidence interval, df: residual method)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 10; method: REML)

Variance Components:

outer factor: trial   (nlvls = 5)
inner factor: outcome (nlvls = 2)

            estim    sqrt  k.lvl  fixed  level 
tau^2.1    0.0327  0.1807      5     no     AL 
tau^2.2    0.0117  0.1083      5     no     PD 

    rho.AL  rho.PD    AL  PD 
AL       1             -   5 
PD  0.6088       1    no   - 

Test for Residual Heterogeneity:
QE(df = 8) = 128.2267, p-val &lt; .0001

Test of Moderators (coefficients 1:2):
QM(df = 2) = 108.8616, p-val &lt; .0001

Model Results:

           estimate      se     zval    pval    ci.lb    ci.ub      
outcomeAL   -0.3392  0.0879  -3.8589  0.0001  -0.5115  -0.1669  *** 
outcomePD    0.3534  0.0588   6.0057  &lt;.0001   0.2381   0.4688  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(robust(res, cluster=dat[&quot;trial&quot;]))</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 10; method: REML)

Variance Components:

outer factor: trial   (nlvls = 5)
inner factor: outcome (nlvls = 2)

            estim    sqrt  k.lvl  fixed  level 
tau^2.1    0.0327  0.1807      5     no     AL 
tau^2.2    0.0117  0.1083      5     no     PD 

    rho.AL  rho.PD    AL  PD 
AL       1             -   5 
PD  0.6088       1    no   - 

Test for Residual Heterogeneity:
QE(df = 8) = 128.2267, p-val &lt; .0001

Number of estimates:   10
Number of clusters:    5
Estimates per cluster: 2

Test of Moderators (coefficients 1:2):¹
F(df1 = 2, df2 = 3) = 41.6138, p-val = 0.0065

Model Results:

           estimate      se¹     tval¹  df¹    pval¹    ci.lb¹    ci.ub¹    
outcomeAL   -0.3392  0.1010   -3.3597    3   0.0437   -0.6605   -0.0179   * 
outcomePD    0.3534  0.0675    5.2338    3   0.0136    0.1385    0.5683   * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR1,
   approx t/F-tests and confidence intervals, df: residual method)</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 2 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>robust with clubSandwich=TRUE on rma_uni and rma_mv (CR0 to CR3, coef_test, conf_test, wald_test, errors, print)</dd>
<dt>R reference cases</dt><dd>115</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>113 of the 115 R cases matched, 2 did not; 11 of the 115 are R errors, which Python also raised with the same text in 11 (run on 3 December 2026, with R 4.5.2, clubSandwich 0.6.1 and <code>metafor</code> 5.3.4 (the main fits groups used R 4.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match: 2 with numeric difference beyond the tolerance; largest relative gap listed among them 1.1e-10; first ids club/uni/hack-design/CR2, club/uni/hack-design/adjust-FALSE</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The R side of this group ran under R 4.5.2 because clubSandwich is not installed for R 4.6; <code>metafor</code> 5.3.4 is the same package. Not covered: robust on an rma_glmm fit. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>robust (rma_uni and rma_mv)</dd>
<dt>R reference cases</dt><dd>180</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>180 of the 180 R cases matched, 0 did not; 31 of the 180 are R errors, which Python also raised with the same text in 31; largest relative gap among passing value cases 2.5e-13 (closed-form cases) (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/rp); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rp); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rp); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rp))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">clubSandwich=TRUE (CR2, Satterthwaite) is not covered: the R package is not installed, so it has no fresh R result. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, and the default grid of profile() is set with R&#x27;s qnorm(0.995), bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 442 of its 450 compared cases (441 of 450 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (profile|ls/bcg-mods-scale/alpha=1, profile|ls/bcg-mods-scale/alpha=2, profile|ls/bcg-scale-ablat/alpha=2, profile|sel/bcg-beta/tau2=1, profile|sel/bcg-halfnorm/tau2=1, profile|sel/bcg-logistic/delta=1, profile|sel/hack-negexp/delta=1) and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (442 of 450 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (449 of 450 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>robust (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>568</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>568 of the 568 compared R cases matched, 0 did not; 224 of the 568 are R errors, which Python also raised with the same text in 224; first comparison 564 of 568 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 564 of 568; the rerun of 13 December matched 565 of 568; the rerun of 16 December matched 565 of 568; the rerun of 17 December matched 568 of 568; the post-fix rerun matched 568 of 568. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 242 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). In 172 of the matched cases R&#x27;s result carries names that <code>metafor</code> for Python&#x27;s lacks (counted, not failed). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>robust (one non-default value for each of the 12 formal arguments of R&#x27;s robust.rma.uni, robust.rma.mv; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 of the 12 argument rows matched, 0 did not; previous run 10 of 12 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 12 matched rows of this name, 12 return a result: R&#x27;s own result changes with the argument in 8, it does not in 2 (the row shows only that Python accepts the argument), and in 2 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="club/uni/hack-design/CR2"><code>club/uni/hack-design/CR2</code> (group "robust with clubSandwich=TRUE on rma_uni and rma_mv (CR0 to CR3, coef_test, conf_test, wald_test, errors, print)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: p100:r1:club/uni/hack-design/CR2; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/cr2/runs.json, made by r1_jitter.py) and the package values at local commit 4465222c (implementation-cr2.json). Note: Measured at source local commit 4465222c: 5 values differ from R (largest absolute gap 4.96e-09; tolerance 1e-12 + 1e-10 relative, unchanged). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R&#x27;s own value moves by at least the gap at every failing element: smallest move/gap 19.98 (tightest element zval[1]: gap 3.59e-10, R moves 7.17e-09). R is never NA at a failing element.</li><li class="setaside-case" data-rule="R1" data-case="club/uni/hack-design/adjust-FALSE"><code>club/uni/hack-design/adjust-FALSE</code> (group "robust with clubSandwich=TRUE on rma_uni and rma_mv (CR0 to CR3, coef_test, conf_test, wald_test, errors, print)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: p100:r1:club/uni/hack-design/adjust-FALSE; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/cr2/runs.json, made by r1_jitter.py) and the package values at local commit 4465222c (implementation-cr2.json). Note: Measured at source local commit 4465222c: 5 values differ from R (largest absolute gap 4.96e-09; tolerance 1e-12 + 1e-10 relative, unchanged). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R&#x27;s own value moves by at least the gap at every failing element: smallest move/gap 19.98 (tightest element zval[1]: gap 3.59e-10, R moves 7.17e-09). R is never NA at a failing element.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (biasall_robust) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that rerun (20 December 2026, the comparisons behind the names that became Measured that day), so it does not show which of the switches a given case depends on; rows taken from a separate harness copy (the clubSandwich, vi0, gosh cluster, profile cl, predict vcov and rma_mv dfoptim optimiser rows) were not run with the defaults off and are left out of it. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_club">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.robust(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/robust.html"><code>robust</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/robust.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/robust.html"><code>robust</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/robust.html"><code>robust</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/robust.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>robust</code>, <code>robust.rma.mv</code>, <code>robust.rma.uni</code>.</p>
<p>R help page: <a href="topics/robust.html"><code>robust</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
