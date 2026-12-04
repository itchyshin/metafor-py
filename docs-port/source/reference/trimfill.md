```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `trimfill`

```{raw} html
<p class="rd-title sig-summary">Trim and Fill Analysis for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.trimfill(</span><span class="sig-l">    x, side=None, estimator=&quot;L0&quot;, maxiter=100, verbose=False, ilim=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L351-L551">Source on GitHub</a></p></div>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Estimated number of missing studies on the right side: 4 (SE = 2.3853)

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  <.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Estimated number of missing studies on the right side: 4 (SE = 3.1623)
Test of H0: no missing studies on the right side:      p-val = 0.0312

Equal-Effects Model (k = 17)

I^2 (total heterogeneity / total variability):   93.91%
H^2 (total variability / sampling variability):  16.42

Test for Heterogeneity:
Q(df = 16) = 262.7316, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2910  0.0383  -7.6057  <.0001  -0.3660  -0.2160  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Estimated number of missing studies on the right side: 1 (SE = 2.4528)

Random-Effects Model (k = 14; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3313 (SE = 0.1701)
tau (square root of estimated tau^2 value):      0.5756
I^2 (total heterogeneity / total variability):   92.14%
H^2 (total variability / sampling variability):  12.72

Test for Heterogeneity:
Q(df = 13) = 154.6750, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.6571  0.1785  -3.6805  0.0002  -1.0070  -0.3072  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/trimfill.html#examples">the examples of the R help page <code>trimfill</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;publication-bias and diagnostic tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif&quot;, matched: 591 of 603 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases.</p></div>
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
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias">this group on the Verification page</a>.</p>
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
