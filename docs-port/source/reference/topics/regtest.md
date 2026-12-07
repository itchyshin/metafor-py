---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `regtest`

```{raw} html
<p class="rd-title">Regression Test for Funnel Plot Asymmetry</p><p class="small">R help page <a href="regtest.html"><code>regtest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/regtest.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>regtest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../regtest.html"><code>regtest</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A result object of class &quot;regtest&quot; (a BiasResult; its attributes use the R names with &quot;.&quot; replaced by &quot;_&quot;, and res[&quot;ci.lb&quot;] also works). It contains the following components. The results are formatted as text with the render_regtest function.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to carry out (various versions of) Egger&#x27;s regression test for funnel plot asymmetry.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

regtest(
    x, vi=None, sei=None, ni=None, model="rma", predictor="sei", ret_fit=False,
    digits=None, data=None, subset=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector with the effect size estimates or a fitted model from rma (an RmaUni, RmaMh or RmaPeto object).</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>vector with the corresponding sampling variances. Ignored (with a warning) if x is a fitted model.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>optional vector with the corresponding sample sizes (only relevant when using the sample sizes (or a transformation thereof) as predictor).</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional (logical or numeric) vector to specify the subset of studies that should be included in the test.<br><span class="small">Python: Not available in Python yet. Select the studies before calling regtest (for example with a boolean mask on yi and vi).</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional data frame containing the variables given to the arguments above.<br><span class="small">Python: Not available in Python yet. Pass the vectors themselves (for example dat[&quot;yi&quot;]).</span></td></tr><tr data-args="model" data-r="model"><td><code>model</code></td><td><code>model</code></td><td><code>&quot;rma&quot;</code></td><td>either &quot;rma&quot; or &quot;lm&quot; to specify the type of model to use for the regression test. See Details.</td></tr><tr data-args="predictor" data-r="predictor"><td><code>predictor</code></td><td><code>predictor</code></td><td><code>&quot;sei&quot;</code></td><td>either &quot;sei&quot;, &quot;vi&quot;, &quot;ni&quot;, &quot;ninv&quot;, &quot;sqrtni&quot;, or &quot;sqrtninv&quot; to specify the predictor to use for the regression test. See Details.</td></tr><tr data-args="ret_fit" data-r="ret.fit"><td><code>ret_fit</code></td><td><code>ret.fit</code></td><td><code>False</code></td><td>logical to specify whether the full results from the fitted model should also be returned.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments: level, method and test are passed to the model fit (for model=&quot;rma&quot; with a vector input; when x is a fitted model these are taken from it).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>Various tests for funnel plot asymmetry have been suggested in the literature, including the rank correlation test by Begg and Mazumdar (1994) and the regression test by Egger et al. (1997). Extensions, modifications, and further developments of the regression test are described (among others) by Macaskill et al. (2001), Sterne and Egger (2005), Harbord et al. (2006), Peters et al. (2006), Rücker et al. (2008), and Moreno et al. (2009). The various versions of the regression test differ in terms of the model (either a weighted regression model with a multiplicative dispersion term or a fixed/mixed-effects meta-regression model is used), in terms of the predictor variable that the estimates are hypothesized to be related to when publication bias is present (suggested predictors include the standard error, the sampling variance, and the sample size or transformations thereof), and in terms of the effect size measure used (e.g., for 2×2 table data, one has the choice between various measures). The idea behind the various tests is the same though: If there is a relationship between the estimates and the chosen predictor, then this usually implies asymmetry in the funnel plot, which in turn may be an indication of publication bias. The regtest function can be used to carry out various versions of the regression test.</p><p>Via argument x, one can either pass a vector with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or a fitted model.</p><p>The model type for the regression test is chosen via the model argument, with model=&quot;lm&quot; for a weighted regression model with a multiplicative dispersion term or model=&quot;rma&quot; for a (mixed-effects) meta-regression model (the default).</p><p>The predictor for the test is chosen via the predictor argument: predictor=&quot;sei&quot; for the standard errors (the default), predictor=&quot;vi&quot; for the sampling variances, predictor=&quot;ni&quot; for the sample sizes, predictor=&quot;ninv&quot; for the inverse of the sample sizes, predictor=&quot;sqrtni&quot; for the square root of the sample sizes, or predictor=&quot;sqrtninv&quot; for the inverse square root of the sample sizes.</p><p>The effect size measure used for the regression test is simply determined by the values passed to the function or the measure that was used in fitting the original model (when passing a fitted model to the function).</p><p>When using the sample sizes (or a transformation thereof) as the predictor, one can use the ni argument to specify the sample sizes. When x is a vector with the estimates and it was computed with escalc, then the sample sizes should automatically be stored as an attribute of x and ni does not need to be specified.</p><p>When passing a fitted model to the function, arguments such as method, weighted, and test as used during the initial model fitting are also used for the regression test. If the model already included one or more moderators, then regtest will add the chosen predictor to the moderator(s) already included in the model. This way, one can test for funnel plot asymmetry after accounting first for the influence of the moderator(s) already included in the model.</p><p>The model used for conducting the regression test can also be used to obtain a &#x27;limit estimate&#x27; of the pooled effect. In particular, when the standard errors, sampling variances, or inverse (square root) sample sizes are used as the predictor, the model intercept in essence reflects the estimate under infinite precision. This is sometimes (cautiously) interpreted as the pooled estimate adjusted for publication bias.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;regtest&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>model</code></td><td><code>model</code></td><td>the model used for the regression test.</td></tr><tr><td><code>predictor</code></td><td><code>predictor</code></td><td>the predictor used for the regression test.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>the value of the test statistic.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the corresponding p-value</td></tr><tr><td><code>dfs</code></td><td><code>dfs</code></td><td>the degrees of freedom of the test statistic (if the test is based on a t-distribution).</td></tr><tr><td><code>fit</code></td><td><code>fit</code></td><td>the full results from the fitted model (when ret_fit=True).</td></tr><tr><td><code>est</code></td><td><code>est</code></td><td>the limit estimate (only for predictors &quot;sei&quot;, &quot;vi&quot;, &quot;ninv&quot;, or &quot;sqrtninv&quot; and when the model does not contain any additional moderators; None otherwise).</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence interval for the limit estimate.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence intervals for the limit estimate.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>The classical &#x27;Egger test&#x27; is obtained by setting model=&quot;lm&quot; and predictor=&quot;sei&quot;. For the random/mixed-effects version of the test, set model=&quot;rma&quot; (this is the default). See Sterne and Egger (2005) for details on these two types of models/tests.</p><p>When conducting a classical &#x27;Egger test&#x27;, the test of the limit estimate is the same as the &#x27;precision-effect test&#x27; (PET) of Stanley and Doucouliagos (2014). The limit estimate when using the sampling variance as predictor is sometimes called the &#x27;precision-effect estimate with SE&#x27; (PEESE) (Stanley &amp; Doucouliagos, 2014). A conditional procedure where we use the limit estimate when PET is not significant (i.e., when using the standard error as predictor) and the PEESE (i.e., when using the sampling variance as predictor) when PET is significant is sometimes called the PET-PEESE procedure (Stanley &amp; Doucouliagos, 2014).</p><p>All of the tests do not directly test for publication bias, but for a relationship between the estimates and the chosen predictor. If such a relationship is present, then this usually implies asymmetry in the funnel plot, which in turn may be an indication of publication bias. However, it is important to keep in mind that there can be other reasons besides publication bias that could lead to asymmetry in the funnel plot. For example, the sampling variances can be inherently corrected with the estimates for various effect size measures, which can induce artificial asymmetry in the funnel plot unrelated to publication bias (Macaskill et al., 2001; Moreno et al., 2009; Peters et al., 2006; Pustejovsky &amp; Rodgers, 2019; Zwetsloot et al., 2017). Using the sample sizes (or some transformation thereof) as the predictor can mitigate this issue.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Begg, C. B., &amp; Mazumdar, M. (1994). Operating characteristics of a rank correlation test for publication bias. Biometrics, 50(4), 1088–1101. <a href="https://doi.org/10.2307/2533446">https://doi.org/10.2307/2533446</a></li><li>Egger, M., Davey Smith, G., Schneider, M., &amp; Minder, C. (1997). Bias in meta-analysis detected by a simple, graphical test. British Medical Journal, 315(7109), 629–634. <a href="https://doi.org/10.1136/bmj.315.7109.629">https://doi.org/10.1136/bmj.315.7109.629</a></li><li>Harbord, R. M., Egger, M., &amp; Sterne, J. A. C. (2006). A modified test for small-study effects in meta-analyses of controlled trials with binary endpoints. Statistics in Medicine, 25(20), 3443–3457. <a href="https://doi.org/10.1002/sim.2380">https://doi.org/10.1002/sim.2380</a></li><li>Macaskill, P., Walter, S. D., &amp; Irwig, L. (2001). A comparison of methods to detect publication bias in meta-analysis. Statistics in Medicine, 20(4), 641–654. <a href="https://doi.org/10.1002/sim.698">https://doi.org/10.1002/sim.698</a></li><li>Moreno, S. G., Sutton, A. J., Ades, A. E., Stanley, T. D., Abrams, K. R., Peters, J. L., &amp; Cooper, N. J. (2009). Assessment of regression-based methods to adjust for publication bias through a comprehensive simulation study. BMC Medical Research Methodology, 9, 2. <a href="https://doi.org/10.1186/1471-2288-9-2">https://doi.org/10.1186/1471-2288-9-2</a></li><li>Peters, J. L., Sutton, A. J., Jones, D. R., Abrams, K. R., &amp; Rushton, L. (2006). Comparison of two methods to detect publication bias in meta-analysis. Journal of the American Medical Association, 295(6), 676–680. <a href="https://doi.org/10.1001/jama.295.6.676">https://doi.org/10.1001/jama.295.6.676</a></li><li>Pustejovsky, J. E., &amp; Rodgers, M. A. (2019). Testing for funnel plot asymmetry of standardized mean differences. Research Synthesis Methods, 10(1), 57–71. <a href="https://doi.org/10.1002/jrsm.1332">https://doi.org/10.1002/jrsm.1332</a></li><li>Rücker, G., Schwarzer, G., &amp; Carpenter, J. (2008). Arcsine test for publication bias in meta-analyses with binary outcomes. Statistics in Medicine, 27(5), 746–763. <a href="https://doi.org/10.1002/sim.2971">https://doi.org/10.1002/sim.2971</a></li><li>Stanley, T. D., &amp; Doucouliagos, H. (2014). Meta-regression approximations to reduce publication selection bias. Research Synthesis Methods, 5(1), 60–78. <a href="https://doi.org/10.1002/jrsm.1095">https://doi.org/10.1002/jrsm.1095</a></li><li>Sterne, J. A. C., &amp; Egger, M. (2005). Regression methods to detect publication and other bias in meta-analysis. In H. R. Rothstein, A. J. Sutton, &amp; M. Borenstein (Eds.) Publication bias in meta-analysis: Prevention, assessment, and adjustments (pp. 99–110). Chichester, England: Wiley.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Zwetsloot, P.-P., Van Der Naald, M., Sena, E. S., Howells, D. W., IntHout, J., De Groot, J. A. H., Chamuleau, S. A. J., MacLeod, M. R., &amp; Wever, K. E. (2017). Standardized mean differences cause funnel plot distortion in publication bias assessments. eLife, 6, e24260. <a href="https://doi.org/10.7554/elife.24260">https://doi.org/10.7554/elife.24260</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../render_regtest.html"><code>render_regtest</code></a>: the printed text of a regression test</li><li><a href="../ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="../trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="../tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="../fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="../selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/regtest.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{raw} html
<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R's example: <code>coef()</code>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, regtest, funnel

### copy data into 'dat' and examine data
dat0 = load_dataset("dat.egger2001")

keep = np.arange(len(dat0["ai"])) != 15            # R: subset=-16
### calculate log odds ratios and corresponding sampling variances (but remove ISIS-4 trial)
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat0, subset=keep)

### fit random-effects model
res = rma("yi", "vi", data=dat)
print(res)

### classical Egger test
print(regtest(res, model="lm"))
### mixed-effects meta-regression version of the Egger test
print(regtest(res))

yi, vi = dat["yi"], dat["vi"]
### same tests, but passing the estimates to the function directly
print(regtest(yi, vi=vi, model="lm"))
print(regtest(yi, vi=vi))

### if dat$yi is computed with escalc(), sample size information is stored in attributes
print(np.asarray(dat["yi"], dtype=float))

# NOTE: R finds the sample sizes in the 'ni' attribute of yi; the package's escalc() yi has none, so ni is passed explicitly
nitotal = np.asarray(dat["n1i"], dtype=float) + np.asarray(dat["n2i"], dtype=float)
### then this will also work
print(regtest(yi, vi=vi, ni=nitotal, predictor="ni"))

### similarly when passing a model object to the function
print(regtest(res, model="lm", predictor="ni", ni=nitotal))
print(regtest(res, model="lm", predictor="ninv", ni=nitotal))
print(regtest(res, predictor="ni", ni=nitotal))
print(regtest(res, predictor="ninv", ni=nitotal))

### otherwise have to supply sample sizes manually
yi = np.asarray(dat["yi"], dtype=float)            ### this removes the 'ni' attribute from 'yi'
print(regtest(yi, vi=vi, ni=nitotal, predictor="ni"))
res = rma("yi", "vi", data=dat)
print(regtest(res, predictor="ni", ni=nitotal))

### standard funnel plot (with standard errors on the y-axis)
funnel(res, refline=0)

### regression test (by default the standard errors are used as predictor)
reg = regtest(res)
print(reg)

### add regression line to funnel plot
# lines(...) is a base-R drawing call on the funnel plot; not translated

### regression test (using the sampling variances as predictor)
reg = regtest(res, predictor="vi")

### add regression line to funnel plot (using the sampling variances as predictor)
### add legend
# lines(...) / legend(...) are base-R drawing calls; not translated

### testing for asymmetry after accounting for the influence of a moderator
res = rma("yi", "vi", mods="~ year", data=dat)
print(regtest(res, model="lm"))
print(regtest(res))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (140 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 15; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.1911 (SE = 0.2106)
tau (square root of estimated tau^2 value):      0.4371
I^2 (total heterogeneity / total variability):   38.19%
H^2 (total variability / sampling variability):  1.62

Test for Heterogeneity:
Q(df = 14) = 20.9184, p-val = 0.1037

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.8745  0.2080  -4.2049  &lt;.0001  -1.2822  -0.4669  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, model=&quot;lm&quot;))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: standard error

Test for Funnel Plot Asymmetry: t = -3.1783, df = 13, p = 0.0073
Limit Estimate (as sei -&gt; 0):   b = -0.1512 (CI: -0.5130, 0.2106)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.8062, p = 0.0050
Limit Estimate (as sei -&gt; 0):   b = -0.1639 (CI: -0.5681, 0.2402)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(yi, vi=vi, model=&quot;lm&quot;))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: standard error

Test for Funnel Plot Asymmetry: t = -3.1783, df = 13, p = 0.0073
Limit Estimate (as sei -&gt; 0):   b = -0.1512 (CI: -0.5130, 0.2106)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(yi, vi=vi))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.8062, p = 0.0050
Limit Estimate (as sei -&gt; 0):   b = -0.1639 (CI: -0.5681, 0.2402)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.asarray(dat[&quot;yi&quot;], dtype=float))</code></p><pre class="out">[-0.8303483  -1.05605267 -1.27833981 -0.04348511  0.22314355 -2.40751999
 -1.28093385 -1.19170271 -0.69574796 -2.20827441 -2.03815988 -0.85015093
 -0.79323064 -0.29933987 -1.57078846]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(yi, vi=vi, ni=nitotal, predictor=&quot;ni&quot;))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: sample size

Test for Funnel Plot Asymmetry: z = 1.7938, p = 0.0728</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, model=&quot;lm&quot;, predictor=&quot;ni&quot;, ni=nitotal))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: sample size

Test for Funnel Plot Asymmetry: t = 2.8955, df = 13, p = 0.0125</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, model=&quot;lm&quot;, predictor=&quot;ninv&quot;, ni=nitotal))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: inverse of the sample size

Test for Funnel Plot Asymmetry: t = -2.3230, df = 13, p = 0.0370
Limit Estimate (as ni -&gt; inf):  b = -0.3731 (CI: -0.6872, -0.0591)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, predictor=&quot;ni&quot;, ni=nitotal))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: sample size

Test for Funnel Plot Asymmetry: z = 1.7938, p = 0.0728</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, predictor=&quot;ninv&quot;, ni=nitotal))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: inverse of the sample size

Test for Funnel Plot Asymmetry: z = -1.4313, p = 0.1524
Limit Estimate (as ni -&gt; inf):  b = -0.5636 (CI: -1.0712, -0.0559)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(yi, vi=vi, ni=nitotal, predictor=&quot;ni&quot;))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: sample size

Test for Funnel Plot Asymmetry: z = 1.7938, p = 0.0728</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, predictor=&quot;ni&quot;, ni=nitotal))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: sample size

Test for Funnel Plot Asymmetry: z = 1.7938, p = 0.0728</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(reg)</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.8062, p = 0.0050
Limit Estimate (as sei -&gt; 0):   b = -0.1639 (CI: -0.5681, 0.2402)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res, model=&quot;lm&quot;))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: standard error

Test for Funnel Plot Asymmetry: t = -3.1057, df = 12, p = 0.0091</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(regtest(res))</code></p><pre class="out">Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.3198, p = 0.0204</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/regtest.html#examples">the examples of the R help page <code>regtest</code></a>.</p>
```
