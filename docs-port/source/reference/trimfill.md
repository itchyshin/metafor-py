```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `trimfill`

```{raw} html
<p class="rd-title sig-summary">Trim and Fill Analysis for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.trimfill(</span><span class="sig-l">    x, side=None, estimator=&quot;L0&quot;, maxiter=100, verbose=False, ilim=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L372-L580">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html"><code>trimfill</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/pubbias.html">publication bias</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Trim-and-fill method for estimating and adjusting for funnel plot asymmetry.

Estimates the number of studies missing from a meta-analysis because of suppression of the
most extreme results on one side of the funnel plot (Duval and Tweedie, 2000a, 2000b), imputes
them, and refits the model to the augmented data. R: ``trimfill()``.

The method is a nonparametric (rank-based) data augmentation technique and applies only to
equal- or random-effects models without moderators. It is best treated as a sensitivity
analysis for one particular form of publication bias, not as a way of obtaining a more
&quot;valid&quot; pooled estimate.

Parameters
----------
x : RmaUni
    A fitted model from :func:`rma` (``rma.uni``) without moderators.
side : {&quot;left&quot;, &quot;right&quot;} or None, default None
    Side of the funnel plot on which the missing studies are imputed. If None, the side is
    chosen from the sign of the slope of the regression test (see :func:`regtest`).
estimator : {&quot;L0&quot;, &quot;R0&quot;, &quot;Q0&quot;}, default &quot;L0&quot;
    Estimator of the number of missing studies. &quot;L0&quot; and &quot;R0&quot; are recommended; &quot;R0&quot; also
    gives a test of the null hypothesis of no missing studies on the chosen side.
maxiter : int, default 100
    Maximum number of iterations of the trim-and-fill algorithm.
verbose : bool, default False
    Whether to print progress of the iterative algorithm.
ilim : array_like or None, default None
    Lower and upper limits for the imputed values (for bounded effect sizes such as
    correlations or proportions). If None, no limits are used.
**ddd
    Further arguments passed on to the model refits (for example ``level``).

Returns
-------
RmaUniTrimfill
    A fitted ``rma.uni`` object based on the augmented data, with the usual attributes
    (``beta``, ``se``, ``ci_lb``, ``ci_ub``, ``tau2``, ...) plus ``k0`` (estimated number of
    missing studies), ``se_k0`` (its standard error), ``side`` (side of imputation),
    ``p_k0`` (p-value for no missing studies, only for ``estimator=&quot;R0&quot;``, else NaN),
    ``yi`` and ``vi`` (observed plus imputed values) and ``fill`` (boolean array, True for
    imputed studies).

Notes
-----
The same model type (equal- or random-effects, estimator, weighting) as in ``x`` is used
during trimming and for the final fit. To use a different model for the final analysis,
refit the augmented ``yi``/``vi`` with :func:`rma`.

References
----------
Duval, S. and Tweedie, R. (2000). Trim and fill: A simple funnel-plot-based method of
testing and adjusting for publication bias in meta-analysis. Biometrics, 56, 455-463.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; tf = mf.trimfill(res)
&gt;&gt;&gt; int(tf.k0), tf.side
(3, &#x27;left&#x27;)
&gt;&gt;&gt; round(float(tf.beta[0]), 4)
0.3456
&gt;&gt;&gt; int(tf.fill.sum())
3

See Also
--------
regtest, ranktest, fsn, funnel</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An RmaUniTrimfill object (an rma_uni fit, R class c(&quot;rma.uni.trimfill&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)). It contains the same components as objects created by rma_uni, except that the data are augmented by the trim and fill method. The following components are also added. The results of the fitted model after the data augmentation are printed like any rma_uni fit. Calling funnel on the object provides a funnel plot of the observed and imputed data.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to carry out a trim and fill analysis for rma_uni fits (objects of R class &quot;rma.uni&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

trimfill(
    x, side=None, estimator="L0", maxiter=100, verbose=False, ilim=None, **ddd
)
# S3 method for class 'rma.uni'
trimfill(
    x, side=None, estimator="L0", maxiter=100, verbose=False, ilim=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted rma_uni model (an RmaUni object) without moderators.</td></tr><tr data-args="side" data-r="side"><td><code>side</code></td><td><code>side</code></td><td><code>None</code></td><td>optional character string (either &quot;left&quot; or &quot;right&quot;) to specify on which side of the funnel plot the missing studies should be imputed. If left unspecified, the side is chosen within the function depending on the results of the regression test (see regtest for details on this test).</td></tr><tr data-args="estimator" data-r="estimator"><td><code>estimator</code></td><td><code>estimator</code></td><td><code>&quot;L0&quot;</code></td><td>character string (either &quot;L0&quot;, &quot;R0&quot;, or &quot;Q0&quot;) to specify the estimator for the number of missing studies (the default is &quot;L0&quot;).</td></tr><tr data-args="maxiter" data-r="maxiter"><td><code>maxiter</code></td><td><code>maxiter</code></td><td><code>100</code></td><td>integer to specify the maximum number of iterations for the trim and fill method (the default is 100).</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the iterative algorithm used as part of the trim and fill method (the default is False).</td></tr><tr data-args="ilim" data-r="ilim"><td><code>ilim</code></td><td><code>ilim</code></td><td><code>None</code></td><td>limits for the imputed values (a two-element vector). If unspecified, no limits are used.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, passed on to the model refits (for example level).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The trim and fill method is a nonparametric (rank-based) data augmentation technique proposed by Duval and Tweedie (2000a, 2000b; see also Duval, 2005). The method can be used to estimate the number of studies missing from a meta-analysis due to suppression of the most extreme results on one side of the funnel plot. The method then augments the observed data so that the funnel plot is more symmetric and recomputes the pooled estimate based on the complete data. The trim and fill method can only be used in the context of an equal- or a random-effects model (i.e., in models without moderators). The method should not be regarded as a way of yielding a more &#x27;valid&#x27; estimate of the pooled effect, but as a way of examining the sensitivity of the results to one particular selection mechanism (i.e., one particular form of publication bias).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.uni.trimfill&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)</code>. The object is a list containing the same components as objects created by <code>rma.uni</code>, except that the data are augmented by the trim and fill method. The following components are also added:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>k0</code></td><td><code>k0</code></td><td>estimated number of missing studies.</td></tr><tr><td><code>side</code></td><td><code>side</code></td><td>either &quot;left&quot; or &quot;right&quot;, indicating on which side of the funnel plot the missing studies (if any) were imputed.</td></tr><tr><td><code>se_k0</code></td><td><code>se.k0</code></td><td>standard error of k0.</td></tr><tr><td><code>p_k0</code></td><td><code>p.k0</code></td><td>p-value for the test of $H_0$: no missing studies on the chosen side (only when estimator=&quot;R0&quot;; NaN otherwise).</td></tr><tr><td><code>yi</code></td><td><code>yi</code></td><td>the observed effect size estimates plus the imputed values (if there are any).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>the corresponding sampling variances</td></tr><tr><td><code>fill</code></td><td><code>fill</code></td><td>a boolean array indicating which of the values in yi are the observed (False) and the imputed (True) data.</td></tr></tbody></table><p>The results of the fitted model after the data augmentation are printed with the <code>print</code> function. Calling <code>funnel</code> on the object provides a funnel plot of the observed and imputed data.</p>
```

## Note

```{raw} html
<p>Three different estimators for the number of missing studies were proposed by Duval and Tweedie (2000a, 2000b). Based on these articles and Duval (2005), &quot;R0&quot; and &quot;L0&quot; are recommended. An advantage of estimator &quot;R0&quot; is that it provides a test of the null hypothesis that the number of missing studies (on the chosen side) is zero.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the ilim argument to enforce those limits when imputing values (i.e., imputed values cannot exceed those limits then).</p><p>The model used during the trim and fill procedure is the same as used by the original model object. Hence, if an equal-effects model is passed to the function, then an equal-effects model is also used during the trim and fill procedure and the results provided are also based on an equal-effects model. This would be an &#x27;equal-equal&#x27; approach. Similarly, if a random-effects model is passed to the function, then the same model is used as part of the trim and fill procedure and for the final analysis. This would be a &#x27;random-random&#x27; approach. However, one can also easily fit a different model for the final analysis than was used for the trim and fill procedure. See Examples for an illustration of an &#x27;equal-random&#x27; approach.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Duval, S. J., &amp; Tweedie, R. L. (2000a). Trim and fill: A simple funnel-plot-based method of testing and adjusting for publication bias in meta-analysis. Biometrics, 56(2), 455–463. <a href="https://doi.org/10.1111/j.0006-341x.2000.00455.x">https://doi.org/10.1111/j.0006-341x.2000.00455.x</a></li><li>Duval, S. J., &amp; Tweedie, R. L. (2000b). A nonparametric &quot;trim and fill&quot; method of accounting for publication bias in meta-analysis. Journal of the American Statistical Association, 95(449), 89–98. <a href="https://doi.org/10.1080/01621459.2000.10473905">https://doi.org/10.1080/01621459.2000.10473905</a></li><li>Duval, S. J. (2005). The trim and fill method. In H. R. Rothstein, A. J. Sutton, &amp; M. Borenstein (Eds.) Publication bias in meta-analysis: Prevention, assessment, and adjustments (pp. 127–144). Chichester, England: Wiley.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="funnel.html"><code>funnel</code></a>: funnel plot of the effect sizes against their precision</li><li><a href="regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/trimfill.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, trimfill, funnel

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### meta-analysis of the log risk ratios using an equal-effects model
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
print(taf)
funnel(taf, cex=1.2, legend={"show": "cis"})

### estimator "R0" also provides test of H0: no missing studies (on the chosen side)
taf = trimfill(res, estimator="R0")
print(taf)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
taf = trimfill(res)
print(taf)
funnel(taf, cex=1.2, legend={"show": "cis"})

### the examples above are equal-equal and random-random approaches

### illustration of an equal-random approach
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
filled = {"yi": np.asarray(taf.yi, dtype=float), "vi": np.asarray(taf.vi, dtype=float), "fill": np.asarray(taf.fill)}
print(filled)
print(rma("yi", "vi", data=filled))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (86 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 4 (SE = 2.3853)

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  &lt;.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 4 (SE = 3.1623)
Test of H0: no missing studies on the right side:      p-val = 0.0312

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  &lt;.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(taf)</code></p><pre class="out">Estimated number of missing studies on the right side: 1 (SE = 2.4528)

Random-Effects Model (k = 14; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3313 (SE = 0.1701)
tau (square root of estimated tau^2 value):      0.5756
I^2 (total heterogeneity / total variability):   92.14%
H^2 (total variability / sampling variability):  12.72

Test for Heterogeneity:
Q(df = 13) = 154.6750, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.6571  0.1785  -3.6805  0.0002  -1.0070  -0.3072  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(filled)</code></p><pre class="out">{&#x27;yi&#x27;: array([-0.88931133, -1.58538866, -1.34807315, -1.44155119, -0.21754732,
       -0.78611559, -1.62089822,  0.01195233, -0.46941765, -1.3713448 ,
       -0.33935883,  0.4459134 , -0.01731395,  0.78929282,  0.85949921,
        1.00333667,  1.03884624]), &#x27;vi&#x27;: array([0.32558477, 0.19458112, 0.41536797, 0.02001003, 0.05121017,
       0.00690562, 0.22301725, 0.00396158, 0.05643421, 0.07302479,
       0.01241221, 0.53250585, 0.07140466, 0.07302479, 0.02001003,
       0.19458112, 0.22301725]), &#x27;fill&#x27;: array([False, False, False, False, False, False, False, False, False,
       False, False, False, False,  True,  True,  True,  True])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, data=filled))</code></p><pre class="out">Random-Effects Model (k = 17; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7164 (SE = 0.2944)
tau (square root of estimated tau^2 value):      0.8464
I^2 (total heterogeneity / total variability):   96.03%
H^2 (total variability / sampling variability):  25.19

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.3422  0.2223  -1.5392  0.1237  -0.7780  0.0936    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>trimfill (publication-bias and diagnostic-test comparison)</dd>
<dt>R reference cases</dt><dd>103</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>103 of the 103 R cases matched, 0 did not; 10 of the 103 are R errors, which Python also raised with the same text in 10 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;publication-bias and diagnostic tests&quot; (595 of 603 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of trimfill</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 14 per-function groups that replace the group &quot;printed output of the influence and bias results&quot; (47 of 47 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>trimfill (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>364</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>364 of the 364 compared R cases matched, 0 did not; 108 of the 364 are R errors, which Python also raised with the same text in 108; first comparison 345 of 364 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 345 of 364; the rerun of 13 December matched 351 of 364; the rerun of 16 December matched 363 of 364; the rerun of 17 December matched 364 of 364; the post-fix rerun matched 364 of 364. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 130 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). In 128 of the matched cases R&#x27;s result carries names that <code>metafor</code> for Python&#x27;s lacks (counted, not failed). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>trimfill (one non-default value for each of the 7 formal arguments of R&#x27;s trimfill.rma.uni; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>7 of the 7 argument rows matched, 0 did not; previous run 7 of 7 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 7 matched rows of this name, 7 return a result: R&#x27;s own result changes with the argument in 2, it does not in 5 (the row shows only that Python accepts the argument). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64. The comparisons behind this label (biasall_trimfill) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias_trimfill">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.trimfill(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html"><code>trimfill</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/trimfill.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/trimfill.html"><code>trimfill</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/trimfill.html"><code>trimfill</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>trimfill</code>, <code>trimfill.rma.uni</code>.</p>
<p>R help page: <a href="topics/trimfill.html"><code>trimfill</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
