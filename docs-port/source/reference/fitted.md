```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fitted`

```{raw} html
<p class="rd-title sig-summary">Fitted Values for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fitted(x, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L2239-L2247">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html"><code>fitted.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: fitted.rma() (rma.ls: dict(location, scale)).  ``na_action`` plays R&#x27;s ``options(na.action)``; by
default the value of ``get_na_action()`` when fitted() is called.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A numpy array with the fitted values (studies with missing values are left out). For location-scale models, a dict with entries &quot;location&quot; and &quot;scale&quot;.</p></div>
```

## Description

```{raw} html
<p>Function to compute the fitted values for fitted rma models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
fitted(x, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (ignored).</td></tr></tbody></table>
```

## Value

```{raw} html
<p>A vector with the fitted values.</p>
```

## Note

```{raw} html
<p>The predict function also provides standard errors and confidence intervals for the fitted values. Best linear unbiased predictions (BLUPs) that combine the fitted values based on the fixed effects and the estimated contributions of the random effects can be obtained with blup (only for rma_uni fits).</p><p>For models not involving moderators, the fitted values are all identical to the estimated value of the model intercept.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="blup.html"><code>blup</code></a>: best linear unbiased predictions of the true effects of the studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/fitted.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### compute the fitted values
print(fitted(res))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python (3 lines)</summary><pre class="out">[-1.06208094 -1.36829741 -0.98316771 -1.230852   -0.14604249 -1.05254316
 -0.31411014 -0.1326896  -0.54773813 -0.98126015 -0.28419131 -0.71389822
 -0.70054533]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html#examples">the examples of the R help page <code>fitted.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;fitted on all six model classes and edge inputs&quot;, matched: 117 of 120 recorded R cases and the record lists gaps (see the gap line); for the group &quot;fitted() on rma_uni and rma_ls fits (methods comparison)&quot;, matched: 33 of 33 recorded R cases; for the group &quot;fitted() on rma_mv fits (methods comparison)&quot;, matched: 8 of 8 recorded R cases; for the group &quot;fitted() on rma_glmm fits (methods comparison)&quot;, matched: 6 of 6 recorded R cases; for the group &quot;fitted() on rma_uni fits (fits comparison)&quot;, matched: 3 of 3 recorded R cases; for the group &quot;fitted() on rma_mv fits (fits comparison)&quot;, matched: 2 of 2 recorded R cases. Some related entries on the Compared with R page have no comparison on record. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>fitted on all six model classes and edge inputs</dd>
<dt>R reference cases</dt><dd>120</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>117 of the 120 compared R cases matched, 3 did not; 4 further cases were skipped and are not counted; 0 of the compared cases are R errors, which Python also raised with the same text in 0; of the 3 that did not match, 2 were classed as R numerical noise and 1 as differences of the package (first run on 5 December 2026 on the package as it stood at about 10:48 that morning (after the fixes made up to then, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-resid-influence-allclasses-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>3 case(s) did not match. 2 case(s) (ls16_c/fitted/default, ls3_a/fitted/default): weakly identified rma_ls scale model: R&#x27;s own value moves under a change of 1e-12 in one input by at least as much as the gap to Python, so it is classed as R numerical noise; 1 case(s) (ls16_ML/fitted/default): rma_ls fit by maximum likelihood with a flat likelihood: alpha is -27.58 in R and -23.33 in Python; R&#x27;s own value moves by 3.1 under a change of 1e-12 in one input and the gap is 4.2, so it is not shown to be noise and is counted as a difference of the package</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1, 2 and 3, ties, zero variance, zero cells); each case is counted for the R function its call exercises. Closed-form fits are held to the kind A tolerance and iterative or optimiser fits to kind B, fixed per model before the run. The whole comparison compared 2340 cases, 2308 matched and 32 did not. Of the 32: 10 are numbers of weakly identified rma_ls scale models and 17 are printed text, all 27 classed as R numerical noise because R&#x27;s own value or text moves under a change of 1e-12 in one input; the other 5 are classed as differences of the package (one rma_ls fit on a flat likelihood, and printed digits). 382 further cases were skipped and are not counted (models whose R fit stops, and print calls that stop in R). A second check on the first comparison re-counted every figure and re-ran failing cases by hand; it noted that 502 matches had R names or labels that the Python result lacked (names are compared only where the Python result carries names) and that the noise class rests on one change of 1e-12 in the first input value. The comparison script had one fault of its own, repaired after the first run (1734 of 2340 matched at first); the first run is kept. The set-up fits of the models (124 cases, 3 not matched, all rma_ls fits on flat likelihoods) belong to no exported name and are not counted here. Post-fix rerun, 6 December 2026: the first comparison gave 1734 of 2340 (1739 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 2308 of 2340, and no case changed from matched to unmatched. 413 of the matches are cases where R stops with an error and <code>metafor</code> for Python stops with the same message (259 in the first comparison); 562 matches have R names or labels that the Python result lacks. </p>
<dl class="ev">
<dt>Group</dt><dd>fitted() on rma_uni and rma_ls fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>33</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>33 of the 33 R cases matched, 0 did not; 0 of the 33 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 3.6e-10 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1140 of 1144 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>fitted() on rma_mv fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>8 of the 8 R cases matched, 0 did not; 0 of the 8 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 5.1e-08 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_mv fits and methods&quot; (227 of 229 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>fitted() on rma_glmm fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 0 of the 6 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 1.3e-05 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)&quot; (135 of 136 cases in all): each case is counted for the function its R call ends in. Not covered: UM.RS, CM with moderators, control options. </p>
<dl class="ev">
<dt>Group</dt><dd>fitted() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (172 of 175 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>fitted() on rma_mv fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 12 per-function groups that replace the group &quot;result methods of rma_mv fits&quot; (42 of 44 cases in all): each case is counted for the function its R call ends in. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#ri_fitted_fresh">this group on the Verification page</a>.</p>
<div class="notice"><p><strong>Caution.</strong> logLik, deviance, AIC, BIC, nobs and df_residual are not named in the recorded test reports against R <code>metafor</code> 5.3-4, so they have no group result of their own (fitstats returns logLik, deviance, AIC, BIC and AICc together; its group result is for the result-methods group as a whole, and the reports do not say whether these statistics are inside that count). Against R 5.3-4 they were checked in one worked example only (the REML example on the Examples pages): logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R&#x27;s rounded printed text, which matches; nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an rma_mv ML fit (2.9e-8 relative).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fitted(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html"><code>fitted.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/fitted.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/fitted.html"><code>fitted</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/fitted.rma.html"><code>fitted.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>fitted.rma</code>.</p>
<p>R help page: <a href="topics/fitted.rma.html"><code>fitted.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
