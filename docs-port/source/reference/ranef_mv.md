```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `ranef_mv`

```{raw} html
<p class="rd-title sig-summary">Best Linear Unbiased Predictions for &#x27;rma.uni&#x27; and &#x27;rma.mv&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.ranef_mv(</span><span class="sig-l">    x, level=None, digits=None, transf=None, targs=None, verbose=False,</span><span class="sig-l">    expand=False, vcov=False, na_action=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_other_rma_mv_extractor_diagnostic_methods.py#L157-L252">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/ranef.html"><code>ranef</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Best linear unbiased predictions of the random effects of an :func:`rma_mv` fit (R: ``ranef.rma.mv``).

Returns a dict keyed like R&#x27;s list (``&quot;study&quot;``, ``&quot;study/esid&quot;``, ``&quot;~outcome | study&quot;``, ...) whose values
hold ``intrcpt``, ``se``, ``pi_lb``, ``pi_ub`` and ``rownames``. With ``vcov=True`` the result is
``ListRma(pred=&lt;that dict&gt;, vcov=&lt;dict of matrices&gt;)``. With ``transf`` the ``se`` column is dropped
(R drops it as well). For ``struct=&quot;GEN&quot;``/``&quot;GDIAG&quot;`` the G term returns R&#x27;s bare matrix of predictions
(``ListRma(pred=..., rownames=..., colnames=...)``) instead of the list.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>For objects of class &quot;rma.uni&quot;, an object of class &quot;list.rma&quot; (ListRma). The object is formatted and printed with the print function; to format the results as a data frame, use as_data_frame_list_rma. For objects of class &quot;rma.mv&quot;, a list of data frames with the same components (a dict keyed by term), one per random-effects term, named like R&#x27;s list (e.g., &quot;study&quot;, &quot;study/esid&quot;, &quot;~outcome | study&quot;); the prediction column is named intrcpt.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Functions to compute best linear unbiased predictions (BLUPs) of the random effects for objects of class &quot;rma.uni&quot; and &quot;rma.mv&quot;. Corresponding standard errors and prediction interval bounds are also provided.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
ranef(x, level=None, digits=None, transf=None, targs=None, **ddd)
# S3 method for class 'rma.mv'
ranef_mv(
    x, level=None, digits=None, transf=None, targs=None, verbose=False,
    expand=False, vcov=False, na_action=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>an object of class &quot;rma.uni&quot; or &quot;rma.mv&quot;.<br><span class="small">Python: Ranef takes an RmaUni object, ranef_mv an RmaMv object.</span></td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the prediction interval level. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: Ranef for rma.uni fits does not take digits yet; the printed result uses the digits of the object.</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the predicted values and interval bounds (e.g., transf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the computations (the default is False).<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of ranef_mv</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Only the explicit arguments listed here are accepted.</span></td></tr><tr data-args="expand" data-r="..."><td><code>expand</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>expand</code>).</strong> rma.mv only: R&#x27;s expand option (read from ...), which expands the predictions for the inner levels of &#x27;~ inner | outer&#x27; terms.</td></tr><tr data-args="vcov" data-r="..."><td><code>vcov</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>vcov</code>).</strong> rma.mv only: R&#x27;s vcov option (read from ...); also return the variance-covariance matrices of the predictions.</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How missing values are handled; stands in for R&#x27;s global option na.action. <span class="small">ranef_mv only.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>For objects of class <code>&quot;rma.uni&quot;</code>, an object of class <code>&quot;list.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pred</code></td><td><code>pred</code></td><td>predicted values.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard errors.</td></tr><tr><td><code>pi_lb</code></td><td><code>pi.lb</code></td><td>lower bound of the prediction intervals.</td></tr><tr><td><code>pi_ub</code></td><td><code>pi.ub</code></td><td>upper bound of the prediction intervals.</td></tr><tr><td><code>slab, transf</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p><p>For objects of class <code>&quot;rma.mv&quot;</code>, a list of data frames with the same components as described above.</p>
```

## Note

```{raw} html
<p>For best linear unbiased predictions that combine the fitted values based on the fixed effects and the estimated contributions of the random effects, see blup.</p><p>For predicted/fitted values that are based only on the fixed effects of the model, see fitted and predict.</p><p>Equal-effects models do not contain random study effects. The BLUPs for these models will therefore be 0.</p><p>When using the transf argument, the transformation is applied to the predicted values and the corresponding interval bounds. The standard errors are then set equal to missing (NaN) and are omitted from the printed output.</p><p>By default, a standard normal distribution is used to construct the prediction intervals. When the model was fitted with test=&quot;t&quot;, test=&quot;knha&quot;, test=&quot;hksj&quot;, or test=&quot;adhoc&quot;, then a t-distribution with k-p degrees of freedom is used.</p><p>To be precise, it should be noted that the function actually computes empirical BLUPs (eBLUPs), since the predicted values are a function of the estimated variance component(s).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Kackar, R. N., &amp; Harville, D. A. (1981). Unbiasedness of two-stage estimation and prediction procedures for mixed linear models. Communications in Statistics, Theory and Methods, 10(13), 1249--1261. <a href="https://doi.org/10.1080/03610928108828108">https://doi.org/10.1080/03610928108828108</a></li><li>Raudenbush, S. W., &amp; Bryk, A. S. (1985). Empirical Bayes meta-analysis. Journal of Educational Statistics, 10(2), 75--98. <a href="https://doi.org/10.3102/10769986010002075">https://doi.org/10.3102/10769986010002075</a></li><li>Robinson, G. K. (1991). That BLUP is a good thing: The estimation of random effects. Statistical Science, 6(1), 15--32. <a href="https://doi.org/10.1214/ss/1177011926">https://doi.org/10.1214/ss/1177011926</a></li><li>Searle, S. R., Casella, G., &amp; McCulloch, C. E. (1992). Variance components. Hoboken, NJ: Wiley.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="fitted.html"><code>fitted</code></a>: fitted values of the studies</li><li><a href="blup.html"><code>blup</code></a>: best linear unbiased predictions of the true effects of the studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/ranef.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, ranef

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
### BLUPs of the random effects
print(ranef(res))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (15 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(ranef(res))</code></p><pre class="out">      pred     se   pi.lb   pi.ub 
1  -0.0857 0.4092 -0.8877  0.7163 
2  -0.5372 0.3638 -1.2501  0.1758 
3  -0.2724 0.4296 -1.1144  0.5696 
4  -0.6834 0.2176 -1.1099 -0.2568 
5   0.4272 0.2606 -0.0835  0.9378 
6  -0.0700 0.1942 -0.4506  0.3105 
7  -0.5294 0.3759 -1.2662  0.2073 
8   0.7174 0.1882  0.3485  1.0863 
9   0.2077 0.2665 -0.3146  0.7300 
10 -0.5326 0.2837 -1.0886  0.0234 
11  0.3609 0.2046 -0.0401  0.7618 
12  0.4298 0.4491 -0.4504  1.3100 
13  0.5678 0.2821  0.0149  1.1207 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/ranef.html#examples">the examples of the R help page <code>ranef</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;ranef on all six model classes and edge inputs&quot;, matched: 213 of 224 recorded R cases and the record lists gaps (see the gap line); for the group &quot;ranef.rma.mv&quot;, matched: 6 of 6 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>ranef on all six model classes and edge inputs</dd>
<dt>R reference cases</dt><dd>224</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>213 of the 224 compared R cases matched, 11 did not; 50 further cases were skipped and are not counted; 41 of the compared cases are R errors, which Python also raised with the same text in 41; of the 11 that did not match, 9 were classed as R numerical noise and 2 as differences of the package (first run on 5 December 2026 on the package as it stood at about 10:48 that morning (after the fixes made up to then, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-resid-influence-allclasses-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>11 case(s) did not match. 7 case(s) (uzy_DL/ranef/default/print, uzy_REML/ranef/default/print, mv_nest_REML/ranef/default/print and 4 more of the same kind): printed text where R&#x27;s own text (the sign of -0.0000, or a late digit of an iterative fit) changes when one input moves by 1e-12, so it is classed as R numerical noise; printed text is never set aside; 2 case(s) (ls16_c/ranef/default, ls3_a/ranef/default): weakly identified rma_ls scale model: R&#x27;s own value moves under a change of 1e-12 in one input by at least as much as the gap to Python, so it is classed as R numerical noise; 1 case(s) (ls16_ML/ranef/default): rma_ls fit by maximum likelihood with a flat likelihood: alpha is -27.58 in R and -23.33 in Python; R&#x27;s own value moves by 3.1 under a change of 1e-12 in one input and the gap is 4.2, so it is not shown to be noise and is counted as a difference of the package; 1 case(s) (mv_nest_m1_ML/ranef/default/print): printed late digit of an iterative rma_mv fit (0.07704831 in R, 0.07704830 in Python; -0.004224186 and -0.004224185); R&#x27;s own text does not change under a change of 1e-12 in one input, so it is counted as a difference of the package</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1, 2 and 3, ties, zero variance, zero cells); each case is counted for the R function its call exercises, and the names ending in _mv are exercised through the generic. Closed-form fits are held to the kind A tolerance and iterative or optimiser fits to kind B, fixed per model before the run. The whole comparison compared 2340 cases, 2308 matched and 32 did not. Of the 32: 10 are numbers of weakly identified rma_ls scale models and 17 are printed text, all 27 classed as R numerical noise because R&#x27;s own value or text moves under a change of 1e-12 in one input; the other 5 are classed as differences of the package (one rma_ls fit on a flat likelihood, and printed digits). 382 further cases were skipped and are not counted (models whose R fit stops, and print calls that stop in R). A second check on the first comparison re-counted every figure and re-ran failing cases by hand; it noted that 502 matches had R names or labels that the Python result lacked (names are compared only where the Python result carries names) and that the noise class rests on one change of 1e-12 in the first input value. The comparison script had one fault of its own, repaired after the first run (1734 of 2340 matched at first); the first run is kept. The set-up fits of the models (124 cases, 3 not matched, all rma_ls fits on flat likelihoods) belong to no exported name and are not counted here. Post-fix rerun, 6 December 2026: the first comparison gave 1734 of 2340 (1739 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 2308 of 2340, and no case changed from matched to unmatched. 413 of the matches are cases where R stops with an error and <code>metafor</code> for Python stops with the same message (259 in the first comparison); 562 matches have R names or labels that the Python result lacks. </p>
<dl class="ev">
<dt>Group</dt><dd>ranef.rma.mv</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 1 of the 6 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 546 of 549. So 546 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 6 cases of cooks_distance_mv are read again: 546 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ri_ranef_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.ranef_mv(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/ranef.html"><code>ranef</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/ranef.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/ranef.html"><code>ranef</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/ranef.html"><code>ranef</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/ranef.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>ranef.rma.mv</code>.</p>
<p>R help page: <a href="topics/ranef.html"><code>ranef</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>ranef</code> under Inference Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
