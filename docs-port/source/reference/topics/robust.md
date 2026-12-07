---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `robust`

```{raw} html
<p class="rd-title">Cluster-Robust Tests and Confidence Intervals for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="robust.html"><code>robust</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/robust.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>robust</code>, <code>robust.rma.uni</code>, <code>robust.rma.mv</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../robust.html"><code>robust</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A copy of the model (class RobustRmaUni or RobustRmaMv) whose estimates are replaced by the cluster-robust results. The R names are available as attributes with dots replaced by underscores. The results are printed with the usual print method of the model.</p><h4 class="py-notes-h">Examples</h4><p>Cluster-robust inference (CR1 and clubSandwich CR2) for dat.bangertdrowns2004, dat.konstantopoulos2011 and dat.berkey1998.</p></div>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="../anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/robust.html#examples">the examples of the R help page <code>robust</code></a>.</p>
```
