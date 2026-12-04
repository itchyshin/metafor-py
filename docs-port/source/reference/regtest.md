```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `regtest`

```{raw} html
<p class="rd-title sig-summary">Regression Test for Funnel Plot Asymmetry</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.regtest(</span><span class="sig-l">    x, vi=None, sei=None, ni=None, model=&quot;rma&quot;, predictor=&quot;sei&quot;, ret_fit=False,</span><span class="sig-l">    digits=None, data=None, subset=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L598-L820">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/regtest.html"><code>regtest</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../examples/regtest-ranktest-bcg.html">regression and rank tests</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Regression test for funnel plot asymmetry (Egger-type tests).

Tests whether the effect size estimates are related to a chosen predictor (typically the
standard error); a relationship implies funnel plot asymmetry, which may indicate publication
bias. R: ``regtest()``.

Parameters
----------
x : array_like or RmaUni
    Effect size estimates, or a fitted model from :func:`rma`. If the model already includes
    moderators, the predictor is added to them, so asymmetry is tested after accounting for
    those moderators.
vi : array_like or None, default None
    Sampling variances. Ignored (with a warning) when ``x`` is a model.
sei : array_like or None, default None
    Standard errors (only one of ``vi`` and ``sei`` is needed). Ignored when ``x`` is a model.
ni : array_like or None, default None
    Sample sizes; only needed when a sample-size-based predictor is used.
model : {&quot;rma&quot;, &quot;lm&quot;}, default &quot;rma&quot;
    &quot;rma&quot; fits a fixed- or mixed-effects meta-regression model; &quot;lm&quot; fits a weighted
    regression with a multiplicative dispersion term.
predictor : {&quot;sei&quot;, &quot;vi&quot;, &quot;ni&quot;, &quot;ninv&quot;, &quot;sqrtni&quot;, &quot;sqrtninv&quot;}, default &quot;sei&quot;
    Predictor: standard error, sampling variance, sample size, inverse sample size, square
    root of the sample size, or inverse square root of the sample size.
ret_fit : bool, default False
    Whether to also return the full fitted model (attribute ``fit``).
digits : int or None, default None
    Number of decimal places used when printing.
data : dict or data frame, optional
    Data in which column names given for ``x``, ``vi``, ``sei``, ``ni`` and ``subset`` are looked up
    (R: ``data``).
subset : array_like or str, optional
    Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
    name of such a column in ``data``. Only used with vector input; ignored with a warning when
    ``x`` is a model (R: ``subset``).
**ddd
    Further arguments passed to the model fit: ``level``, ``method`` and ``test`` (for
    ``model=&quot;rma&quot;`` with a vector input; when ``x`` is a model these are taken from it). Any
    other argument is disregarded with a warning, as in R.

Returns
-------
BiasResult
    Object with attributes ``model``, ``predictor``, ``zval`` (the test statistic; a t value
    when the t-test is used), ``pval``, ``dfs``, ``method``, ``est`` and ``ci_lb``/``ci_ub`` (the intercept,
    a &quot;limit estimate&quot; of the pooled effect under infinite precision, to be interpreted
    cautiously) and ``fit`` (always kept, as in R; ``ret_fit`` only controls whether it is printed).

Notes
-----
The effect size measure is whatever was used to obtain the estimates. The regression tests
differ in the model, predictor and effect size measure used (Egger et al., 1997; Sterne and
Egger, 2005; Peters et al., 2006; Macaskill et al., 2001).

References
----------
Egger, M., Davey Smith, G., Schneider, M. and Minder, C. (1997). Bias in meta-analysis
detected by a simple, graphical test. BMJ, 315, 629-634.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; rt = mf.regtest(res)
&gt;&gt;&gt; round(float(rt.zval), 4), round(float(rt.pval), 4)
(2.5175, 0.0118)
&gt;&gt;&gt; rt2 = mf.regtest(yi, vi=vi, model=&quot;lm&quot;)
&gt;&gt;&gt; round(float(rt2.pval), 4)  # doctest: +ELLIPSIS
0.0...

See Also
--------
ranktest, trimfill, funnel</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A result object of class &quot;regtest&quot; (a BiasResult; its attributes use the R names with &quot;.&quot; replaced by &quot;_&quot;, and res[&quot;ci.lb&quot;] also works). It contains the following components. The results are formatted as text with the render_regtest function.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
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
<ul class="see-also"><li><a href="render_regtest.html"><code>render_regtest</code></a>: the printed text of a regression test</li><li><a href="ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Random-Effects Model (k = 15; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.1911 (SE = 0.2106)
tau (square root of estimated tau^2 value):      0.4371
I^2 (total heterogeneity / total variability):   38.19%
H^2 (total variability / sampling variability):  1.62

Test for Heterogeneity:
Q(df = 14) = 20.9184, p-val = 0.1037

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.8745  0.2080  -4.2049  <.0001  -1.2822  -0.4669  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: standard error

Test for Funnel Plot Asymmetry: t = -3.1783, df = 13, p = 0.0073
Limit Estimate (as sei -> 0):   b = -0.1512 (CI: -0.5130, 0.2106)


Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.8062, p = 0.0050
Limit Estimate (as sei -> 0):   b = -0.1639 (CI: -0.5681, 0.2402)


Regression Test for Funnel Plot Asymmetry

Model:     weighted regression with multiplicative dispersion
Predictor: standard error

Test for Funnel Plot Asymmetry: t = -3.1783, df = 13, p = 0.0073
Limit Estimate (as sei -> 0):   b = -0.1512 (CI: -0.5130, 0.2106)


Regression Test for Funnel Plot Asymmetry

Model:     mixed-effects meta-regression model
Predictor: standard error

Test for Funnel Plot Asymmetry: z = -2.8062, p = 0.0050
Limit Estimate (as sei -> 0):   b = -0.1639 (CI: -0.5681, 0.2402)

[-0.8303483  -1.05605267 -1.27833981 -0.04348511  0.22314355 -2.40751999
 -1.28093385 -1.19170271 -0.69574796 -2.20827441 -2.03815988 -0.85015093
 -0.79323064 -0.29933987 -1.57078846]

Regression Test for Funnel Plot Asymmetry
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/regtest.html#examples">the examples of the R help page <code>regtest</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;publication-bias and diagnostic tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif&quot;, matched: 591 of 603 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases; for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>publication-bias and diagnostic tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif</dd>
<dt>R reference cases</dt><dd>603</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>591 of the 603 R cases matched, 12 did not; 51 of the 603 are R errors, which Python also raised with the same text in 51; largest relative gap among passing value cases 6.1e-11 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>hettest with two studies (1 case): the score statistic is 0.05301153671 where R gives 0.05085059172 (relative 4.3e-2). vif on rma_ls fits (7 cases): relative gaps 7e-7 to 5.8e-6. vif on rma_mv and DL fits (4 cases): relative gaps just above 1e-10, up to 9.8e-10.</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">vif(sim) is not covered. No per-case tolerance override. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</dd>
<dt>R reference cases</dt><dd>47</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>47 of the 47 R cases matched, 0 did not; 1 of the 47 are R errors, which Python also raised with the same text in 1 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">3 to 5 cases per function on three data sets (bcg, hackshaw1998, egger2001). Counted apart from the influence and bias groups. </p>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>169 of the 175 R cases matched, 6 did not; 17 of the 175 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 6.1e-11 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match: 5 with type, length or names of a returned item differ; 1 with numeric difference beyond the tolerance; largest relative gap listed among them 3.6e-05; first ids predict/vcov, anova/X-contrast, anova/att-ls</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.regtest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/regtest.html"><code>regtest</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/regtest.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/regtest.html"><code>regtest</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> regtest() on rma.mh and rma.peto fits: &quot;Argument &#x27;tau2&#x27; must be a scalar.&quot;</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/regtest.html"><code>regtest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/regtest.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>regtest</code>.</p>
<p>R help page: <a href="topics/regtest.html"><code>regtest</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
