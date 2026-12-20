```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `dfbetas_mv`

```{raw} html
<p class="rd-title sig-summary">Model Diagnostics for &#x27;rma.mv&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.dfbetas_mv(</span><span class="sig-l">    x, cluster=None, reestimate=True, na_action=None, progbar=False,</span><span class="sig-l">    parallel=&quot;no&quot;, ncpus=1, cl=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_other_rma_mv_extractor_diagnostic_methods.py#L656-L661">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.mv.html"><code>influence.rma.mv</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``dfbetas.rma.mv`` (delegates to :func:`metafor.influence_diagnostics.dfbetas`).
``progbar``, ``parallel``, ``ncpus`` and ``cl`` are checked as in R; the models are fitted one after another.</pre></details><h4 class="py-notes-h">Note: the Python version</h4><ul><li>Parallel processing is not available in Python yet; the refits run one after the other.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>cooks_distance returns a numpy array (one value per case). dfbetas returns a table with one column per model coefficient (one row per case). hatvalues returns either a numpy array with the diagonal elements of the hat matrix or the entire hat matrix (a 2-D numpy array).</p><h4 class="py-notes-h">Examples</h4><p>The base-R plot() calls of the R example are left out.</p></div>
```

## Description

```{raw} html
<p>Functions to compute various outlier and influential study diagnostics (some of which indicate the influence of deleting one study at a time on the model fit or the fitted/residual values) for models fitted with rma_mv.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.mv'
cooks_distance(
    x, cluster=None, reestimate=True, btt=None, na_action=None, progbar=False,
    parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.mv'
dfbetas(
    x, cluster=None, reestimate=True, na_action=None, progbar=False,
    parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.mv'
hatvalues(x, type="diagonal", na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="model"><td><code>x</code></td><td><code>model</code></td><td><code>required</code></td><td>A model fitted with rma_mv.<br><span class="small">Python: Named x in Python.</span></td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> Whether a progress bar should be shown (R default FALSE).<br><span class="small">Python: Not available in Python yet: progress bars are not implemented.</span></td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>Optional vector (list or numpy array) to specify a clustering variable to use for computing the Cook&#x27;s distances and DFBETAS values. If unspecified, these measures are computed based on the individual estimates.</td></tr><tr data-args="reestimate" data-r="reestimate"><td><code>reestimate</code></td><td><code>reestimate</code></td><td><code>True</code></td><td>Whether variance/correlation components should be re-estimated after deletion of the $i$th case.</td></tr><tr data-args="parallel" data-r="parallel"><td><code>parallel</code></td><td><code>parallel</code></td><td><code>&quot;no&quot;</code></td><td><strong>Not available yet.</strong> Whether parallel processing should be used (R: &quot;no&quot;, &quot;snow&quot;, or &quot;multicore&quot;).<br><span class="small">Python: Not available in Python yet: the refits always run one after the other.</span></td></tr><tr data-args="ncpus" data-r="ncpus"><td><code>ncpus</code></td><td><code>ncpus</code></td><td><code>1</code></td><td><strong>Not available yet.</strong> Number of processes to use in the parallel processing.<br><span class="small">Python: Not available in Python yet: there is no parallel processing.</span></td></tr><tr data-args="cl" data-r="cl"><td><code>cl</code></td><td><code>cl</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> Optional cluster to use if parallel=&quot;snow&quot;.<br><span class="small">Python: Not available in Python yet: there is no parallel processing.</span></td></tr><tr data-args="" data-r="type"><td><em>not an argument of dfbetas_mv</em></td><td><code>type</code></td><td><code>n/a</code></td><td>Whether only the diagonal of the hat matrix (&quot;diagonal&quot;) or the entire hat matrix (&quot;matrix&quot;) should be returned.<br><span class="small">Python: Hatvalues only.</span><br><span class="small">Python: taken by <a href="hatvalues.html"><code>hatvalues</code></a> (<code>type</code>, default <code>&quot;diagonal&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Python does not take extra arguments here.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How cases with missing values are handled in the result: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot;, or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="" data-r=""><td><code>btt</code><br><em>not an argument of dfbetas_mv</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Which model coefficients are used in the Cook&#x27;s distance (indices or a string to search for in the coefficient names). If unspecified, all coefficients are used.<br><span class="small">Python: taken by <a href="cooks_distance_mv.html"><code>cooks_distance_mv</code></a> (<code>btt</code>, default <code>None</code>), <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>btt</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The term &#x27;case&#x27; below refers to a particular row from the dataset used in the model fitting (when argument cluster is not specified) or each level of the variable specified via cluster.</p><p>Cook&#x27;s distance for the $i$th case can be interpreted as the Mahalanobis distance between the entire set of predicted values once with the $i$th case included and once with the $i$th case excluded from the model fitting.</p><p>The DFBETAS value(s) essentially indicate(s) how many standard deviations the estimated coefficient(s) change(s) after excluding the $i$th case from the model fitting.</p>
```

## Value

```{raw} html
<p>The <code>cooks.distance</code> function returns a vector. The <code>dfbetas</code> function returns a data frame. The <code>hatvalues</code> function returns either a vector with the diagonal elements of the hat matrix or the entire hat matrix.</p>
```

## Note

```{raw} html
<p>The variable specified via cluster is assumed to be of the same length as the data originally passed to the rma_mv function. Any subsetting and removal of studies with missing values that was applied during the model fitting is also automatically applied to the variable specified via the cluster argument.</p><p>Leave-one-out diagnostics are calculated by refitting the model $k$ times (where $k$ denotes the number of cases). Depending on how large $k$ is, it may take a few moments to finish the calculations. For complex models fitted with rma_mv, this can become computationally expensive.</p><p>One can speed things up on machines with multiple cores by setting parallel=&quot;snow&quot; or parallel=&quot;multicore&quot; and ncpus to some value larger than 1.</p><p>Alternatively, one can also set reestimate=False, in which case any variance/correlation components in the model are not re-estimated after deleting the $i$th case from the dataset. Doing so only yields an approximation to the Cook&#x27;s distances and DFBETAS values that ignores the influence of the $i$th case on the variance/correlation components, but is considerably faster (and often yields similar results).</p><p>It may not be possible to fit the model after deletion of the $i$th case from the dataset. This will result in NaN values for that case.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Belsley, D. A., Kuh, E., &amp; Welsch, R. E. (1980). Regression diagnostics. New York: Wiley.</li><li>Cook, R. D., &amp; Weisberg, S. (1982). Residuals and influence in regression. London: Chapman and Hall.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219–254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112–125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li><li><a href="weights.html"><code>weights</code></a>: the weight each study gets in the model</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small own-example">A short example that calls <code>dfbetas_mv</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma_mv, dfbetas_mv

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

# multilevel model with a random effect for each trial
res = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)

# change in the pooled estimate, in standard errors, when one study is left out (the model is refitted each time)
out = dfbetas_mv(res)
for study, value in zip(out["rownames"], out["intrcpt"]):
    print(study, round(float(value), 4))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (13 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">for study, value in zip(out[&quot;rownames&quot;], out[&quot;intrcpt&quot;]):
    print(study, round(float(value), 4))</code></p><pre class="out">1 -0.0403
2 -0.3459
3 -0.1597
4 -0.5138
5 0.2711
6 -0.0192
7 -0.3387
8 0.4714
9 0.1419
10 -0.3487
11 0.233
12 0.2535
13 0.3548</pre></details>
```

```{raw} html
<p class="small">The example of the help page <code>influence.rma.mv</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/influence.rma.mv.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### copy data from Konstantopoulos (2011) into 'dat'
dat = load_dataset("dat.konstantopoulos2011")
### multilevel random-effects model
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat)
print(res)
# Cook's distance for each estimate
### compute Cook's distance for each estimate
x = cooks_distance(res)
print(x["values"])
# L19 plot(x, ...) is base-R plotting of a numeric vector: nothing to translate
# Cook's distance for each district
### compute Cook's distance for each district
x = cooks_distance(res, cluster=dat["district"])
print(x["values"])
### hat values
print(hatvalues(res))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (47 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 56; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed           factor 
sigma^2.1  0.0651  0.2551     11     no         district 
sigma^2.2  0.0327  0.1809     56     no  district/school 

Test for Heterogeneity:
Q(df = 55) = 578.8640, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.1847  0.0846  2.1845  0.0289  0.0190  0.3504  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(x[&quot;values&quot;])</code></p><pre class="out">[1.96521220e-03 2.98976843e-03 2.63814019e-03 3.87336819e-03
 1.95456247e-04 2.04967166e-02 1.17282060e-03 3.91380586e-03
 3.64629405e-03 3.85006783e-04 4.11167328e-04 5.63693282e-03
 8.69746246e-03 6.05250248e-04 4.75972920e-03 1.52726133e-05
 9.90578819e-05 2.09598656e-03 2.97816003e-03 1.17355549e-04
 7.60010425e-05 7.31528875e-05 4.96602133e-04 2.02407975e-05
 6.44809303e-04 3.86606254e-04 1.22005403e-04 2.88648312e-04
 7.67650015e-08 1.39170172e-06 6.19315601e-02 2.40623932e-02
 6.51387926e-02 2.07537572e-05 8.76382040e-07 3.48571955e-05
 1.14173861e-04 6.50350469e-06 5.67180385e-05 8.32634969e-05
 1.04800899e-04 3.32074164e-03 6.41225069e-03 3.83109772e-05
 3.93714415e-03 1.78043280e-03 1.37440837e-03 2.47976698e-02
 2.28184628e-02 2.80363638e-04 3.45369840e-03 1.10186728e-02
 1.40534813e-04 1.25786933e-02 1.60617303e-03 4.73373854e-03]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(x[&quot;values&quot;])</code></p><pre class="out">[6.93784140e-02 1.61880605e-02 4.19849759e-02 1.19208945e-01
 2.13566370e-02 1.01450698e-01 5.58517486e-01 6.56500672e-02
 3.74385172e-03 5.48839760e-02 3.44164653e-04]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(hatvalues(res))</code></p><pre class="out">[0.01824641 0.01824641 0.01556215 0.01556215 0.02430599 0.02430599
 0.02379682 0.02002198 0.02862871 0.02106863 0.03566806 0.01828835
 0.02625355 0.02625355 0.02427148 0.01870008 0.0243473  0.02563768
 0.02633556 0.00814959 0.00847085 0.00830712 0.00785182 0.00814959
 0.00799794 0.01109499 0.01081577 0.01081577 0.01081577 0.01081577
 0.02787575 0.03042518 0.0311371  0.0129002  0.0129002  0.0129002
 0.0129002  0.0129002  0.0129002  0.0129002  0.0129002  0.01683693
 0.01645196 0.01683693 0.01724034 0.01573254 0.01573254 0.01823172
 0.01823172 0.01852232 0.01852232 0.01852232 0.01748465 0.0182466
 0.02099082 0.02099082]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>dfbetas.rma.mv</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 1 of the 6 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<dl class="ev">
<dt>Group</dt><dd>dfbetas on rma_mv fits and edge inputs</dd>
<dt>R reference cases</dt><dd>54</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>54 of the 54 compared R cases matched, 0 did not; 0 further cases of this part were skipped and are not counted (the model class of each skipped case is read from the comparison&#x27;s specification); 0 of the compared cases are R errors, which Python also raised with the same text in 0 (first run on 5 December 2026 on the package as it stood at about 10:48 that morning (after the fixes made up to then, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-resid-influence-allclasses-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/ri); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/ri); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/ri))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The rma_mv cases of this comparison only and edge inputs (missing values, k = 1, 2 and 3, ties, zero variance, zero cells); each case is counted for the R function its call exercises. Owner decision of 14 December 2026: the comparison of dfbetas is split by R model class, because the package has one name per class; the rma_mv cases are counted here and the other classes for dfbetas. Closed-form fits are held to the kind A tolerance and iterative or optimiser fits to kind B, fixed per model before the run. The whole comparison compared 2340 cases, 2340 matched and 0 did not. Of the 0: 0 are numbers of weakly identified rma_ls scale models and 0 are printed text, all 0 classed as R numerical noise because R&#x27;s own value or text moves under a change of 1e-12 in one input; the other 0 are classed as differences of the package (one rma_ls fit on a flat likelihood, and printed digits). 382 further cases were skipped and are not counted (models whose R fit stops, and print calls that stop in R). A second check on the first comparison re-counted every figure and re-ran failing cases by hand; it noted that 502 matches had R names or labels that the Python result lacked (names are compared only where the Python result carries names) and that the noise class rests on one change of 1e-12 in the first input value. The comparison script had one fault of its own, repaired after the first run (1734 of 2340 matched at first); the first run is kept. The set-up fits of the models (124 cases, 0 not matched, all rma_ls fits on flat likelihoods) belong to no exported name and are not counted here. Post-fix rerun, 6 December 2026: the first comparison gave 1734 of 2340 (1739 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 2308 of 2340, and no case changed from matched to unmatched. 413 of the matches are cases where R stops with an error and <code>metafor</code> for Python stops with the same message (259 in the first comparison); 562 matches have R names or labels that the Python result lacks. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 2316 of its 2340 compared cases (2308 of 2340 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit 960739fd (the merged local build, which carries the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with the runner, the specification, the stored R results, the comparison, the classification and the tolerances of the run of 15 December 2026, and the old runner, oracles and records untouched. Eight cases changed to matched (printed text of dfbetas, influence, rstandard and rstudent: three dfbetas and three influence cases of uzy_DL, uzy_FE and uzy_REML, one rstudent case of uk3_REML and one rstandard case of ueqv_FE), none to not matched; the comparison as a whole then matched 2324 of its 2340 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 16 cases changed to matched and none to not matched; the comparison as a whole now matches 2340 of its 2340 compared cases (2324 of 2340 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2340 of its 2340 compared cases (2340 of 2340 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64. The comparisons behind this label (ri_dfbetas_mv_fresh) were run on macOS arm64, where rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_dfbetas_mv">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.dfbetas_mv(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.mv.html"><code>influence.rma.mv</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/influence.rma.mv.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/dfbetas.html"><code>dfbetas</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/influence.rma.mv.html"><code>influence.rma.mv</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.mv.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>dfbetas.rma.mv</code>.</p>
<p>R help page: <a href="topics/influence.rma.mv.html"><code>influence.rma.mv</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>influence.rma.mv</code> under Model Diagnostics).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
