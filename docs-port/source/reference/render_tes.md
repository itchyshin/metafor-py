```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_tes`

```{raw} html
<p class="rd-title sig-summary">Test of Excess Significance</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_tes(x, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py#L263-L308">Source on GitHub</a></p></div>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


Test of Excess Significance

Observed Number of Significant Findings: 10 (out of 19)
Expected Number of Significant Findings: 4.9233
Observed Number / Expected Number:       2.0311

Estimated Power of Tests (based on theta = 0.3123)

   min      q1  median      q3     max 
0.0894  0.1270  0.2118  0.3537  0.5397 

Test of Excess Significance: p = 0.0039 (X^2 = 7.0656, df = 1)
Limit Estimate (theta_lim):  0.4062 (where p = 0.1)


Test of Excess Significance

Observed Number of Significant Findings: 10 (out of 19)
Expected Number of Significant Findings: 4.9233
Observed Number / Expected Number:       2.0311

Estimated Power of Tests (based on theta = 0.3123)

   min      q1  median      q3     max 
0.0894  0.1270  0.2118  0.3537  0.5397 

Test of Excess Significance: p = 0.0039 (X^2 = 7.0656, df = 1)
Limit Estimate (theta_lim):  0.4062 (where p = 0.1)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/tes.html#examples">the examples of the R help page <code>tes</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 60 of 61).</strong> This name&#x27;s group (9 exported names) passed a translation test: 61 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 60 passed, 1 skipped. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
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
