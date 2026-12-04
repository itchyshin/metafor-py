```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_mh`

```{raw} html
<p class="rd-title sig-summary">Meta-Analysis via the Mantel-Haenszel Method</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rma_mh(</span><span class="sig-l">    ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,</span><span class="sig-l">    t1i=None, t2i=None, measure=&quot;OR&quot;, data=None, slab=None, subset=None,</span><span class="sig-l">    add=0.5, to=&quot;only0&quot;, drop00=True, correct=True, level=95, verbose=False,</span><span class="sig-l">    digits=None, na_action=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/rma_mh_peto.py#L356-L488">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/rma.mh.html"><code>rma.mh</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/binary.html">binary data</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: rma.mh() (OR, RR, RD, IRR, IRD).

``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
(``subset=[-1]``), or a boolean mask of length k.

``options(na.action)`` is :func:`set_na_action` (&quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot;: studies with
missing values are left out of the fit; &quot;na.fail&quot;: they are an error); as in R, an ``na_action`` argument is
disregarded with a warning.  The value is kept and is the default
``na_action`` of residuals(), rstandard(), rstudent(), weights(), leave1out(), cumul() and the other
diagnostics.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class RmaMh (R class c(&quot;rma.mh&quot;,&quot;rma&quot;)). Attribute names follow R with &#x27;.&#x27; replaced by &#x27;_&#x27; (res[&quot;ci.lb&quot;] also works).</p><h4 class="py-notes-h">Examples</h4><p>Both R examples are translated.</p></div>
```

## Description

```{raw} html
<p>Function to fit equal-effects models to 2x2 table and person-time data via the Mantel-Haenszel method. See below and the introduction to the package for more details on these models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

rma_mh(
    ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,
    t1i=None, t2i=None, measure="OR", data=None, slab=None, subset=None,
    add=0.5, to="only0", drop00=True, correct=True, level=95, verbose=False,
    digits=None, na_action=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="ai" data-r="ai"><td><code>ai</code></td><td><code>ai</code></td><td><code>None</code></td><td>vector with the 2x2 table frequencies (upper left cell). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="bi" data-r="bi"><td><code>bi</code></td><td><code>bi</code></td><td><code>None</code></td><td>vector with the 2x2 table frequencies (upper right cell). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>None</code></td><td>vector with the 2x2 table frequencies (lower left cell). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="di" data-r="di"><td><code>di</code></td><td><code>di</code></td><td><code>None</code></td><td>vector with the 2x2 table frequencies (lower right cell). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>vector with the group sizes or row totals (first group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>vector with the group sizes or row totals (second group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="x1i" data-r="x1i"><td><code>x1i</code></td><td><code>x1i</code></td><td><code>None</code></td><td>vector with the number of events (first group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="x2i" data-r="x2i"><td><code>x2i</code></td><td><code>x2i</code></td><td><code>None</code></td><td>vector with the number of events (second group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="t1i" data-r="t1i"><td><code>t1i</code></td><td><code>t1i</code></td><td><code>None</code></td><td>vector with the total person-times (first group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="t2i" data-r="t2i"><td><code>t2i</code></td><td><code>t2i</code></td><td><code>None</code></td><td>vector with the total person-times (second group). See below and the documentation of the escalc function for more details.<br><span class="small">Python: A column name (string) when data is given, or a list or numpy array.</span></td></tr><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>&quot;OR&quot;</code></td><td>character string to specify the effect size measure to use for the meta-analysis. Possible options are &quot;RR&quot; for the (log transformed) risk ratio, &quot;OR&quot; for the (log transformed) odds ratio, &quot;RD&quot; for the risk difference, &quot;IRR&quot; for the (log transformed) incidence rate ratio, or &quot;IRD&quot; for the incidence rate difference.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame (pandas DataFrame) containing the data supplied to the function.<br><span class="small">Python: A pandas DataFrame or a dict of columns.</span></td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>optional vector with labels for the k studies.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>optional (logical or numeric) vector to specify the subset of studies that should be used for the analysis.</td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>0.5</code></td><td>non-negative number to specify the amount to add to zero cells or even counts when calculating the effect size estimates of the individual studies. Can also be a vector of two numbers, where the first number is used in the calculation of the estimates and the second number is used when applying the Mantel-Haenszel method. See below and the documentation of the escalc function for more details.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>&quot;only0&quot;</code></td><td>character string to specify when the values under add should be added (either &quot;only0&quot;, &quot;all&quot;, &quot;if0all&quot;, or &quot;none&quot;). Can also be a vector of two strings, where the first string again applies when calculating the estimates and the second string when applying the Mantel-Haenszel method. See below and the documentation of the escalc function for more details.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>True</code></td><td>logical to specify whether studies with no cases/events (or only cases) in both groups should be dropped when calculating the effect size estimates (the values for such studies are set to missing). Can also be a vector of two logicals, where the first applies to the calculation of the estimates and the second when applying the Mantel-Haenszel method. See below and the documentation of the escalc function for more details.</td></tr><tr data-args="correct" data-r="correct"><td><code>correct</code></td><td><code>correct</code></td><td><code>True</code></td><td>logical to specify whether to apply a continuity correction when computing the Cochran-Mantel-Haenszel test statistic.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>numeric value between 0 and 100 to specify the confidence interval level (the default is 95).</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the model fitting (the default is False).<br><span class="small">Python: Accepted for compatibility; no progress messages are printed.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is 4.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>additional arguments.<br><span class="small">Python: Accepts onlyo1, addyi and addvi (passed to the computation of the individual estimates, as in escalc) and outlist and time (accepted, no effect). Other keywords give a warning and are disregarded.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Not a working argument: a value given here is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot;, as in R, where na.action given to a model-fitting function falls into ... and is disregarded. How studies with missing values are handled is a module option, the counterpart of R&#x27;s options(na.action = ...): set it before fitting with metafor.set_na_action(&quot;na.omit&quot;), &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (the default is &quot;na.omit&quot;) and read it with metafor.get_na_action(). The value in force at fit time is stored on the fit as na_action and is the default of the methods that take an na_action keyword.</td></tr></tbody></table>
```

## Details

```{raw} html
<h3 class="rd-sub">Specifying the Data</h3><p>When the effect size measure is either the risk ratio (measure=&quot;RR&quot;), odds ratio (measure=&quot;OR&quot;), or risk difference (measure=&quot;RD&quot;), the studies are assumed to provide data in terms of 2x2 tables of the form: group 1 has ai (outcome 1), bi (outcome 2) and total n1i; group 2 has ci (outcome 1), di (outcome 2) and total n2i.</p><p>Here ai, bi, ci, and di denote the cell frequencies and n1i and n2i the row totals. For example, in a set of randomized clinical trials (RCTs) or cohort studies, group 1 and group 2 may refer to the treatment/exposed and placebo/control/non-exposed group, respectively, with outcome 1 denoting some event of interest (e.g., death) and outcome 2 its complement. In a set of case-control studies, group 1 and group 2 may refer to the group of cases and the group of controls, with outcome 1 denoting, for example, exposure to some risk factor and outcome 2 non-exposure. For these effect size measures, one needs to specify the cell frequencies via the ai, bi, ci, and di arguments (or alternatively, one can use the ai, ci, n1i, and n2i arguments).</p><p>Alternatively, when the effect size measure is the incidence rate ratio (measure=&quot;IRR&quot;) or the incidence rate difference (measure=&quot;IRD&quot;), the studies are assumed to provide data in terms of tables of the form: group 1 has x1i events and person-time t1i; group 2 has x2i events and person-time t2i. Here x1i and x2i denote the number of events in the first and the second group, respectively, and t1i and t2i the corresponding total person-times at risk.</p><h3 class="rd-sub">Mantel-Haenszel Method</h3><p>An approach for aggregating data of these types was suggested by Mantel and Haenszel (1959) and later extended by various authors (see references). The Mantel-Haenszel method provides a weighted estimate under an equal-effects model. The method is particularly advantageous when aggregating a large number of studies with small sample sizes (the so-called sparse data or increasing strata case).</p><p>When analyzing odds ratios, the Cochran-Mantel-Haenszel (CMH) test (Cochran, 1954; Mantel &amp; Haenszel, 1959) and Tarone&#x27;s test for heterogeneity (Tarone, 1985) are also provided (by default, the CMH test statistic is computed with the continuity correction; this can be switched off with correct=False). When analyzing incidence rate ratios, the Mantel-Haenszel (MH) test (Rothman et al., 2008) for person-time data is also provided (again, the correct argument controls whether the continuity correction is applied). When analyzing risk ratios, odds ratios, or incidence rate ratios, the printed results are given both in terms of the log and the raw units (for easier interpretation).</p><h3 class="rd-sub">Calculating Effect Size Estimates of the Individual Studies</h3><p>The Mantel-Haenszel method itself does not require the calculation of the effect size estimates of the individual studies (e.g., the observed log odds ratios of the k studies) and directly makes use of the cell/event counts. Zero cells/events are not a problem (except in extreme cases, such as when one of the two outcomes never occurs in any of the 2x2 tables or when there are no events for one of the two groups in any of the tables). Therefore, it is unnecessary to add some constant to the cell/event counts when there are zero cells/events.</p><p>However, for plotting and various other functions, it is necessary to calculate the effect size estimates for the k studies. Here, zero cells/events can be problematic, so adding a constant value to the cell/event counts ensures that all k values can be calculated. The add and to arguments are used to specify what value should be added to the cell/event counts and under what circumstances when calculating the estimates and when applying the Mantel-Haenszel method. Similarly, the drop00 argument is used to specify how studies with no cases/events (or only cases) in both groups should be handled. The documentation of the escalc function explains how the add, to, and drop00 arguments work. If only a single value for these arguments is specified (as per default), then these values are used when calculating the estimates and no adjustment to the cell/event counts is made when applying the Mantel-Haenszel method. Alternatively, when specifying two values for these arguments, the first value applies when calculating the estimates and the second value when applying the Mantel-Haenszel method.</p><p>Note that drop00 is set to True by default. Therefore, the effect size estimates for studies where ai=ci=0 or bi=di=0 or studies where x1i=x2i=0 are set to missing. When applying the Mantel-Haenszel method, such studies are not explicitly dropped (unless the second value of drop00 argument is also set to True), but this is practically not necessary, as they do not actually influence the results (assuming no adjustment to the cell/event counts are made when applying the Mantel-Haenszel method).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.mh&quot;,&quot;rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>aggregated log risk ratio, log odds ratio, risk difference, log rate ratio, or rate difference.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>standard error of the aggregated value.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>test statistics of the aggregated value.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-value.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence interval.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence interval.</td></tr><tr><td><code>QE</code></td><td><code>QE</code></td><td>test statistic of the test for heterogeneity.</td></tr><tr><td><code>QEp</code></td><td><code>QEp</code></td><td>corresponding p-value.</td></tr><tr><td><code>MH</code></td><td><code>MH</code></td><td>Cochran-Mantel-Haenszel test statistic (measure=&quot;OR&quot;) or Mantel-Haenszel test statistic (measure=&quot;IRR&quot;).</td></tr><tr><td><code>MHp</code></td><td><code>MHp</code></td><td>corresponding p-value.</td></tr><tr><td><code>TA</code></td><td><code>TA</code></td><td>test statistic of Tarone&#x27;s test for heterogeneity (only when measure=&quot;OR&quot;).</td></tr><tr><td><code>TAp</code></td><td><code>TAp</code></td><td>corresponding p-value (only when measure=&quot;OR&quot;).</td></tr><tr><td><code>k</code></td><td><code>k</code></td><td>number of studies included in the analysis.</td></tr><tr><td><code>yi, vi</code></td><td><code>yi, vi</code></td><td>the vector of estimates and corresponding sampling variances.</td></tr><tr><td><code>fit_stats</code></td><td><code>fit.stats</code></td><td>the log-likelihood, deviance, AIC, BIC, and AICc values under the unrestricted and restricted likelihood.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table>
```

## Methods

```{raw} html
<p>The fitted model prints in R&#x27;s format with print(res) (or res.print(digits=...)). If fit statistics should also be given, use res.summary() (or fitstats). The residuals, rstandard, and rstudent functions extract raw and standardized residuals. Leave-one-out diagnostics can be obtained with leave1out. Forest, funnel, radial, L&#x27;Abbe, and Baujat plots can be obtained with forest, funnel, radial, labbe, and baujat. The qqnorm function provides normal QQ plots of the standardized residuals. One can also call plot_rma on the fitted model object to obtain various plots at once. A cumulative meta-analysis (i.e., adding one observation at a time) can be obtained with cumul. Other extractor functions include coef, vcov, se, logLik, deviance, AIC, and BIC.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Cochran, W. G. (1954). Some methods for strengthening the common chi^2 tests. Biometrics, 10(4), 417-451. <a href="https://doi.org/10.2307/3001616">https://doi.org/10.2307/3001616</a></li><li>Greenland, S., &amp; Robins, J. M. (1985). Estimation of a common effect parameter from sparse follow-up data. Biometrics, 41(1), 55-68. <a href="https://doi.org/10.2307/2530643">https://doi.org/10.2307/2530643</a></li><li>Mantel, N., &amp; Haenszel, W. (1959). Statistical aspects of the analysis of data from retrospective studies of disease. Journal of the National Cancer Institute, 22(4), 719-748. <a href="https://doi.org/10.1093/jnci/22.4.719">https://doi.org/10.1093/jnci/22.4.719</a></li><li>Nurminen, M. (1981). Asymptotic efficiency of general noniterative estimators of common relative risk. Biometrika, 68(2), 525-530. <a href="https://doi.org/10.1093/biomet/68.2.525">https://doi.org/10.1093/biomet/68.2.525</a></li><li>Robins, J., Breslow, N., &amp; Greenland, S. (1986). Estimators of the Mantel-Haenszel variance consistent in both sparse data and large-strata limiting models. Biometrics, 42(2), 311-323. <a href="https://doi.org/10.2307/2531052">https://doi.org/10.2307/2531052</a></li><li>Rothman, K. J., Greenland, S., &amp; Lash, T. L. (2008). Modern epidemiology (3rd ed.). Philadelphia: Lippincott Williams &amp; Wilkins.</li><li>Sato, T., Greenland, S., &amp; Robins, J. M. (1989). On the variance estimator for the Mantel-Haenszel risk difference. Biometrics, 45(4), 1323-1324. <a href="https://www.jstor.org/stable/2531784">https://www.jstor.org/stable/2531784</a></li><li>Tarone, R. E. (1981). On summary estimators of relative risk. Journal of Chronic Diseases, 34(9-10), 463-468. <a href="https://doi.org/10.1016/0021-9681(81)90006-0">https://doi.org/10.1016/0021-9681(81)90006-0</a></li><li>Tarone, R. E. (1985). On heterogeneity tests based on efficient scores. Biometrika, 72(1), 91-95. <a href="https://doi.org/10.1093/biomet/72.1.91">https://doi.org/10.1093/biomet/72.1.91</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/rma.mh.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import rma_mh

dat_bcg = load_dataset("dat.bcg")
### meta-analysis of the (log) odds ratios using the Mantel-Haenszel method
print(rma_mh(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
print(rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):  92.68%
H^2 (total variability / sampling variability): 13.66

Test for Heterogeneity: 
Q(df = 12) = 163.9426, p-val < .0001

Model Results (log scale):

estimate      se      zval    pval    ci.lb    ci.ub 
 -0.4734  0.0410  -11.5444  <.0001  -0.5538  -0.3930 

Model Results (OR scale):

estimate   ci.lb   ci.ub 
  0.6229  0.5748  0.6750 

Cochran-Mantel-Haenszel Test:    CMH = 135.6889, df = 1,  p-val < 0.0001
Tarone's Test for Heterogeneity: X^2 = 171.7567, df = 12, p-val < 0.0001


Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):  92.13%
H^2 (total variability / sampling variability): 12.71

Test for Heterogeneity: 
Q(df = 12) = 152.5676, p-val < .0001

Model Results (log scale):

estimate      se      zval    pval    ci.lb    ci.ub 
 -0.4537  0.0393  -11.5338  <.0001  -0.5308  -0.3766 

Model Results (RR scale):

estimate   ci.lb   ci.ub 
  0.6353  0.5881  0.6862
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/rma.mh.html#examples">the examples of the R help page <code>rma.mh</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 723 of 744 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma_mh, rma_peto and their methods</dd>
<dt>R reference cases</dt><dd>744</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>723 of the 744 R cases matched, 21 did not; 31 of the 744 are R errors, which Python also raised with the same text in 16; largest relative gap among passing value cases 4.8e-15 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>ranef and blup on rma_mh and rma_peto: different error text from R (14 cases). The na.action argument is accepted although R disregards it (4 cases, a implementation extension). rma_mh print and summary with every study double-zero: R prints a CMH of NA, Python a message (2 cases). Data vectors of different length: different error text (1 case).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Names are compared only where the Python result carries names; 241 of the 744 cases are not checked for names. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#mhpeto">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.rma_mh(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/rma.mh.html"><code>rma.mh</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/rma.mh.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rma_mh.html"><code>rma_mh</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> labbe.rma(): pi=TRUE on rma.mh fits</p><p class="note-on-r"><strong>Note on R:</strong> labbe(pi=TRUE) for rma.mh fits stops in polygon()</p><p class="note-on-r"><strong>Note on R:</strong> qqnorm() of an rma.mh / rma.peto fit with NA estimates stops when `label` is used</p><p class="note-on-r"><strong>Note on R:</strong> funnel(yaxis=&quot;wi&quot;) of an rma.mh / rma.peto fit draws the studies at the weights of other studies when a study has no estimate</p><p class="note-on-r"><strong>Note on R:</strong> fsn() on rma.mh and rma.peto fits stops in `&amp;&amp;`</p><p class="note-on-r"><strong>Note on R:</strong> regtest() on rma.mh and rma.peto fits: &quot;Argument &#x27;tau2&#x27; must be a scalar.&quot;</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/rma.mh.html"><code>rma.mh</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/rma.mh.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>rma.mh</code>.</p>
<p>R help page: <a href="topics/rma.mh.html"><code>rma.mh</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
