```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `regtest`

```{raw} html
<p class="rd-title sig-summary">Regression Test for Funnel Plot Asymmetry</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.regtest(</span><span class="sig-l">    x, vi=None, sei=None, ni=None, model=&quot;rma&quot;, predictor=&quot;sei&quot;, ret_fit=False,</span><span class="sig-l">    digits=None, data=None, subset=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L630-L857">Source on GitHub</a></p></div>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>regtest (publication-bias and diagnostic-test comparison)</dd>
<dt>R reference cases</dt><dd>101</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>101 of the 101 R cases matched, 0 did not; 6 of the 101 are R errors, which Python also raised with the same text in 6; largest relative gap among passing value cases 2.4e-15 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;publication-bias and diagnostic tests&quot; (595 of 603 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of regtest</dd>
<dt>R reference cases</dt><dd>5</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 of the 5 R cases matched, 0 did not; 0 of the 5 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 14 per-function groups that replace the group &quot;printed output of the influence and bias results&quot; (47 of 47 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>regtest() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>31</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>31 of the 31 R cases matched, 0 did not; 5 of the 31 are R errors, which Python also raised with the same text in 5 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (175 of 175 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>regtest (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>264</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>264 of the 264 compared R cases matched, 0 did not; 138 of the 264 are R errors, which Python also raised with the same text in 138; first comparison 252 of 264 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 252 of 264; the rerun of 13 December matched 264 of 264; the rerun of 16 December matched 264 of 264; the rerun of 17 December matched 264 of 264; the post-fix rerun matched 264 of 264. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 11 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). In 80 of the matched cases R&#x27;s result carries names that <code>metafor</code> for Python&#x27;s lacks (counted, not failed). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>regtest (one non-default value for each of the 11 formal arguments of R&#x27;s regtest; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of the 11 argument rows matched, 0 did not; previous run 11 of 11 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 11 matched rows of this name, 11 return a result: R&#x27;s own result changes with the argument in 8, it does not in 2 (the row shows only that Python accepts the argument), and in 1 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias_regtest">this group on the Verification page</a>.</p>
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
