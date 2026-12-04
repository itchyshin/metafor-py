```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `anova`

```{raw} html
<p class="rd-title sig-summary">Likelihood Ratio and Wald-Type Tests for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.anova(</span><span class="sig-l">    x, object2=None, btt=None, X=None, att=None, Z=None, rhs=None, adjust=None,</span><span class="sig-l">    digits=None, refit=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1638-L1684">Source on GitHub</a></p></div>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Random-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.2800 (SE = 0.1443)
tau (square root of estimated tau^2 value):      0.5292
I^2 (total heterogeneity / total variability):   91.38%
H^2 (total variability / sampling variability):  11.60

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7112  0.1719  -4.1374  <.0001  -1.0481  -0.3743  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0269 (SE = 0.0236)
tau (square root of estimated tau^2 value):             0.1640
I^2 (residual heterogeneity / unaccounted variability): 38.41%
H^2 (unaccounted variability / sampling variability):   1.62
R^2 (amount of heterogeneity accounted for):            90.39%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 33.9192, p-val < .0001

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub      
intrcpt    6.6048  18.1960   0.3630  0.7166  -29.0587  42.2682      
ablat     -0.0308   0.0063  -4.9057  <.0001   -0.0432  -0.0185  *** 
year      -0.0032   0.0092  -0.3471  0.7285   -0.0212   0.0148      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Test of Moderators (coefficients 2:3):
QM(df = 2) = 33.9192, p-val < .0001


Hypotheses:             
1: ablat = 0 
2:  year = 0 

Results:
   estimate     se    zval   pval     
1:  -0.0308 0.0063 -4.9057 <.0001 *** 
2:  -0.0032 0.0092 -0.3471 0.7285     

Omnibus Test of Hypotheses:
QM(df = 2) = 33.9192, p-val < .0001
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/anova.rma.html#examples">the examples of the R help page <code>anova.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)&quot;, matched: 10 of 15 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)&quot;, matched: 10 of 11 recorded R cases and the record lists gaps (see the gap line).</p></div>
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
<dl class="ev">
<dt>Group</dt><dd>result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 11 R cases matched, 1 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 4.7e-09 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match: 1 with numeric difference beyond the tolerance; largest relative gap listed among them 1.5e-02; first ids selconfint/bcg-delta1</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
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
