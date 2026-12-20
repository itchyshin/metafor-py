```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `update`

```{raw} html
<p class="rd-title sig-summary">Model Updating for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.update(object, formula_=None, evaluate=True, **extras)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L303-L308">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html"><code>update.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: update(object, formula., ..., evaluate = TRUE): refit a model with changed arguments.

Fits made with ``rma``, ``rma_uni``, ``rma_mv``, ``rma_glmm``, ``rma_mh`` and ``rma_peto`` record their call,
so ``update(res, mods=&quot;~ . + x2&quot;)`` works on them directly.</pre></details><h4 class="py-notes-h">Note</h4><p>Based on R&#x27;s update.default, with changes made by Wolfgang Viechtbauer so that the formula updating works with the (somewhat non-standard) interface of the rma.uni, rma.glmm, and rma.mv functions.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>R stores the call in every fitted object.</li><li>In Python the call is stored when the model is fitted through fit_call(fn, *args, **kwargs), for example res = fit_call(rma, &quot;yi&quot;, &quot;vi&quot;, data=dat); update_rma() raises an error for an object without a stored call.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>If evaluate=True, the refitted model (with its updated call stored); otherwise the updated call, an RmaCall object that can be called to fit the model.</p></div>
```

## Description

```{raw} html
<p>Function to update and (by default) refit &quot;rma&quot; models. It does this by extracting the call stored in the object, updating the call, and (by default) evaluating that call.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
update_rma(x, formula_=None, evaluate=True, **extras)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>An object of class &quot;rma&quot;.<br><span class="small">Python: A fitted model created through fit_call(), so that its call is stored.</span></td></tr><tr data-args="formula_" data-r="formula."><td><code>formula_</code></td><td><code>formula.</code></td><td><code>None</code></td><td>Changes to the formula. See &#x27;Details&#x27;.<br><span class="small">Python: A formula string such as &quot;~ ablat + year&quot; or &quot;~ . - year&quot;; ignored for rma_mh and rma_peto fits, as in R.</span></td></tr><tr data-args="extras" data-r="..."><td><code>**extras</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Additional arguments to the call, or arguments with changed values.<br><span class="small">Python: Any keyword argument of the fitting function, for example method=&quot;ML&quot; or mods=&quot;~ ablat&quot;.</span></td></tr><tr data-args="evaluate" data-r="evaluate"><td><code>evaluate</code></td><td><code>evaluate</code></td><td><code>True</code></td><td>Logical to specify whether to evaluate the new call or just return the call.</td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of update</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="update_rma.html"><code>update_rma</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>fn</code><br><em>not an argument of update</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="fit_call.html"><code>fit_call</code></a> (<code>fn</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>For models fitted with rma_uni, rma_glmm, and rma_mv, the formula argument can be used to update the set of moderators included in the model (see the example script).</p>
```

## Value

```{raw} html
<p>If <code>evaluate=TRUE</code> the fitted object, otherwise the updated call.</p>
```

## Author

```{raw} html
<p>Based on <code>update.default</code>, with changes made by Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>) so that the formula updating works with the (somewhat non-standard) interface of the <code>rma.uni</code>, <code>rma.glmm</code>, and <code>rma.mv</code> functions.</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="fit_call.html"><code>fit_call</code></a>: fit a model and keep the call, so that it can be refitted later</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/update.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rma_glmm
from metafor import fit_call, update_rma

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### fit random-effects model (method="REML" is default); fit_call() registers the call for update_rma()
res = fit_call(rma, "yi", "vi", data=dat, digits=3)
print(res)

### fit mixed-effects model with two moderators (absolute latitude and publication year)
res = update_rma(res, "~ ablat + year")   # Python: R update() is update_rma()
print(res)

### remove 'year' moderator
res = update_rma(res, "~ . - year")
print(res)

### fit model with ML estimation
print(update_rma(res, method="ML"))

### example with rma.glmm()
res = fit_call(rma_glmm, measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, digits=3)
res = update_rma(res, mods="~ ablat")
print(res)

### fit conditional model with approximate likelihood
print(update_rma(res, model="CM.AL"))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (141 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.313 (SE = 0.166)
tau (square root of estimated tau^2 value):      0.560
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.233, p-val &lt; .001

Model Results:

estimate     se    zval   pval   ci.lb   ci.ub      
  -0.715  0.180  -3.974  &lt;.001  -1.067  -0.362  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.111 (SE = 0.084)
tau (square root of estimated tau^2 value):             0.333
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.325, p-val = 0.002

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.204, p-val = 0.002

Model Results:

         estimate      se    zval   pval    ci.lb   ci.ub     
intrcpt    -3.546  29.096  -0.122  0.903  -60.572  53.481     
ablat      -0.028   0.010  -2.737  0.006   -0.048  -0.008  ** 
year        0.002   0.015   0.130  0.897   -0.027   0.031     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.076 (SE = 0.059)
tau (square root of estimated tau^2 value):             0.276
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.733, p-val = 0.001

Test of Moderators (coefficient 2):
QM(df = 1) = 16.357, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.251  0.249   1.009  0.313  -0.237   0.740      
ablat      -0.029  0.007  -4.044  &lt;.001  -0.043  -0.015  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(update_rma(res, method=&quot;ML&quot;))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.034 (SE = 0.028)
tau (square root of estimated tau^2 value):             0.185
I^2 (residual heterogeneity / unaccounted variability): 49.33%
H^2 (unaccounted variability / sampling variability):   1.97
R^2 (amount of heterogeneity accounted for):            87.73%

Test for Residual Heterogeneity:
QE(df = 11) = 30.733, p-val = 0.001

Test of Moderators (coefficient 2):
QM(df = 1) = 28.911, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.282  0.187   1.507  0.132  -0.085   0.649      
ablat      -0.030  0.005  -5.377  &lt;.001  -0.040  -0.019  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Unconditional Model with Fixed Study Effects

tau^2 (estimated amount of residual heterogeneity):     0
tau (square root of estimated tau^2 value):             0
I^2 (residual heterogeneity / unaccounted variability): 0.00%
H^2 (unaccounted variability / sampling variability):   1.00

Tests for Residual Heterogeneity:
Wld(df = 11) = 25.095, p-val = 0.009
LRT(df = 11) = 25.014, p-val = 0.009

Test of Moderators (coefficient 2):
QM(df = 1) = 143.181, p-val &lt; .001

Model Results:

         estimate     se     zval   pval   ci.lb   ci.ub      
intrcpt     0.399  0.082    4.851  &lt;.001   0.238   0.560  *** 
ablat      -0.033  0.003  -11.966  &lt;.001  -0.039  -0.028  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(update_rma(res, model=&quot;CM.AL&quot;))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Conditional Model with Approximate Likelihood

tau^2 (estimated amount of residual heterogeneity):     0.032
tau (square root of estimated tau^2 value):             0.179
I^2 (residual heterogeneity / unaccounted variability): 45.97%
H^2 (unaccounted variability / sampling variability):   1.85

Tests for Residual Heterogeneity:
Wld(df = 11) = 29.895, p-val = 0.002
LRT(df = 11) = 30.013, p-val = 0.002

Test of Moderators (coefficient 2):
QM(df = 1) = 31.169, p-val &lt; .001

Model Results:

         estimate     se    zval   pval   ci.lb   ci.ub      
intrcpt     0.293  0.187   1.568  0.117  -0.073   0.659      
ablat      -0.030  0.005  -5.583  &lt;.001  -0.040  -0.019  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 2 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R fault, not copied); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>update (refit by update on rma.uni, rma.mv, rma.ls, rma.mh, rma.peto, rma.glmm; method, mods, formula, random, scale, model, measure, data, subset, escalc-object data; edge data; evaluate = FALSE)</dd>
<dt>R reference cases</dt><dd>433</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>431 of the 433 R cases matched, 2 did not; 8 of the 433 are R errors, which Python also raised with the same text in 8 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; rerun again on 7 December 2026 in the same way: post-fix rerun, not blind; run again on 8 December 2026 after one repair of the comparison script with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-rarray-mv-update-r2-12dec/py-update-simulate-allclasses); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/us); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/us); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/us))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 2 case(s) (glmm/gFS/model_CMEL/q, glmm/gFS/model_CMEL/print): rma_glmm refitted by update: values or printed text differ beyond the kind B tolerance (relative gaps from 1.2e-6 to 4.7e-3 in the estimates, 7.7% in the CM.EL standard error)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes and edge inputs (missing values, k = 1 and 2, zero variance, constant yi, ties); each case is counted for the R function its call exercises. Simulation is compared only with seeded draws (set.seed streams); unseeded draws are not compared. Not covered: rma_glmm beyond one 10-study odds-ratio table (UM.FS, UM.RS, CM.AL, CM.EL; no IRR, moderators only ~x1 or ~x2); rma_mv beyond ~1|slab, ~1|cl and a two-term list (no struct, R or V matrices); selmodel and robust objects; update of fits made through other call styles; plots, anova and predict on updated fits. Names are compared only where the Python result carries names. R was run again with one input moved by 1e-12: no failure is R numerical noise, but that check does not reach rma_glmm, rma_mh or rma_peto (their inputs are counts), and the rma_glmm failures rest on a separate check of R&#x27;s optimisers that is not part of the record. A second check on the first comparison re-counted every figure and re-ran failing cases by hand. The comparison script had six faults of its own, repaired after the first run (597 of 694 matched at first, no case changed from match to failure); one repair extended the rule for names after the results were seen. The first run is kept. Post-fix rerun, not blind: the first comparison gave 597 of 694 (619 after the repair of the comparison script), the rerun of 6 December 672 of 694, and the rerun of 7 December 2026 679 of 694, each of the Python side only against the same stored R results and tolerances, after fixes made knowing which cases failed. No case changed from matched to unmatched. The 7 cases that changed to matched on 7 December are rma_glmm with measure = &#x27;RR&#x27;, which Python now fits, and residuals and rstandard of rma_mv fits, which now read the na.action option when called. On 8 December 2026 the comparison script was repaired after the results were seen (not blind): in one error case of simulate the script gave R an integer vector and Python a decimal one; both now get integers, and 679 of 694 match. The reruns of 7 and 8 December have not been independently checked. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched and none to not matched; the comparison as a whole now matches 686 of its 694 compared cases (679 of 694 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 4 cases changed to matched (uni/args/uniX1/data_datC/print, uni/evalfalse/method, uni/evalfalse/mods, uni/evalfalse/none) and none to not matched; the comparison as a whole now matches 690 of its 694 compared cases (686 of 694 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 690 of its 694 compared cases (690 of 694 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>update.rma (rma_uni fits)</dd>
<dt>R reference cases</dt><dd>15</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>15 of the 15 R cases matched, 0 did not; 2 of the 15 are R errors, which Python also raised with the same text in 2 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 2 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (2 as R fault, not copied); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R2" data-case="glmm/gFS/model_CMEL/q"><code>glmm/gFS/model_CMEL/q</code> (group "update (refit by update on rma.uni, rma.mv, rma.ls, rma.mh, rma.peto, rma.glmm; method, mods, formula, random, scale, model, measure, data, subset, escalc-object data; edge data; evaluate = FALSE)"): <strong>R fault, not copied</strong> (rule R2 of 12 December 2026): R itself errors or misbehaves here (shown with R&#x27;s own error or output and why it is a fault of R), and this package keeps working behaviour instead of copying the fault. Evidence: e2:cmel:glmm/gFS/model_CMEL/q; live R 5.3-4 fits of the data set of the case, run 17 December 2026 (records/setaside-evidence-17dec/update-cmel/e2-update-cmel-R.tsv), and this package at the build (e2-update-cmel-implementation.tsv); guard: for each quantity the package value matches R&#x27;s value under a non-default setting within the record&#x27;s kind B tolerance (1e-8 + 1e-6 relative; for the printed standard error: the same four-digit print), R&#x27;s default value does not and lies outside the range of R&#x27;s four non-default values. Note: R&#x27;s default numerical Hessian for the CM.EL model (numDeriv, r = 16) is noise limited on this likelihood, and R&#x27;s own other settings (hessianCtrl r = 4 and r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;) contradict it; the unmatched values of this case are all values of that Hessian. se: R default 0.3629911, R non-default settings 0.3435453 to 0.3435458, this package 0.3435452 (matches hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;); zval: R default 0.09584219, R non-default settings 0.101267 to 0.1012672, this package 0.1012672 (matches hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;); pval: R default 0.9236459, R non-default settings 0.9193384 to 0.9193385, this package 0.9193383 (matches hessianCtrl r = 4, hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;); ci.lb: R default -0.6766597, R non-default settings -0.6385475 to -0.6385465, this package -0.6385464 (matches hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;); ci.ub: R default 0.7462394, R non-default settings 0.7081263 to 0.7081273, this package 0.7081261 (matches hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;). R2 (R fault, not copied) as read by the owner ruling of 16 December 2026 for the CM.EL model (rule R2 covers a default numerical setting of R whose value R&#x27;s own alternative settings contradict), applied on 17 December 2026 to the update() cases, with evidence rows of live R 5.3-4 for the data set of these cases (records/setaside-evidence-17dec/update-cmel/): this package takes an accurate Hessian for CM.EL (r = 4, the integral taken to 1e-10) instead of copying R&#x27;s default; a Hessian asked for through hessianCtrl or hesspack is computed as R computes it.</li><li class="setaside-case" data-rule="R2" data-case="glmm/gFS/model_CMEL/print"><code>glmm/gFS/model_CMEL/print</code> (group "update (refit by update on rma.uni, rma.mv, rma.ls, rma.mh, rma.peto, rma.glmm; method, mods, formula, random, scale, model, measure, data, subset, escalc-object data; edge data; evaluate = FALSE)"): <strong>R fault, not copied</strong> (rule R2 of 12 December 2026): R itself errors or misbehaves here (shown with R&#x27;s own error or output and why it is a fault of R), and this package keeps working behaviour instead of copying the fault. Evidence: e2:cmel:glmm/gFS/model_CMEL/print; live R 5.3-4 fits of the data set of the case, run 17 December 2026 (records/setaside-evidence-17dec/update-cmel/e2-update-cmel-R.tsv), and this package at the build (e2-update-cmel-implementation.tsv); guard: for each quantity the package value matches R&#x27;s value under a non-default setting within the record&#x27;s kind B tolerance (1e-8 + 1e-6 relative; for the printed standard error: the same four-digit print), R&#x27;s default value does not and lies outside the range of R&#x27;s four non-default values. Note: R&#x27;s default numerical Hessian for the CM.EL model (numDeriv, r = 16) is noise limited on this likelihood, and R&#x27;s own other settings (hessianCtrl r = 4 and r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;) contradict it; the unmatched values of this case are all values of that Hessian. printed standard error of the heterogeneity variance (se.tau2, four digits): R default 0.5328, R non-default settings 0.5237 to 0.5238, this package 0.5237 (the same print as hessianCtrl r = 8, hesspack = &quot;pracma&quot;, hesspack = &quot;calculus&quot;). R2 (R fault, not copied) as read by the owner ruling of 16 December 2026 for the CM.EL model (rule R2 covers a default numerical setting of R whose value R&#x27;s own alternative settings contradict), applied on 17 December 2026 to the update() cases, with evidence rows of live R 5.3-4 for the data set of these cases (records/setaside-evidence-17dec/update-cmel/): this package takes an accurate Hessian for CM.EL (r = 4, the integral taken to 1e-10) instead of copying R&#x27;s default; a Hessian asked for through hessianCtrl or hesspack is computed as R computes it.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (usa_update_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#usa_update_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.update(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html"><code>update.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/update.rma.html"><code>update.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/update.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>update.rma</code>.</p>
<p>R help page: <a href="topics/update.rma.html"><code>update.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
