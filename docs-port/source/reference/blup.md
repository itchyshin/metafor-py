```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `blup`

```{raw} html
<p class="rd-title sig-summary">Best Linear Unbiased Predictions for RmaUni Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.blup(</span><span class="sig-l">    x, level=None, digits=None, transf=None, targs=None, na_action=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L583-L595">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/blup.html"><code>blup</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: blup.rma.uni().  ``na_action`` plays R&#x27;s ``options(na.action)``; by default the value set with
set_na_action() at the time of the call.  ``digits`` sets the decimal places of the printed result (stored in the
result as in R; by default those of the model).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class ListRma (R class &quot;list.rma&quot;), printed with print(); as_data_frame_list_rma() turns it into a table.</p></div>
```

## Description

```{raw} html
<p>Function to compute the best linear unbiased predictions (BLUPs) of the study-specific true effects for fitted rma_uni() models. Corresponding standard errors and prediction interval bounds are also provided.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

blup(
    x, level=None, digits=None, transf=None, targs=None, na_action=None, **ddd
)
# S3 method for class 'rma.uni'
blup(
    x, level=None, digits=None, transf=None, targs=None, na_action=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of class RmaUni.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the prediction interval level (values below 1 are taken as proportions, e.g. 0.95). If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: Not available in Python yet; give digits when printing the result instead.</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the predicted values and interval bounds (e.g., transf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> What to do with studies that have missing values. &quot;na.omit&quot; leaves them out of the fit; &quot;na.exclude&quot; also leaves them out of the fit but keeps a row for them, filled with missing values, in results that have one row per study; &quot;na.pass&quot; passes them on; &quot;na.fail&quot; stops with an error. Where the default is None, the setting that the model was fitted with is used. R has no such argument: it reads the setting from its na.action option.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>An object of class <code>&quot;list.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pred</code></td><td><code>pred</code></td><td>predicted values.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard errors.</td></tr><tr><td><code>pi_lb</code></td><td><code>pi.lb</code></td><td>lower bound of the prediction intervals.</td></tr><tr><td><code>pi_ub</code></td><td><code>pi.ub</code></td><td>upper bound of the prediction intervals.</td></tr><tr><td><code>slab</code></td><td><code>...</code></td><td>some additional elements/values (study labels).</td></tr></tbody></table><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>The standard random effects model assumes $y_i | \theta_i \sim N(\theta_i, v_i)$ and $\theta_i \sim N(\mu, \tau^2)$. So $\theta_i$ denotes the true effect in the ith study and $y_i$ the corresponding observed effect. While $y_i$ is an estimate of $\theta_i$, we can use information from the random-effects model to obtain better estimates of the $\theta_i$ values. These are the so-called best linear unbiased predictions (BLUPs) of the study-specific true effects, also sometimes called shrunken estimates, as they represent a compromise between the observed effect in the ith study (i.e., $y_i$) and the estimated average effect obtained from the random-effects model (i.e., $\hat{\mu}$). They can also be regarded as &#x27;empirical Bayes&#x27; estimates under certain assumptions.</p><p>To be precise, it should be noted that the function actually computes empirical BLUPs (eBLUPs), since the predicted values are a function of the estimated value of $\tau^2$.</p><p>By default, a standard normal distribution is used to construct corresponding prediction intervals. When the model was fitted with test=&quot;t&quot;, test=&quot;knha&quot;, test=&quot;hksj&quot;, or test=&quot;adhoc&quot;, then a t-distribution with $k-p$ degrees of freedom is used.</p><p>Equal-effects models do not contain random study effects. The BLUPs for these models will therefore be equal to the fitted values, that is, those obtained with fitted and predict.</p><p>When using the transf argument, the transformation is applied to the predicted values and the corresponding interval bounds. The standard errors are then set equal to nan and are omitted from the printed output.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Kackar, R. N., &amp; Harville, D. A. (1981). Unbiasedness of two-stage estimation and prediction procedures for mixed linear models. Communications in Statistics, Theory and Methods, 10(13), 1249-1261. <a href="https://doi.org/10.1080/03610928108828108">https://doi.org/10.1080/03610928108828108</a></li><li>Raudenbush, S. W., &amp; Bryk, A. S. (1985). Empirical Bayes meta-analysis. Journal of Educational Statistics, 10(2), 75-98. <a href="https://doi.org/10.3102/10769986010002075">https://doi.org/10.3102/10769986010002075</a></li><li>Robinson, G. K. (1991). That BLUP is a good thing: The estimation of random effects. Statistical Science, 6(1), 15-32. <a href="https://doi.org/10.1214/ss/1177011926">https://doi.org/10.1214/ss/1177011926</a></li><li>van Aert, R. C. M., Schmid, C. H., Svensson, D., &amp; Jackson, D. (2021). Study specific prediction intervals for random-effects meta-analysis: A tutorial. Research Synthesis Methods, 12(4), 429-447. <a href="https://doi.org/10.1002/jrsm.1490">https://doi.org/10.1002/jrsm.1490</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="fitted.html"><code>fitted</code></a>: fitted values of the studies</li><li><a href="ranef.html"><code>ranef</code></a>: predictions of the random effects alone</li><li><a href="rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/blup.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{raw} html
<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R's example: <code>plot()</code>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, blup

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)

### BLUPs of the true risk ratios for each study
print(blup(res, transf=np.exp))

### illustrate shrinkage of BLUPs towards the (estimated) population average
res = rma("yi", "vi", data=dat)
blups = np.asarray(blup(res)["pred"], float)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (15 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(blup(res, transf=np.exp))</code></p><pre class="out">     pred  pi.lb  pi.ub 
1  0.4492 0.2012 1.0032 
2  0.2860 0.1431 0.5716 
3  0.3727 0.1590 0.8740 
4  0.2471 0.1887 0.3236 
5  0.7502 0.4958 1.1352 
6  0.4563 0.3883 0.5362 
7  0.2882 0.1400 0.5936 
8  1.0029 0.8871 1.1338 
9  0.6024 0.3911 0.9279 
10 0.2873 0.1775 0.4651 
11 0.7021 0.5665 0.8702 
12 0.7522 0.3064 1.8469 
13 0.8635 0.5359 1.3915 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/blup.html#examples">the examples of the R help page <code>blup</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;blup on all six model classes and edge inputs&quot;, matched: 214 of 216 recorded R cases and the record lists gaps (see the gap line); for the group &quot;blup() on rma_uni and rma_ls fits (methods comparison)&quot;, matched: 64 of 64 recorded R cases; for the group &quot;blup() on rma_mv fits (methods comparison)&quot;, matched: 8 of 8 recorded R cases; for the group &quot;blup() on rma_glmm fits (methods comparison)&quot;, matched: 6 of 6 recorded R cases; for the group &quot;blup() on rma_uni fits (fits comparison)&quot;, matched: 3 of 3 recorded R cases; for the group &quot;blup() on rma_ls fits (fits comparison)&quot;, matched: 1 of 1 recorded R cases; for the group &quot;blup() on rma_mv fits (fits comparison)&quot;, matched: 2 of 2 recorded R cases; for the group &quot;blup() on rma_glmm fits (fits comparison)&quot;, matched: 2 of 2 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>blup on all six model classes and edge inputs</dd>
<dt>R reference cases</dt><dd>216</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>214 of the 216 compared R cases matched, 2 did not; 64 further cases were skipped and are not counted; 56 of the compared cases are R errors, which Python also raised with the same text in 56; of the 2 that did not match, 2 were classed as R numerical noise and 0 as differences of the package (first run on 5 December 2026 on the package as it stood at about 10:48 that morning (after the fixes made up to then, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-resid-influence-allclasses-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 1 case(s) (ueqv_FE/blup/default/print): printed text where R&#x27;s own text (the sign of -0.0000, or a late digit of an iterative fit) changes when one input moves by 1e-12, so it is classed as R numerical noise; printed text is never set aside; 1 case(s) (ls16_c/blup/default): weakly identified rma_ls scale model: R&#x27;s own value moves under a change of 1e-12 in one input by at least as much as the gap to Python, so it is classed as R numerical noise</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1, 2 and 3, ties, zero variance, zero cells); each case is counted for the R function its call exercises. Closed-form fits are held to the kind A tolerance and iterative or optimiser fits to kind B, fixed per model before the run. The whole comparison compared 2340 cases, 2308 matched and 32 did not. Of the 32: 10 are numbers of weakly identified rma_ls scale models and 17 are printed text, all 27 classed as R numerical noise because R&#x27;s own value or text moves under a change of 1e-12 in one input; the other 5 are classed as differences of the package (one rma_ls fit on a flat likelihood, and printed digits). 382 further cases were skipped and are not counted (models whose R fit stops, and print calls that stop in R). A second check on the first comparison re-counted every figure and re-ran failing cases by hand; it noted that 502 matches had R names or labels that the Python result lacked (names are compared only where the Python result carries names) and that the noise class rests on one change of 1e-12 in the first input value. The comparison script had one fault of its own, repaired after the first run (1734 of 2340 matched at first); the first run is kept. The set-up fits of the models (124 cases, 3 not matched, all rma_ls fits on flat likelihoods) belong to no exported name and are not counted here. Post-fix rerun, 6 December 2026: the first comparison gave 1734 of 2340 (1739 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 2308 of 2340, and no case changed from matched to unmatched. 413 of the matches are cases where R stops with an error and <code>metafor</code> for Python stops with the same message (259 in the first comparison); 562 matches have R names or labels that the Python result lacks. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_uni and rma_ls fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>64</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>64 of the 64 R cases matched, 0 did not; 4 of the 64 are R errors, which Python also raised with the same text in 4; largest relative gap among passing value cases 9.9e-09 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1140 of 1144 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_mv fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>8 of the 8 R cases matched, 0 did not; 8 of the 8 are R errors, which Python also raised with the same text in 8 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_mv fits and methods&quot; (227 of 229 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_glmm fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 6 of the 6 are R errors, which Python also raised with the same text in 6 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)&quot; (135 of 136 cases in all): each case is counted for the function its R call ends in. Not covered: UM.RS, CM with moderators, control options. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (172 of 175 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_ls fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>1</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1 of the 1 R cases matched, 0 did not; 0 of the 1 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;result methods of rma_ls fits&quot; (10 of 15 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_mv fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 2 of the 2 are R errors, which Python also raised with the same text in 2 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 12 per-function groups that replace the group &quot;result methods of rma_mv fits&quot; (42 of 44 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>blup() on rma_glmm fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 2 of the 2 are R errors, which Python also raised with the same text in 2 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;result methods of rma_glmm fits&quot; (16 of 16 cases in all): each case is counted for the function its R call ends in. 2 of the 2 cases are R errors (R itself stops), so 0 compare computed values. </p>
<div class="noise-note" id="noise-note"><p><strong>Differs from R only within R's own run-to-run noise.</strong> rma.ls with weak identification: case ls16_c/blup, R moves by 1.08e-6 under the 1e-12 jitter against a gap of 8.76e-7 (R moves more than the gap).</p><p class="small">Record: the written evidence note of 9 December 2026 (&quot;Evidence for the cannot-be-made-Measured names&quot;), Python table, blup row; R script and output no. from the classification file of the influence runs in the project&#x27;s evidence folder for that day. This note is evidence only: it does not change the label above, and the name is still counted as Partly matches R.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ri_blup_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.blup(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/blup.html"><code>blup</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/blup.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/blup.html"><code>blup</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/blup.html"><code>blup</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/blup.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>blup</code>, <code>blup.rma.uni</code>.</p>
<p>R help page: <a href="topics/blup.html"><code>blup</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
