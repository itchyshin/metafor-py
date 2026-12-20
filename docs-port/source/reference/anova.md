```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `anova`

```{raw} html
<p class="rd-title sig-summary">Likelihood Ratio and Wald-Type Tests for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.anova(</span><span class="sig-l">    x, object2=None, btt=None, X=None, att=None, Z=None, rhs=None, adjust=None,</span><span class="sig-l">    digits=None, refit=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1845-L1891">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/anova.rma.html"><code>anova.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: anova.rma() for rma.uni, rma.ls and rma.mv (anova_mv): Wald tests (btt, att, X, Z) and
full-versus-reduced comparisons.</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, anova() handles rma_uni() fits; for rma_mv() fits use anova_mv(), which takes the same arguments (without att and Z).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma result (R class &quot;anova.rma&quot;) whose elements are accessed by name (e.g., res.QM or res[&quot;QM&quot;]). When btt or att is a list, the result is a list of such results (R class &quot;list.anova.rma&quot;). The results are formatted and printed with print() (or the .format() method); as_data_frame_anova() and as_data_frame_list_anova() turn them into data frames. The components are described below.</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>For two (nested) models fitted with rma_uni() or rma_mv(), the function provides a full versus reduced model comparison in terms of model fit statistics and a likelihood ratio test. When a single model is specified, a Wald-type test of one or more model coefficients or linear combinations thereof is carried out.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
anova(
    x, object2=None, btt=None, X=None, att=None, Z=None, rhs=None, adjust=None,
    digits=None, refit=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a model fitted with rma_uni() (use anova_mv() for a model fitted with rma_mv()).</td></tr><tr data-args="object2" data-r="object2"><td><code>object2</code></td><td><code>object2</code></td><td><code>None</code></td><td>an (optional) second model of the same class. Only relevant when conducting a model comparison and likelihood ratio test. See &#x27;Details&#x27;.</td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>optional vector of indices (1-based, as in R) or list thereof to specify which coefficients should be included in the Wald-type test. Can also be a string to search for (as a regular expression) in the coefficient names. See &#x27;Details&#x27;.<br><span class="small">Python: A list of index lists (e.g., btt=[[2], [3], [4, 5]]) gives one test per element.</span></td></tr><tr data-args="X" data-r="X"><td><code>X</code></td><td><code>X</code></td><td><code>None</code></td><td>optional numeric vector or matrix to specify one or more linear combinations of the coefficients in the model that should be tested. See &#x27;Details&#x27;.</td></tr><tr data-args="att" data-r="att"><td><code>att</code></td><td><code>att</code></td><td><code>None</code></td><td>optional vector of indices (or list thereof) to specify which scale coefficients should be included in the Wald-type test. Can also be a string to search for. See &#x27;Details&#x27;. Only relevant for location-scale models (see rma_uni).</td></tr><tr data-args="Z" data-r="Z"><td><code>Z</code></td><td><code>Z</code></td><td><code>None</code></td><td>optional numeric vector or matrix to specify one or more linear combinations of the scale coefficients in the model that should be tested. See &#x27;Details&#x27;. Only relevant for location-scale models (see rma_uni).</td></tr><tr data-args="rhs" data-r="rhs"><td><code>rhs</code></td><td><code>rhs</code></td><td><code>None</code></td><td>optional scalar or vector of values for the right-hand side of the null hypothesis when testing a set of coefficients (via btt or att) or linear combinations thereof (via X or Z). If unspecified, this defaults to a vector of zeros of the appropriate length. See &#x27;Details&#x27;.</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>None</code></td><td>optional argument to specify (as a string) a method for adjusting the p-values of Wald-type tests for multiple testing (&quot;holm&quot;, &quot;hochberg&quot;, &quot;hommel&quot;, &quot;bonferroni&quot;, &quot;BH&quot;, &quot;BY&quot;, &quot;fdr&quot;, or &quot;none&quot;; the same options as R&#x27;s p.adjust). Can be abbreviated. Can also be a logical and if True, then a Bonferroni correction is used.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="refit" data-r="refit"><td><code>refit</code></td><td><code>refit</code></td><td><code>False</code></td><td>logical to specify whether models fitted with REML estimation and differing in their fixed effects should be refitted with ML estimation when conducting a likelihood ratio test (the default is False).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. Accepted names (as in R) are test, L (old name of X), verbose, fixed (match a btt string literally), df, and abbrev; other names are disregarded with a warning.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used in three different ways:</p><p>When a single model is specified, the function provides a Wald-type test of one or more model coefficients, that is, H₀: β_{j ∈ btt} = 0, where β_{j ∈ btt} is the set of coefficients to be tested (by default whether the set of coefficients is significantly different from zero, but one can specify a different value under the null hypothesis via argument rhs).</p><p>In particular, for equal- or random-effects models (i.e., models without moderators), this is just the test of the single coefficient of the model (i.e., H₀: θ = 0 or H₀: μ = 0). For models including moderators, an omnibus test of all model coefficients is conducted that excludes the intercept (the first coefficient) if it is included in the model. If no intercept is included in the model, then the omnibus test includes all coefficients in the model including the first.</p><p>Alternatively, one can manually specify the indices of the coefficients to test via the btt (&#x27;betas to test&#x27;) argument. For example, with btt=[3, 4], only the third and fourth coefficients from the model are included in the test (indices are 1-based as in R; if an intercept is included in the model, then it corresponds to the first coefficient in the model). Instead of specifying the coefficient numbers, one can specify a string for btt. In that case, a regular-expression search is used to find all coefficient names that match the string. Using the btt argument, one can for example select all coefficients corresponding to a particular factor to test if the factor as a whole is significant. One can also specify a list of indices/strings, in which case tests of all list elements will be conducted. See &#x27;Examples&#x27;.</p><p>For location-scale models fitted with the rma_uni() function, one can use the att argument in an analogous manner to specify the indices of the scale coefficients to test (i.e., H₀: α_{j ∈ att} = 0, where α_{j ∈ att} is the set of coefficients to be tested).</p><p>When a single model is specified, one can use the X argument (¹) to specify a linear combination of the coefficients in the model that should be tested using a Wald-type test, that is, H₀: x̃β = 0, where x̃ is a (row) vector of the same length as there are coefficients in the model (by default whether the linear combination is significantly different from zero, but one can specify a different value under the null hypothesis via argument rhs). One can also specify a matrix of linear combinations via the X argument to test H₀: X̃β = 0, where each row of X̃ defines a particular linear combination to be tested (if rhs is used, then it should either be a scalar or of the same length as the number of combinations to be tested). If the matrix is of full rank, an omnibus Wald-type test of all linear combinations is also provided. Linear combinations can also be obtained with the predict() function, which provides corresponding confidence intervals. See also the pairmat() function for constructing a matrix of pairwise contrasts for testing the levels of a categorical moderator against each other.</p><p>For location-scale models fitted with the rma_uni() function, one can use the Z argument in an analogous manner to specify one or multiple linear combinations of the scale coefficients in the model that should be tested (i.e., H₀: Z̃α = 0).</p><p>When specifying two models for comparison, the function provides a likelihood ratio test (LRT) comparing the two models. The two models must be based on the same set of data, must be of the same class, and should be nested for the LRT to make sense. Also, LRTs are not meaningful when using REML estimation and the two models differ in terms of their fixed effects (setting refit=True automatically refits the two models using ML estimation). Also, the theory underlying LRTs is only really applicable when comparing models that were fitted with ML/REML estimation, so if some other estimation method was used to fit the two models, the results should be treated with caution.</p><p>(¹) This argument used to be called L, but was renamed to X (but using L in place of X still works).</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;anova.rma&quot;</code>. When a single model is specified (without any further arguments or together with the <code>btt</code> or <code>att</code> argument), the object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>QM</code></td><td><code>QM</code></td><td>test statistic of the Wald-type test of the model coefficients (or, when X is used, of the omnibus test of all linear combinations).</td></tr><tr><td><code>QMdf</code></td><td><code>QMdf</code></td><td>corresponding degrees of freedom.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>corresponding p-value.</td></tr><tr><td><code>btt</code></td><td><code>btt</code></td><td>indices of the coefficients tested by the Wald-type test.</td></tr><tr><td><code>k</code></td><td><code>k</code></td><td>number of estimates included in the analysis.</td></tr><tr><td><code>p</code></td><td><code>p</code></td><td>number of coefficients in the model (including the intercept).</td></tr><tr><td><code>m</code></td><td><code>m</code></td><td>number of coefficients included in the Wald-type test.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>When <code>btt</code> or <code>att</code> was a list, then the object is a list of class <code>&quot;list.anova.rma&quot;</code>, where each element is an <code>&quot;anova.rma&quot;</code> object as described above.</p><p>When argument <code>X</code> is used, the object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>QM</code></td><td><code>QM</code></td><td>test statistic of the omnibus Wald-type test of all linear combinations.</td></tr><tr><td><code>QMdf</code></td><td><code>QMdf</code></td><td>corresponding degrees of freedom.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>corresponding p-value.</td></tr><tr><td><code>hyp</code></td><td><code>hyp</code></td><td>when X is used: description of the linear combinations tested.</td></tr><tr><td><code>Xb</code></td><td><code>Xb</code></td><td>when X is used: values of the linear combinations.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>when X is used: standard errors of the linear combinations.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>when X is used: test statistics of the linear combinations.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.<br><span class="small">Python: when X is used: corresponding p-values; when two models are specified: p-value of the likelihood ratio test.</span></td></tr></tbody></table><p>When two models are specified, the object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>fit_stats_f</code></td><td><code>fit.stats.f</code></td><td>two models: log-likelihood, deviance, AIC, BIC, and AICc for the full model.</td></tr><tr><td><code>fit_stats_r</code></td><td><code>fit.stats.r</code></td><td>two models: log-likelihood, deviance, AIC, BIC, and AICc for the reduced model.</td></tr><tr><td><code>parms_f</code></td><td><code>parms.f</code></td><td>number of parameters in the full model.</td></tr><tr><td><code>parms_r</code></td><td><code>parms.r</code></td><td>number of parameters in the reduced model.</td></tr><tr><td><code>LRT</code></td><td><code>LRT</code></td><td>likelihood ratio test statistic.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-value.</td></tr><tr><td><code>QE_f</code></td><td><code>QE.f</code></td><td>test statistic of the test for (residual) heterogeneity from the full model.</td></tr><tr><td><code>QE_r</code></td><td><code>QE.r</code></td><td>test statistic of the test for (residual) heterogeneity from the reduced model.</td></tr><tr><td><code>tau2_f</code></td><td><code>tau2.f</code></td><td>estimated τ² value from the full model (missing for rma_mv() fits).</td></tr><tr><td><code>tau2_r</code></td><td><code>tau2.r</code></td><td>estimated τ² value from the reduced model (missing for rma_mv() fits).</td></tr><tr><td><code>R2</code></td><td><code>R2</code></td><td>amount (in percent) of the heterogeneity in the reduced model that is accounted for in the full model (missing for rma_mv() fits). This can be regarded as a pseudo R² statistic (Raudenbush, 2009). Note that the value may not be very accurate unless k is large (López-López et al., 2014).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>The function can also be used to conduct a likelihood ratio test (LRT) for the amount of (residual) heterogeneity in random- and mixed-effects models. The full model should then be fitted with either method=&quot;ML&quot; or method=&quot;REML&quot; and the reduced model with method=&quot;EE&quot; (or with tau2=0). The p-value for the test is based on a chi-square distribution with 1 degree of freedom, but actually needs to be adjusted for the fact that the parameter (i.e., τ²) falls on the boundary of the parameter space under the null hypothesis (see Viechtbauer, 2007, for more details).</p><p>LRTs for variance components in more complex models (as fitted with the rma_mv() function) can also be conducted in this manner, using anova_mv() (see &#x27;Examples&#x27;).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Hardy, R. J., &amp; Thompson, S. G. (1996). A likelihood approach to meta-analysis with random effects. Statistics in Medicine, 15(6), 619-629. <a href="https://doi.org/10.1002/(sici)1097-0258(19960330)15:6%3C619::aid-sim188%3E3.0.co;2-a">https://doi.org/10.1002/(sici)1097-0258(19960330)15:6%3C619::aid-sim188%3E3.0.co;2-a</a></li><li>Huizenga, H. M., Visser, I., &amp; Dolan, C. V. (2011). Testing overall and moderator effects in random effects meta-regression. British Journal of Mathematical and Statistical Psychology, 64(1), 1-19. <a href="https://doi.org/10.1348/000711010X522687">https://doi.org/10.1348/000711010X522687</a></li><li>López-López, J. A., Marín-Martínez, F., Sánchez-Meca, J., Van den Noortgate, W., &amp; Viechtbauer, W. (2014). Estimation of the predictive power of the model in mixed-effects meta-regression: A simulation study. British Journal of Mathematical and Statistical Psychology, 67(1), 30-48. <a href="https://doi.org/10.1111/bmsp.12002">https://doi.org/10.1111/bmsp.12002</a></li><li>Raudenbush, S. W. (2009). Analyzing effect sizes: Random effects models. In H. Cooper, L. V. Hedges, &amp; J. C. Valentine (Eds.), The handbook of research synthesis and meta-analysis (2nd ed., pp. 295-315). New York: Russell Sage Foundation.</li><li>Viechtbauer, W. (2007). Hypothesis tests for population heterogeneity in meta-analysis. British Journal of Mathematical and Statistical Psychology, 60(1), 29-60. <a href="https://doi.org/10.1348/000711005X64042">https://doi.org/10.1348/000711005X64042</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697-715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="anova_mv.html"><code>anova_mv</code></a>: the same tests for models fitted with rma_mv</li><li><a href="print_list_anova.html"><code>print_list_anova</code></a>: print a list of Wald tests</li><li><a href="as_data_frame_anova.html"><code>as_data_frame_anova</code></a>: the table of a Wald or likelihood ratio test</li><li><a href="pairmat.html"><code>pairmat</code></a>: matrix of all pairwise contrasts</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/anova.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, format_list_anova
import numpy as np
from metafor import escalc, rma, rma_mv, vcalc, anova, predict
from metafor import anova_mv

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit random-effects model
res1 = rma("yi", "vi", data=dat, method="ML")
print(res1)

### fit mixed-effects model with two moderators (absolute latitude and publication year)
res2 = rma("yi", "vi", mods="~ ablat + year", data=dat, method="ML")
print(res2)

### Wald-type test of the two moderators
print(anova(res2))

### alternative way of specifying the same test
print(anova(res2, X=np.array([[0, 1, 0], [0, 0, 1]], float)))

### corresponding likelihood ratio test
print(anova(res1, res2))

### Wald-type test of a linear combination
print(anova(res2, X=np.array([1.0, 35, 1970])))

### use predict() to obtain the same linear combination (with its CI)
print(predict(res2, newmods=np.array([[35.0, 1970]])))

### Wald-type tests of several linear combinations
Xc = np.column_stack([np.ones(7), np.arange(0, 61, 10.0), np.full(7, 1970.0)])
print(anova(res2, X=Xc))

### adjust for multiple testing with the Bonferroni method
print(anova(res2, X=Xc, adjust="bonf"))

### mixed-effects model with three moderators
res3 = rma("yi", "vi", mods="~ ablat + year + alloc", data=dat, method="ML")
print(res3)

### Wald-type test of the 'alloc' factor
print(anova(res3, btt=[4, 5]))

### instead of specifying the coefficient numbers, grep for "alloc"
print(anova(res3, btt="alloc"))

### specify a list for the 'btt' argument
print(format_list_anova(anova(res3, btt=[[2], [3], [4, 5]])))

### adjust for multiple testing with the Bonferroni method
print(format_list_anova(anova(res3, btt=[[2], [3], [4, 5]], adjust="bonf")))

############################################################################

### an example of doing LRTs of variance components in more complex models
dk = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk)

### likelihood ratio test of the district-level variance component
res0 = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk, sigma2=[0.0, np.nan])
print(anova_mv(res, res0))

### likelihood ratio test of the school-level variance component
res0 = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk, sigma2=[np.nan, 0.0])
print(anova_mv(res, res0))

### likelihood ratio test of both variance components simultaneously
res0 = rma_mv("yi", "vi", data=dk)
print(anova_mv(res, res0))

############################################################################

### an example illustrating a workflow involving cluster-robust inference
da = load_dataset("dat.assink2016")

### assume that the effect sizes within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=da, rho=0.6)

### fit multilevel model using this approximate V matrix
res = rma_mv("yi", V, random="~ 1 | study/esid", data=da)
print(res)

### likelihood ratio tests of the two variance components
res0 = rma_mv("yi", V, random="~ 1 | study/esid", data=da, sigma2=[0.0, np.nan])
print(anova_mv(res, res0))
res0 = rma_mv("yi", V, random="~ 1 | study/esid", data=da, sigma2=[np.nan, 0.0])
print(anova_mv(res, res0))

### use cluster-robust methods for inferences about the fixed effects
# Python: robust(res, cluster=study, clubSandwich=TRUE) is skipped, it fails in R itself (clubSandwich not installed)

### examine if 'deltype' is a potential moderator
# Python: skipped as well, the clubSandwich step needs a package that is not installed in R

### note: the (denominator) dfs for the omnibus F-test are very low, so the results
### of this test may not be trustworthy; consider using cluster wild bootstrapping
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# R: library(wildmeta); Wald_test_cwb(res, constraints=constrain_zero(2:3), R=1000, seed=1234)
# The wildmeta package is an R package; there is no Python version of Wald_test_cwb.
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (217 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res1)</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.2800 (SE = 0.1443)
tau (square root of estimated tau^2 value):      0.5292
I^2 (total heterogeneity / total variability):   91.38%
H^2 (total variability / sampling variability):  11.60

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7112  0.1719  -4.1374  &lt;.0001  -1.0481  -0.3743  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res2)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0269 (SE = 0.0236)
tau (square root of estimated tau^2 value):             0.1640
I^2 (residual heterogeneity / unaccounted variability): 38.41%
H^2 (unaccounted variability / sampling variability):   1.62
R^2 (amount of heterogeneity accounted for):            90.39%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 33.9192, p-val &lt; .0001

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub      
intrcpt    6.6048  18.1960   0.3630  0.7166  -29.0587  42.2682      
ablat     -0.0308   0.0063  -4.9057  &lt;.0001   -0.0432  -0.0185  *** 
year      -0.0032   0.0092  -0.3471  0.7285   -0.0212   0.0148      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res2))</code></p><pre class="out">Test of Moderators (coefficients 2:3):
QM(df = 2) = 33.9192, p-val &lt; .0001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res2, X=np.array([[0, 1, 0], [0, 0, 1]], float)))</code></p><pre class="out">Hypotheses:             
1: ablat = 0 
2:  year = 0 

Results:
   estimate     se    zval   pval     
1:  -0.0308 0.0063 -4.9057 &lt;.0001 *** 
2:  -0.0032 0.0092 -0.3471 0.7285     

Omnibus Test of Hypotheses:
QM(df = 2) = 33.9192, p-val &lt; .0001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res1, res2))</code></p><pre class="out">        df     AIC     BIC    AICc   logLik     LRT   pval       QE  tau^2 
Full     4 23.2922 25.5520 28.2922  -7.6461                 28.3251 0.0269 
Reduced  2 29.3302 30.4601 30.5302 -12.6651 10.0379 0.0066 152.2330 0.2800 
             R^2 
Full             
Reduced 90.3948% </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res2, X=np.array([1.0, 35, 1970])))</code></p><pre class="out">Hypothesis:                                      
1: intrcpt + 35*ablat + 1970*year = 0 

Results:
   estimate     se    zval   pval     
1:  -0.7533 0.0837 -9.0039 &lt;.0001 *** 

Test of Hypothesis:
QM(df = 1) = 81.0700, p-val &lt; .0001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res2, newmods=np.array([[35.0, 1970]])))</code></p><pre class="out">    pred     se   ci.lb   ci.ub   pi.lb   pi.ub 
 -0.7533 0.0837 -0.9173 -0.5893 -1.1142 -0.3925 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res2, X=Xc))</code></p><pre class="out">Hypotheses:                                      
1:            intrcpt + 1970*year = 0 
2: intrcpt + 10*ablat + 1970*year = 0 
3: intrcpt + 20*ablat + 1970*year = 0 
4: intrcpt + 30*ablat + 1970*year = 0 
5: intrcpt + 40*ablat + 1970*year = 0 
6: intrcpt + 50*ablat + 1970*year = 0 
7: intrcpt + 60*ablat + 1970*year = 0 

Results:
   estimate     se    zval   pval     
1:   0.3264 0.2027  1.6104 0.1073     
2:   0.0179 0.1465  0.1224 0.9025     
3:  -0.2906 0.0987 -2.9431 0.0032  ** 
4:  -0.5991 0.0771 -7.7740 &lt;.0001 *** 
5:  -0.9076 0.1002 -9.0580 &lt;.0001 *** 
6:  -1.2161 0.1485 -8.1895 &lt;.0001 *** 
7:  -1.5246 0.2049 -7.4419 &lt;.0001 *** </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res2, X=Xc, adjust=&quot;bonf&quot;))</code></p><pre class="out">Hypotheses:                                      
1:            intrcpt + 1970*year = 0 
2: intrcpt + 10*ablat + 1970*year = 0 
3: intrcpt + 20*ablat + 1970*year = 0 
4: intrcpt + 30*ablat + 1970*year = 0 
5: intrcpt + 40*ablat + 1970*year = 0 
6: intrcpt + 50*ablat + 1970*year = 0 
7: intrcpt + 60*ablat + 1970*year = 0 

Results:
   estimate     se    zval   pval     
1:   0.3264 0.2027  1.6104 0.7512     
2:   0.0179 0.1465  0.1224 1.0000     
3:  -0.2906 0.0987 -2.9431 0.0227   * 
4:  -0.5991 0.0771 -7.7740 &lt;.0001 *** 
5:  -0.9076 0.1002 -9.0580 &lt;.0001 *** 
6:  -1.2161 0.1485 -8.1895 &lt;.0001 *** 
7:  -1.5246 0.2049 -7.4419 &lt;.0001 *** </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res3)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0329 (SE = 0.0272)
tau (square root of estimated tau^2 value):             0.1814
I^2 (residual heterogeneity / unaccounted variability): 33.24%
H^2 (unaccounted variability / sampling variability):   1.50
R^2 (amount of heterogeneity accounted for):            88.24%

Test for Residual Heterogeneity:
QE(df = 8) = 26.2030, p-val = 0.0010

Test of Moderators (coefficients 2:5):
QM(df = 4) = 31.2609, p-val &lt; .0001

Model Results:

                 estimate       se     zval    pval     ci.lb    ci.ub      
intrcpt          -10.0824  23.9973  -0.4201  0.6744  -57.1162  36.9514      
ablat             -0.0277   0.0071  -3.9298  &lt;.0001   -0.0416  -0.0139  *** 
year               0.0053   0.0122   0.4371  0.6620   -0.0185   0.0292      
allocrandom       -0.2826   0.2540  -1.1127  0.2658   -0.7804   0.2152      
allocsystematic   -0.1104   0.2551  -0.4330  0.6650   -0.6104   0.3895      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res3, btt=[4, 5]))</code></p><pre class="out">Test of Moderators (coefficients 4:5):
QM(df = 2) = 1.4674, p-val = 0.4801</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res3, btt=&quot;alloc&quot;))</code></p><pre class="out">Test of Moderators (coefficients 4:5):
QM(df = 2) = 1.4674, p-val = 0.4801</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(format_list_anova(anova(res3, btt=[[2], [3], [4, 5]])))</code></p><pre class="out">  coefs      QM df   pval     
1     2 15.4434  1 &lt;.0001 *** 
2     3  0.1911  1 0.6620     
3   4:5  1.4674  2 0.4801     </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(format_list_anova(anova(res3, btt=[[2], [3], [4, 5]], adjust=&quot;bonf&quot;)))</code></p><pre class="out">  coefs      QM df   pval     
1     2 15.4434  1 0.0003 *** 
2     3  0.1911  1 1.0000     
3   4:5  1.4674  2 1.0000     </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova_mv(res, res0))</code></p><pre class="out">        df     AIC     BIC    AICc   logLik     LRT   pval       QE 
Full     3 21.9174 27.9394 22.3880  -7.9587                578.8640 
Reduced  2 37.6910 41.7057 37.9218 -16.8455 17.7736 &lt;.0001 578.8640 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova_mv(res, res0))</code></p><pre class="out">        df     AIC     BIC    AICc   logLik     LRT   pval       QE 
Full     3 21.9174 27.9394 22.3880  -7.9587                578.8640 
Reduced  2 68.4330 72.4476 68.6637 -32.2165 48.5155 &lt;.0001 578.8640 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova_mv(res, res0))</code></p><pre class="out">        df      AIC      BIC     AICc    logLik      LRT   pval       QE 
Full     3  21.9174  27.9394  22.3880   -7.9587                 578.8640 
Reduced  1 439.7236 441.7310 439.7991 -218.8618 421.8062 &lt;.0001 578.8640 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 100; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed      factor 
sigma^2.1  0.0807  0.2841     17     no       study 
sigma^2.2  0.1545  0.3931    100     no  study/esid 

Test for Heterogeneity:
Q(df = 99) = 745.4385, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.3678  0.0965  3.8097  0.0001  0.1786  0.5570  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova_mv(res, res0))</code></p><pre class="out">        df      AIC      BIC     AICc   logLik    LRT   pval       QE 
Full     3 151.5334 159.3188 151.7861 -72.7667               745.4385 
Reduced  2 157.3625 162.5528 157.4875 -76.6813 7.8291 0.0051 745.4385 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova_mv(res, res0))</code></p><pre class="out">        df      AIC      BIC     AICc    logLik      LRT   pval       QE 
Full     3 151.5334 159.3188 151.7861  -72.7667                 745.4385 
Reduced  2 528.5630 533.7532 528.6880 -262.2815 379.0295 &lt;.0001 745.4385 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>anova() on rma_uni and rma_ls fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>50</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>50 of the 50 R cases matched, 0 did not; 1 of the 50 are R errors, which Python also raised with the same text in 1; largest relative gap among passing value cases 1.8e-12 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/mh); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1144 of 1144 cases in all): each case is counted for the function its R call ends in. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (u-ML-ls|fit, u-ML-ls|ranef, u-ML-ls|vcov, u-REML-ls|fit, u-REML-ls|print, u-REML-ls|summary, u-REML-ls|vcov) and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2336 of 2345 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2343 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova() on rma_glmm fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 6 of the 6 are R errors, which Python also raised with the same text in 6 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/mh); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)&quot; (136 of 136 cases in all): each case is counted for the function its R call ends in. Not covered: UM.RS, CM with moderators, control options. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (u-ML-ls|fit, u-ML-ls|ranef, u-ML-ls|vcov, u-REML-ls|fit, u-REML-ls|print, u-REML-ls|summary, u-REML-ls|vcov) and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2336 of 2345 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2343 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>16</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>16 of the 16 R cases matched, 0 did not; 4 of the 16 are R errors, which Python also raised with the same text in 4 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (175 of 175 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova() on rma_ls fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;result methods of rma_ls fits&quot; (15 of 15 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova() on selmodel fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>1</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1 of the 1 R cases matched, 0 did not; 0 of the 1 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 6 per-function groups that replace the group &quot;result methods of selmodel fits&quot; (10 of 11 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova() on rma_glmm fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 2 of the 2 are R errors, which Python also raised with the same text in 2 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;result methods of rma_glmm fits&quot; (16 of 16 cases in all): each case is counted for the function its R call ends in. 2 of the 2 cases are R errors (R itself stops), so 0 compare computed values. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova (Wald tests btt / X / att / Z / rhs / adjust, likelihood ratio tests between nested fits with and without refit, and the errors R gives)</dd>
<dt>R reference cases</dt><dd>176</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>176 of the 176 R cases matched, 0 did not; 53 of the 176 are R errors, which Python also raised with the same text in 53 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-predict-confint-allclasses-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pc); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pc); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1 and 2, ties, zero variances); each case is counted for the generic its call exercises, and a case matches only if all its numbers and, where printed text is compared, its text agree, or R and Python both stop with the same message. R has no working confint or anova for rma_glmm and no anova for rma_mh or rma_peto; Python stops with the same text there, and those cases count as matched. Names are compared only where the Python result carries names. Not compared: printed text of logLik, AIC, BIC, coef and vcov (R returns classed objects). Not covered: selection models, robust, permutest, profile, blup; rma_glmm CM.AL and conditional IRR models; confint on rma_mv with UN structure over all components; predict(na_action) and confint(control) on rma_mv. A case is classed as R numerical noise when R&#x27;s own value or text moves under a change of 1e-12 in one input by more than the tolerance; such a case still counts as not matched. A second check re-counted every figure and re-ran failing cases by hand. It notes that 27 of the 150 error cases that match are errors at the fit step, before the function itself is reached, and that 9 matches lie above half of the tolerance. The comparison script had three faults of its own, repaired after the first run (1646 of 1781 matched at first); the first run is kept. Post-fix rerun, 6 December 2026: the first comparison gave 1646 of 1781 (1690 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 1728 of 1781, and no case changed from matched to unmatched. Of the 38 cases that changed to matched, 26 are one change of the wording of an error message and only 12 are changes in numbers or printed output; some matches are on R&#x27;s own incidental error messages. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 25 cases changed to matched and none to not matched; the comparison as a whole now matches 1753 of its 1781 compared cases (1728 of 1781 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 23 cases changed to matched and none to not matched; the comparison as a whole now matches 1776 of its 1781 compared cases (1753 of 1781 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1776 of its 1781 compared cases (1776 of 1781 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>anova (one non-default value for each of the 11 formal arguments of R&#x27;s anova.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of the 11 argument rows matched, 0 did not; previous run 10 of 11 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 11 matched rows of this name, 11 return a result: R&#x27;s own result changes with the argument in 9, it does not in 1 (the row shows only that Python accepts the argument), and in 1 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (fits_uni_m_anova, fits_ls_m_anova, pc_anova_fresh, argsweep_anova_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#meth_anova">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.anova(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/anova.rma.html"><code>anova.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/anova.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/anova.html"><code>anova</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/anova.rma.html"><code>anova.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/anova.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>anova.rma</code>.</p>
<p>R help page: <a href="topics/anova.rma.html"><code>anova.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
