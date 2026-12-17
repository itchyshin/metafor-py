```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `hettest`

```{raw} html
<p class="rd-title sig-summary">Test for Heteroscedastic Heterogeneity</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.hettest(</span><span class="sig-l">    x, vi=None, sei=None, method=&quot;REML&quot;, test=&quot;score&quot;, boot=True, progbar=True,</span><span class="sig-l">    digits=None, control=None, data=None, subset=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L2068-L2313">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/hettest.html"><code>hettest</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Test for heteroscedasticity of the random effects.

The standard random-effects model assumes homoscedastic heterogeneity. This function tests
that assumption by comparing it with a model with study-specific heterogeneity
(tau^2_i), or by goodness-of-fit tests on Pearson residuals. R: ``hettest()``.

Parameters
----------
x : array_like or RmaUni
    Effect size estimates, or a fitted standard random-effects model (fitted with ML or REML).
vi : array_like or None, default None
    Sampling variances. Ignored when ``x`` is a model.
sei : array_like or None, default None
    Standard errors (only one of ``vi`` and ``sei`` is needed).
method : {&quot;REML&quot;, &quot;ML&quot;}, default &quot;REML&quot;
    Estimation method for a vector input; when ``x`` is a model its method is used.
test : str or list of str, default &quot;score&quot;
    Test(s) to run (case insensitive). &quot;lrt&quot;: likelihood ratio test against the saturated
    model; &quot;wald&quot;: Wald-type test of the contrasts among the tau^2_i; &quot;score&quot;: score test
    (needs no fit of the saturated model, and is more stable); &quot;ksn&quot; / &quot;adn&quot;:
    Kolmogorov-Smirnov / Anderson-Darling test that Pearson residuals are standard normal;
    &quot;ksx2&quot; / &quot;adx2&quot;: the same tests for squared residuals against chi-square(1).
boot : bool or int, default True
    Whether to use parametric bootstrapping to obtain the p-value (the chi-square(k - 1)
    reference distribution is not correct). An integer gives the number of bootstrap samples
    (True means 1000). The KS and AD tests always use bootstrapping.
progbar : bool, default True
    Whether to show a progress bar when bootstrapping.
digits : int or None, default None
    Number of decimal places used when printing.
control : dict or None, default None
    Control values for the saturated model: ``tau2i_init`` (starting values),
    ``threshold`` (convergence threshold, default 1e-8) and ``maxiter`` (default 1000).
data : dict or data frame, optional
    Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
subset : array_like or str, optional
    Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
    name of such a column in ``data``. Only used with vector input; ignored with a warning when
    ``x`` is a model (R: ``subset``).
**ddd
    Further arguments, for example ``seed`` (seed of the bootstrap random number
    generator, for reproducibility) and ``mom``. Any other argument is disregarded with a
    warning, as in R.

Returns
-------
BiasResult
    Object with attributes ``statistic`` (test statistic(s)), ``df``, ``pval``, ``method``,
    ``test``, ``boot`` and ``tau2i`` (estimated study-specific heterogeneity values).

Notes
-----
Bootstrapping fits the saturated model to each sample, which can be slow (use
``boot=False`` for a quick look at the statistic, or a smaller number of samples). In rare
cases the algorithm does not converge for some bootstrap samples.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; ht = mf.hettest(res, test=&quot;score&quot;, boot=False)
&gt;&gt;&gt; round(float(ht.statistic[0]), 4), int(ht.df[0])
(3.5945, 9)
&gt;&gt;&gt; round(float(ht.pval[0]), 4)  # chi-square(k - 1) p-value, only approximate
0.936

See Also
--------
rma, residuals</pre></details><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="residuals.html"><code>residuals</code></a>: raw, Pearson or Cholesky residuals</li><li><a href="render_hettest.html"><code>render_hettest</code></a>: the printed text of a heteroscedasticity test</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;hettest&quot; (attributes can also be read with result[&quot;name&quot;]). The results are formatted with render_hettest.</p></div>
```

## Description

```{raw} html
<p>Function to test if the heterogeneity in the true effects is heteroscedastic.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

hettest(
    x, vi=None, sei=None, method="REML", test="score", boot=True, progbar=True,
    digits=None, control=None, data=None, subset=None, **ddd
)
# S3 method for class 'hettest'
render_hettest(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a list or numpy array with the effect size estimates or a fitted rma model.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>list or numpy array with the corresponding sampling variances. Ignored if x is a model object.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>list or numpy array with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: Selecting a subset of studies is not available in Python yet; subset the vectors before calling the function.</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: A data argument is not available in Python yet; pass the vectors themselves.</span></td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;REML&quot;</code></td><td>character string to specify whether the test should be based on maximum likelihood (&quot;ML&quot;) or restricted maximum likelihood (&quot;REML&quot;) estimation. The default is &quot;REML&quot;. Ignored if x is a model object.</td></tr><tr data-args="test" data-r="test"><td><code>test</code></td><td><code>test</code></td><td><code>&quot;score&quot;</code></td><td>character string (case insensitive) to specify which test to run. See &#x27;Details&#x27;.<br><span class="small">Python: Several tests can be requested at once by giving a list of strings.</span></td></tr><tr data-args="boot" data-r="boot"><td><code>boot</code></td><td><code>boot</code></td><td><code>True</code></td><td>logical to specify whether bootstrapping should be used (the default is True). Can also be a number to specify the number of bootstrap samples to take.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>True</code></td><td>logical to specify whether a progress bar should be shown when using bootstrapping (the default is True).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>optional dict of control values. See &#x27;Note&#x27;.<br><span class="small">Python: Use the names tau2i_init, threshold and maxiter (R&#x27;s tau2i.init is also accepted).</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, for example seed (seed of the bootstrap random number generator, for reproducibility) and mom.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The standard random-effects model (that can be fitted with the rma_uni function) assumes that the heterogeneity in the true effects is homoscedastic. This function can be used to test this assumption.</p><p>Via argument x, one can either pass a list or numpy array with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or a fitted rma model. When passing a model object to argument x, the model must be a standard random-effects model that was fitted with either maximum likelihood (ML) or restricted maximum likelihood (REML) estimation.</p><p>When x is a vector with the effect size estimates, then argument method can be used to select whether the test should be based on ML or REML estimation. The latter is the default. On the other hand, if x is a model object, then the estimation method that was used for fitting the model determines on which estimation method the test is based.</p><p>The test to run is determined by the test argument and can either be: test=&quot;lrt&quot; for a likelihood ratio test, test=&quot;wald&quot; for a Wald-type test, test=&quot;score&quot; for a score test.</p><p>The likelihood ratio test compares the fit of the standard random-effects model with a saturated random-effects model where each study has a study-specific $\tau^2_i$ value. The Wald-type test directly tests all $k-1$ contrasts between the estimated $\tau^2_i$ values. Finally, the score test evaluates whether allowing study-specific $\tau^2_i$ values would improve model fit based on the score vector and the information matrix evaluated under the standard random-effects model, without requiring estimation of the saturated model. This tends to make this test more stable, yielding better control of the Type I error rate, and therefore is the default option.</p><p>However, the assumed null distribution for all of these tests (a chi-square distribution with $k-1$ degrees of freedom) is not correct. Therefore, when boot=True (the default), the function uses parametric bootstrapping to obtain a p-value for a given test. By default, 1000 bootstrap samples are taken, but one can also specify the number of samples to take via the boot argument. When progbar=True, a progress bar is shown to indicate the progress of the bootstrapping.</p><p>One can also use the function to carry out several goodness-of-fit tests based on the Pearson residuals obtained from the standard random-effects model (see also residuals, which can compute such residuals). If the assumptions underlying the model are correct (including the assumption that the heterogeneity is homoscedastic), then the Pearson residuals are asymptotically standard normal. Accordingly, one can use the Kolmogorov-Smirnov (KS) test or the Anderson-Darling (AD) test to test if this assumption holds. Alternatively, one can use these tests to test if the squared Pearson residuals are chi-square distributed with one degree of freedom. Therefore, additional options for the test argument are: test=&quot;ksn&quot; to test if the Pearson residuals are standard normal using the KS test, test=&quot;ksx2&quot; to test if the squared Pearson residuals are chi-squared distributed with one degree of freedom using the KS test, test=&quot;adn&quot; to test if the Pearson residuals are standard normal using the AD test, test=&quot;adx2&quot; to test if the squared Pearson residuals are chi-squared distributed with one degree of freedom using the AD test.</p><p>In the present context, we cannot rely on known properties of these tests to obtain the corresponding p-values. Therefore, bootstrapping is always used for these tests to examine how extreme the observed statistics of the KS and AD tests are under their corresponding bootstrap distributions.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;hettest&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>statistic</code></td><td><code>statistic</code></td><td>the test statistic (one per requested test).</td></tr><tr><td><code>df</code></td><td><code>df</code></td><td>the degrees of freedom.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the p-value.</td></tr><tr><td><code>tau2i</code></td><td><code>tau2i</code></td><td>the estimated $\tau^2_i$ values from the saturated random-effects model.</td></tr><tr><td><code>se_tau2i</code></td><td><code>se.tau2i</code></td><td>the corresponding standard errors (only when running a Wald-type test).</td></tr><tr><td><code>statistic_boot</code></td><td><code>statistic.boot</code></td><td>the bootstrap values of the test statistic (only when bootstrapping).</td></tr><tr><td><code>method, test, boot, iter</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>The saturated random-effects model is fitted with an iterative algorithm, alternating between the computation of the $\tau^2_i$ estimates and the estimate of $\mu$. By default, the initial $\tau^2_i$ values are set equal to the $\tau^2$ estimate from the standard random-effects model. This process continues for a maximum of 1000 iterations until the change in all of the estimated $\tau^2_i$ values is smaller than $10^{-8}$ from one iteration to the next. The starting $\tau^2_i$ values, threshold, and maximum number of iterations can be adjusted via the control argument by setting control={&quot;tau2i_init&quot;: values, &quot;threshold&quot;: value, &quot;maxiter&quot;: value}.</p><p>When bootstrapping, the iterative algorithm must be run for each bootstrap sample. In rare cases, the algorithm may not converge. The output shows for how many bootstrap samples the calculations could be completed (this should usually be &#x27;1000 / 1000&#x27;).</p><p>The print method arguments of R&#x27;s print.hettest (x, digits=x$digits, ...) correspond to render_hettest(x, digits=None).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/hettest.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")
### fit a standard random-effects model
res = rma("yi", "vi", data=dat)
print(res)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### test for heteroscedastic heterogeneity
np.random.seed(1234)  # R: set.seed(1234)
print(hettest(res))
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (27 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 48; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(hettest(res))</code></p><pre class="out">Test for Heteroscedastic Heterogeneity

Estimation method: Restricted maximum likelihood
Test type:         Score test
Bootstrapping:     Yes (1000/1000 iterations)

X^2(df = 47) = 73.2355, p = 0.0650</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 2 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>hettest (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>195</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>193 of the 195 compared R cases matched, 2 did not; 63 of the 195 are R errors, which Python also raised with the same text in 63; first comparison 190 of 195 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 1 case(s) (uk2_REML/hettest/boot=False): hettest on the two-study model uk2_REML with boot = FALSE: R returns a statistic of about 1e-15 and p = 0.99999997 (printed X^2(df = 1) = 0.0000, p = 1.0000); the package returns a missing value for both. The record&#x27;s own class text states the direction the wrong way round. The cause is not settled; see the hold note on the page of hettest; 1 case(s) (uk2_REML/hettest/boot=False,test=wald): implementation bug: hettest with k = 2: R returns NA, <code>metafor</code> for Python a number</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 190 of 195; the rerun of 13 December matched 193 of 195; the post-fix rerun matched 193 of 195. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 5 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). State of the package at run time: the counts given here are from the rerun of 16 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local git commit fad9e4f4 (not a released version; its source differs from that of local commit d85341f4 only in the print path of vif for rma.ls fits); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local git commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. </p>
<dl class="ev">
<dt>Group</dt><dd>hettest (publication-bias and diagnostic-test comparison)</dd>
<dt>R reference cases</dt><dd>52</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>52 of the 52 R cases matched, 0 did not; 5 of the 52 are R errors, which Python also raised with the same text in 5; largest relative gap among passing value cases 3.4e-11 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;publication-bias and diagnostic tests&quot; (595 of 603 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of hettest</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 14 per-function groups that replace the group &quot;printed output of the influence and bias results&quot; (47 of 47 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="uk2_REML/hettest/boot=False"><code>uk2_REML/hettest/boot=False</code> (group "hettest (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/l1/l1-evidence-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, live R; for the R1 and R3 cases 20 seeds of a random relative 1e-12 change of every non-integer input, run 16 Dec 2026 against this package at its local commit cb36cd69; seed 0 reproduces the stored R result in every case). Note: Measured against this package&#x27;s local commit (16 December 2026): this package returns NA where R returns a number at 2 elements (statistic and pval). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces R&#x27;s stored result), R&#x27;s own result turns NA in 12 of the 20 seeds and is a number in 8; R&#x27;s NA or number status is this package&#x27;s in 12 of the 20 seeds. R1 covers a result of R that turns NA under this change; the numeric move-to-gap rule is not defined at a position where one side is NA. By the owner&#x27;s ruling of 16 December 2026 the hold on hettest is released and these two k = 2 REML cases are set aside under R1.</li><li class="setaside-case" data-rule="R1" data-case="uk2_REML/hettest/boot=False,test=wald"><code>uk2_REML/hettest/boot=False,test=wald</code> (group "hettest (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/l1/l1-evidence-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, live R; for the R1 and R3 cases 20 seeds of a random relative 1e-12 change of every non-integer input, run 16 Dec 2026 against this package at its local commit cb36cd69; seed 0 reproduces the stored R result in every case). Note: Measured against this package&#x27;s local commit (16 December 2026): this package returns a number where R returns NA at 2 elements (statistic and pval). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces R&#x27;s stored result), R&#x27;s own result turns NA in 10 of the 20 seeds and is a number in 10; R&#x27;s NA or number status is this package&#x27;s in 10 of the 20 seeds. Where R and this package both return numbers they agree within the record&#x27;s tolerance. R1 covers a result of R that turns NA under this change; the numeric move-to-gap rule is not defined at a position where one side is NA. By the owner&#x27;s ruling of 16 December 2026 the hold on hettest is released and these two k = 2 REML cases are set aside under R1.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#biasall_hettest">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.hettest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/hettest.html"><code>hettest</code></a> (<a href="https://wviechtb.github.io/metafor/reference/hettest.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/hettest.html"><code>hettest</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/hettest.html"><code>hettest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/hettest.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>hettest</code>.</p>
<p>R help page: <a href="topics/hettest.html"><code>hettest</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
