```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `logLik`

```{raw} html
<p class="rd-title sig-summary">Fit Statistics and Information Criteria for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.logLik(x, REML=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1683-L1687">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html"><code>fitstats</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>fitstats returns a dict mapping each model name (or &quot;ML&quot;/&quot;REML&quot; for a single model) to a named vector with logLik, deviance, AIC, BIC, and AICc; in R it is a data frame with one column per model. logLik returns the (restricted) log-likelihood of the model evaluated at the estimated coefficient(s) as a number (R: an object of class logLik). deviance returns a number with the corresponding deviance. AIC and BIC return either a number with the corresponding AIC, AICc, or BIC or, for several models, a dict with the number of parameters in each model (df) and the AIC, AICc, or BIC (R: a data frame). df_residual returns the residual degrees of freedom. nobs returns the number of observations (effect size estimates) or, when all=True, a named vector with the counts studies, data, subset, not.na, effective, and df.residual.</p></div>
```

## Description

```{raw} html
<p>Functions to extract the log-likelihood, deviance, AIC, BIC, and AICc values from fitted models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

fitstats(x, *others, REML=None, names=None)
# S3 method for class 'rma'
fitstats(x, *others, REML=None, names=None)
# S3 method for class 'rma'
logLik(x, REML=None)
# S3 method for class 'rma'
deviance(x, REML=None)
# S3 method for class 'rma'
AIC(x, *others, k=2, correct=False, names=None, REML=False)
# S3 method for class 'rma'
BIC(x, *others, names=None, REML=False)
# S3 method for class 'rma'
df_residual(x, **ddd)
# S3 method for class 'rma'
nobs(x, all=False, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model (from rma_uni, rma_mh, rma_peto, rma_glmm, or rma_mv).<br><span class="small">Python: Named x in Python.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of logLik</em></td><td><code>...</code></td><td><code>n/a</code></td><td>Optionally more fitted models (only for fitstats, AIC, and BIC).</td></tr><tr data-args="REML" data-r="REML"><td><code>REML</code></td><td><code>REML</code></td><td><code>None</code></td><td>Whether the regular or restricted likelihood function should be used to obtain the fit statistics and information criteria. None uses the method of estimation (i.e., True if the model was fitted with method=&quot;REML&quot; and False otherwise).<br><span class="small">Python: Fitstats, logLik, deviance.</span></td></tr><tr data-args="" data-r="k"><td><em>not an argument of logLik</em></td><td><code>k</code></td><td><code>n/a</code></td><td>Penalty per parameter. k=2 is the classical AIC.<br><span class="small">Python: Accepted, but not used yet: the stored AIC (penalty 2) is always returned.</span><br><span class="small">Python: taken by <a href="AIC.html"><code>AIC</code></a> (<code>k</code>, default <code>2</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="correct"><td><em>not an argument of logLik</em></td><td><code>correct</code></td><td><code>n/a</code></td><td>Whether the regular (default) or corrected AIC (i.e., AICc) should be returned.<br><span class="small">Python: AIC only.</span><br><span class="small">Python: taken by <a href="AIC.html"><code>AIC</code></a> (<code>correct</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="all"><td><em>not an argument of logLik</em></td><td><code>all</code></td><td><code>n/a</code></td><td>Whether various ways to count the number of observations should be returned.<br><span class="small">Python: Nobs only.</span><br><span class="small">Python: taken by <a href="nobs.html"><code>nobs</code></a> (<code>all</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>names</code><br><em>not an argument of logLik</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Names for the models (column names for fitstats, row names for AIC and BIC). The default is obj1, obj2, ... (R uses the names of the model objects in the call).<br><span class="small">Python: taken by <a href="fitstats.html"><code>fitstats</code></a> (<code>names</code>, default <code>None</code>), <a href="AIC.html"><code>AIC</code></a> (<code>names</code>, default <code>None</code>), <a href="BIC.html"><code>BIC</code></a> (<code>names</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>For <code>fitstats</code>, a data frame with the (restricted) log-likelihood, deviance, AIC, BIC, and AICc values for each model passed to the function.</p><p>For <code>logLik</code>, an object of class <code>&quot;logLik&quot;</code>, providing the (restricted) log-likelihood of the model evaluated at the estimated coefficient(s).</p><p>For <code>deviance</code>, a numeric value with the corresponding deviance.</p><p>For <code>AIC</code> and <code>BIC</code>, either a numeric value with the corresponding AIC, AICc, or BIC or a data frame with rows corresponding to the models and columns representing the number of parameters in the model (<code>df</code>) and the AIC, AICc, or BIC.</p><p>For <code>df.residual</code>, the residual degrees-of-freedom.</p><p>For <code>nobs</code>, the number of observations (effect size estimates) or a vector based on various ways to count the number of observations (when <code>all=TRUE</code>).</p>
```

## Note

```{raw} html
<p>Variance components in the model (e.g., $\tau^2$ in random/mixed-effects models fitted with rma_uni) are counted as additional parameters in the calculation of the AIC, BIC, and AICc. Also, the fixed effects are counted as parameters in the calculation of the AIC, BIC, and AICc even when using REML estimation.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/fitstats.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res1 = rma("yi", "vi", data=dat, method="ML")
### random-effects model
### mixed-effects model with absolute latitude and publication year as moderators
res2 = rma("yi", "vi", mods="~ ablat + year", data=dat, method="ML")
### compare fit statistics
print(fitstats(res1, res2, names=["res1", "res2"]))
### log-likelihoods
print(logLik(res1)); print(logLik(res2))
### deviances
print(deviance(res1)); print(deviance(res2))
### AIC, AICc, and BIC values
print(AIC(res1, res2, names=["res1", "res2"]))
print(AIC(res1, res2, correct=True, names=["res1", "res2"]))
print(BIC(res1, res2, names=["res1", "res2"]))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (13 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(fitstats(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">              res1      res2
logLik   -12.66508 -7.646115
deviance  37.11602 27.078099
AIC       29.33015 23.292231
BIC       30.46005 25.552028
AICc      30.53015 28.292231</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(logLik(res1))</code></p><pre class="out">-12.665076348276836</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(logLik(res2))</code></p><pre class="out">-7.646115373297084</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(deviance(res1))</code></p><pre class="out">37.11602097006506</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(deviance(res2))</code></p><pre class="out">27.078099020105554</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(AIC(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;AIC&#x27;: array([29.3301527 , 23.29223075]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(AIC(res1, res2, correct=True, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;AICc&#x27;: array([30.5301527 , 28.29223075]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(BIC(res1, res2, names=[&quot;res1&quot;, &quot;res2&quot;]))</code></p><pre class="out">{&#x27;df&#x27;: array([2., 4.]), &#x27;BIC&#x27;: array([30.46005141, 25.55202818]), &#x27;.rownames&#x27;: [&#x27;res1&#x27;, &#x27;res2&#x27;]}</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>logLik() on rma_uni and rma_ls fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>32</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>32 of the 32 R cases matched, 0 did not; 0 of the 32 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 1.1e-12 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local git commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1139 of 1144 cases in all): each case is counted for the function its R call ends in. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local git commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>logLik() on rma_mv fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>8 of the 8 R cases matched, 0 did not; 0 of the 8 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 2.5e-15 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local git commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_mv fits and methods&quot; (229 of 229 cases in all): each case is counted for the function its R call ends in. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local git commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>logLik() on rma_glmm fits (methods comparison)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 0 of the 6 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 1.1e-12 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local git commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 19 per-function groups that replace the group &quot;rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)&quot; (136 of 136 cases in all): each case is counted for the function its R call ends in. Not covered: UM.RS, CM with moderators, control options. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local git commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>logLik() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (173 of 175 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local git commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. </p>
<dl class="ev">
<dt>Group</dt><dd>logLik (all classes, REML = TRUE / FALSE)</dd>
<dt>R reference cases</dt><dd>120</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>120 of the 120 R cases matched, 0 did not; 2 of the 120 are R errors, which Python also raised with the same text in 2 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-predict-confint-allclasses-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1 and 2, ties, zero variances); each case is counted for the generic its call exercises, and a case matches only if all its numbers and, where printed text is compared, its text agree, or R and Python both stop with the same message. R has no working confint or anova for rma_glmm and no anova for rma_mh or rma_peto; Python stops with the same text there, and those cases count as matched. Names are compared only where the Python result carries names. Not compared: printed text of logLik, AIC, BIC, coef and vcov (R returns classed objects). Not covered: selection models, robust, permutest, profile, blup; rma_glmm CM.AL and conditional IRR models; confint on rma_mv with UN structure over all components; predict(na_action) and confint(control) on rma_mv. A case is classed as R numerical noise when R&#x27;s own value or text moves under a change of 1e-12 in one input by more than the tolerance; such a case still counts as not matched. A second check re-counted every figure and re-ran failing cases by hand. It notes that 27 of the 150 error cases that match are errors at the fit step, before the function itself is reached, and that 9 matches lie above half of the tolerance. The comparison script had three faults of its own, repaired after the first run (1646 of 1781 matched at first); the first run is kept. Post-fix rerun, 6 December 2026: the first comparison gave 1646 of 1781 (1690 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 1728 of 1781, and no case changed from matched to unmatched. Of the 38 cases that changed to matched, 26 are one change of the wording of an error message and only 12 are changes in numbers or printed output; some matches are on R&#x27;s own incidental error messages. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 25 cases changed to matched and none to not matched; the comparison as a whole now matches 1753 of its 1781 compared cases (1728 of 1781 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#meth_logLik">this group on the Verification page</a>.</p>
<div class="notice"><p><strong>Caution.</strong> Each of fitstats, logLik, deviance, AIC, BIC, nobs, df_residual and fitted has groups of its own in the recorded comparisons with R <code>metafor</code> 5.3-4: the methods comparison and the fits comparison (one group per function), and for fitstats, logLik, AIC and BIC also the comparison of predict, confint and the fit statistics on every model class; fitted also the comparison of residuals and influence. The counts are in the group lines of each page; an earlier version of this note said these names had no group result of their own, which was out of date. Besides those groups they were checked in one worked example (the REML example on the Examples pages): logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R&#x27;s rounded printed text, which matches; nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an rma_mv ML fit (2.9e-8 relative).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.logLik(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html"><code>fitstats</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/fitstats.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/logLik.html"><code>logLik</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/fitstats.html"><code>fitstats</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fitstats.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>logLik.matreg</code>, <code>logLik.rma</code>.</p>
<p>R help page: <a href="topics/fitstats.html"><code>fitstats</code></a> (translated for Python on this page). Also documented on: <a href="topics/methods.matreg.html"><code>methods.matreg</code></a>.</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
