```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_tes`

```{raw} html
<p class="rd-title sig-summary">Test of Excess Significance</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_tes(x, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py#L436-L483">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/tes.html"><code>tes</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.tes().</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A result object (R class &quot;tes&quot;) whose attributes use R&#x27;s names with &#x27;.&#x27; replaced by &#x27;_&#x27; (res[&quot;theta.lim&quot;] also works). The results are formatted with render_tes (R&#x27;s print).</p><h4 class="py-notes-h">Examples</h4><p>All R examples are translated.</p></div>
```

## Description

```{raw} html
<p>Function to conduct the test of excess significance.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

tes(
    x, vi=None, sei=None, H0=0, alternative="two.sided", alpha=0.05,
    theta=None, tau2=None, test=None, tes_alternative="greater", progbar=True,
    tes_alpha=0.1, digits=None, data=None, subset=None, **ddd
)
# S3 method for class 'tes'
render_tes(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector with the effect size estimates or a fitted model (R class &quot;rma&quot;).</td></tr><tr data-args="" data-r="vi"><td><em>not an argument of render_tes</em></td><td><code>vi</code></td><td><code>n/a</code></td><td>vector with the corresponding sampling variances. Ignored if x is a fitted model.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>vi</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="sei"><td><em>not an argument of render_tes</em></td><td><code>sei</code></td><td><code>n/a</code></td><td>vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>sei</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="subset"><td><em>not available</em></td><td><code>subset</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> optional (logical or numeric) vector to specify the subset of studies that should be included. Ignored if x is a fitted model.<br><span class="small">Python: Not available in Python yet; subset the vectors before calling tes.</span></td></tr><tr data-args="" data-r="data"><td><em>not available</em></td><td><code>data</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> optional data frame containing the variables given to the arguments above.<br><span class="small">Python: Not available in Python yet; pass the columns themselves (for example dat[&quot;yi&quot;]).</span></td></tr><tr data-args="" data-r="H0"><td><em>not an argument of render_tes</em></td><td><code>H0</code></td><td><code>n/a</code></td><td>numeric value to specify the value under the null hypothesis (the default is 0).<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>H0</code>, default <code>0</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="alternative"><td><em>not an argument of render_tes</em></td><td><code>alternative</code></td><td><code>n/a</code></td><td>character string to specify the sidedness of the hypothesis when testing the effect size estimates. Possible options are &quot;two.sided&quot; (the default), &quot;greater&quot;, or &quot;less&quot;. Can be abbreviated.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>alternative</code>, default <code>&quot;two.sided&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="alpha"><td><em>not an argument of render_tes</em></td><td><code>alpha</code></td><td><code>n/a</code></td><td>alpha level for testing the effect size estimates (the default is 0.05).<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>alpha</code>, default <code>0.05</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="theta"><td><em>not an argument of render_tes</em></td><td><code>theta</code></td><td><code>n/a</code></td><td>optional numeric value to specify the value of the (average) true effect under the alternative hypothesis. If unspecified, it will be estimated based on the data or the value is taken from the fitted model.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>theta</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="tau2"><td><em>not an argument of render_tes</em></td><td><code>tau2</code></td><td><code>n/a</code></td><td>optional numeric value to specify the amount of heterogeneity in the true effects. If unspecified, the true effects are assumed to be homogeneous or the value is taken from the fitted model.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>tau2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="test"><td><em>not an argument of render_tes</em></td><td><code>test</code></td><td><code>n/a</code></td><td>optional character string to specify the type of test to use for conducting the test of excess significance. Possible options are &quot;chi2&quot;, &quot;binom&quot;, or &quot;exact&quot;. If unspecified, the function chooses the type of test based on the data.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>test</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="tes.alternative"><td><em>not an argument of render_tes</em></td><td><code>tes.alternative</code></td><td><code>n/a</code></td><td>character string to specify the sidedness of the hypothesis for the test of excess significance. Possible options are &quot;greater&quot; (the default), &quot;two.sided&quot;, or &quot;less&quot;. Can be abbreviated.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>tes_alternative</code>, default <code>&quot;greater&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="progbar"><td><em>not an argument of render_tes</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td>logical to specify whether a progress bar should be shown. Only relevant when conducting an exact test.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>progbar</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="tes.alpha"><td><em>not an argument of render_tes</em></td><td><code>tes.alpha</code></td><td><code>n/a</code></td><td>alpha level for the test of excess significance (the default is 0.10). Only relevant for finding the &#x27;limit estimate&#x27;.<br><span class="small">Python: taken by <a href="tes.html"><code>tes</code></a> (<code>tes_alpha</code>, default <code>0.1</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="" data-r="..."><td><em>not an argument of render_tes</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepts correct (continuity correction for the chi-square test, default False), find_lim (default True; False skips the limit estimate), tau2_lb (default 0), rel_tol and subdivisions (numerical integration when tau2 &gt; 0).</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function carries out the test of excess significance described by Ioannidis and Trikalinos (2007). The test can be used to examine whether the observed number of significant findings is greater than the number of significant findings expected given the power of the tests. An overabundance of significant tests may suggest that the collection of studies is not representative of all studies conducted on a particular topic.</p><p>Via argument x, one can either pass a vector with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or a fitted model.</p><p>The effect size estimates are tested for significance based on a standard Wald-type test, that is, by comparing $z_i = (y_i - H_0) / \sqrt{v_i}$ against the appropriate critical value(s) of a standard normal distribution (e.g., ±1.96 for alternative=&quot;two.sided&quot; and alpha=0.05, which are the defaults). Let O denote the observed number of significant tests.</p><p>Given a particular value for the (average) true effect denoted by θ (which, if it is unspecified, is determined by computing the inverse-variance weighted average of the effect size estimates or the value is taken from the model object), let $1-\beta_i$ denote the power of the ith test (where $\beta_i$ denotes the Type II error probability). If $\tau^2 &gt; 0$, let $1-\beta_i$ denote the expected power (computed based on integrating the power over a normal distribution with mean θ and variance $\tau^2$). Let $E = \sum_{i=1}^k (1-\beta_i)$ denote the expected number of significant tests.</p><p>The test of excess significance then tests if O is significantly greater (if tes_alternative=&quot;greater&quot;) than E. This can be done using Pearson&#x27;s chi-square test (if test=&quot;chi2&quot;), a binomial test (if test=&quot;binom&quot;), or an exact test (if test=&quot;exact&quot;). The latter is described in Francis (2013). If argument test is unspecified, the default is to do an exact test if the number of elements in the sum that needs to be computed is less than or equal to 10^6 and to do a chi-square test otherwise.</p><p>One can also iteratively find the value of θ such that the p-value of the test of excess significance is equal to tes_alpha (which is 0.10 by default). The resulting value is called the &#x27;limit estimate&#x27; and is denoted $\theta_{lim}$ by Ioannidis and Trikalinos (2007). Note that the limit estimate is not computable if the p-value is larger than tes_alpha even if θ = H0.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;tes&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>k</code></td><td><code>k</code></td><td>the number of studies included in the analysis.</td></tr><tr><td><code>O</code></td><td><code>O</code></td><td>the observed number of significant tests.</td></tr><tr><td><code>E</code></td><td><code>E</code></td><td>the expected number of significant tests.</td></tr><tr><td><code>OEratio</code></td><td><code>OEratio</code></td><td>the ratio of O over E.</td></tr><tr><td><code>test</code></td><td><code>test</code></td><td>the type of test conducted.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the p-value of the test of excess significance.</td></tr><tr><td><code>power</code></td><td><code>power</code></td><td>the (estimated) power of the tests.</td></tr><tr><td><code>sig</code></td><td><code>sig</code></td><td>logical vector indicating which tests were significant.</td></tr><tr><td><code>theta</code></td><td><code>theta</code></td><td>the value of θ used for computing the power of the tests.</td></tr><tr><td><code>theta_lim</code></td><td><code>theta.lim</code></td><td>the &#x27;limit estimate&#x27; (i.e., θ_lim).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>When tes_alternative=&quot;greater&quot; (the default), then the function tests if O is significantly greater than E and hence this is indeed a test of excess significance. When tes_alternative=&quot;two.sided&quot;, then the function tests if O differs significantly from E in either direction and hence it would be more apt to describe this as a test of (in)consistency (between O and E). Finally, one can also set tes_alternative=&quot;less&quot;, in which case the function tests if O is significantly lower than E, which could be considered a test of excess non-significance. When tes_alternative=&quot;two.sided&quot;, one can actually compute two limit estimates. The function attempts to compute both. The function computes the significance and power of the studies based on Wald-type tests regardless of the effect size measure used as input. This works as an adequate approximation as long as the within-study sample sizes are not too small. Note that the test is not a test for publication bias but a test whether the set of studies includes an unusual number of significant findings given the power of the studies. The general usefulness of the test and its usefulness under particular circumstances (e.g., when there is substantial heterogeneity in the true effects) has been the subject of considerable debate. See Francis (2013) and the commentaries on this article in the same issue of the journal.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Francis, G. (2013). Replication, statistical consistency, and publication bias. Journal of Mathematical Psychology, 57(5), 153-169. <a href="https://doi.org/10.1016/j.jmp.2013.02.003">https://doi.org/10.1016/j.jmp.2013.02.003</a></li><li>Ioannidis, J. P. A., &amp; Trikalinos, T. A. (2007). An exploratory test for an excess of significant findings. Clinical Trials, 4(3), 245-253. <a href="https://doi.org/10.1177/1740774507079441">https://doi.org/10.1177/1740774507079441</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/tes.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, tes

### calculate log risk ratios and corresponding sampling variances
dat_dorn = load_dataset("dat.dorn2007")
dat = escalc(measure="RR", ai="x.a", n1i="n.a", ci="x.p", n2i="n.p", data=dat_dorn)

### conduct test of excess significance (using test="chi2" to speed things up)
print(tes(dat["yi"], vi=dat["vi"], test="chi2", progbar=False))

### same as fitting an EE model and then passing the object to the function
res = rma("yi", "vi", data=dat, method="EE")
print(tes(res, test="chi2", progbar=False))

thetas = np.linspace(0, 1, 101)
pvals = [tes(dat["yi"], vi=dat["vi"], test="chi2", theta=th, progbar=False).pval for th in thetas]
# plot()/abline() are base-R graphics calls; not translated
sav = tes(dat["yi"], vi=dat["vi"], test="chi2", progbar=False)

alphas = np.linspace(0.01, 0.99, 101)
pvals = [tes(dat["yi"], vi=dat["vi"], test="chi2", alpha=a, progbar=False).pval for a in alphas]

### illustrate limit estimate (value of theta where p-value of test is equal to tes.alpha)
### examine significance of test as a function of alpha (to examine 'significance chasing')
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (29 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(tes(dat[&quot;yi&quot;], vi=dat[&quot;vi&quot;], test=&quot;chi2&quot;, progbar=False))</code></p><pre class="out">Test of Excess Significance

Observed Number of Significant Findings: 10 (out of 19)
Expected Number of Significant Findings: 4.9233
Observed Number / Expected Number:       2.0311

Estimated Power of Tests (based on theta = 0.3123)

   min      q1  median      q3     max 
0.0894  0.1270  0.2118  0.3537  0.5397 

Test of Excess Significance: p = 0.0039 (X^2 = 7.0656, df = 1)
Limit Estimate (theta_lim):  0.4062 (where p = 0.1)</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(tes(res, test=&quot;chi2&quot;, progbar=False))</code></p><pre class="out">Test of Excess Significance

Observed Number of Significant Findings: 10 (out of 19)
Expected Number of Significant Findings: 4.9233
Observed Number / Expected Number:       2.0311

Estimated Power of Tests (based on theta = 0.3123)

   min      q1  median      q3     max 
0.0894  0.1270  0.2118  0.3537  0.5397 

Test of Excess Significance: p = 0.0039 (X^2 = 7.0656, df = 1)
Limit Estimate (theta_lim):  0.4062 (where p = 0.1)</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>print.tes (printed text)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 1 of the 6 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<dl class="ev">
<dt>Group</dt><dd>render_tes (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>167</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>167 of the 167 compared R cases matched, 0 did not; 0 of the 167 are R errors, which Python also raised with the same text in 0; first comparison 167 of 167 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 167 of 167; the rerun of 13 December matched 167 of 167; the rerun of 16 December matched 167 of 167; the rerun of 17 December matched 167 of 167; the post-fix rerun matched 167 of 167. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 46 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_print_tes">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_tes(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/tes.html"><code>tes</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/tes.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_tes.html"><code>rtext_tes</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/tes.html"><code>tes</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/tes.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.tes</code>.</p>
<p>R help page: <a href="topics/tes.html"><code>tes</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>tes</code> under Publication Bias).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
