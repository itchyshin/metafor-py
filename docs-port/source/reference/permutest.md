```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `permutest`

```{raw} html
<p class="rd-title sig-summary">Permutation Tests for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.permutest(</span><span class="sig-l">    x, exact=False, iter=1000, btt=None, permci=False, progbar=False,</span><span class="sig-l">    digits=None, control=None, rng=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L264-L276">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/permutest.html"><code>permutest</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: permutest() / permutest.rma.uni().

Extra arguments in ``**ddd`` (R&#x27;s ``...``): ``seed`` (seeds the random version; see module docstring),
``tol`` (alias of control comptol), ``fixed`` (for btt strings).  ``rng`` is a numpy Generator or an
integer seed and is only used when the random-draw test is run.  ``exact=&quot;i&quot;`` returns the number of
iterations an exact test would need.</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>For full reproducibility, pass rng (a numpy Generator or an integer seed) or the extra keyword seed (see the examples).</li><li>Random permutations are drawn from an R-compatible generator, but the seed handling differs from R&#x27;s set.seed(), so approximate p-values will generally not match R&#x27;s exactly; exact tests give the same results as R.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>When obtaining permutation-based CIs, the function makes use of a root finder that follows R&#x27;s uniroot.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A PermutestRmaUni object (permutest) or a permutation result for location-scale models (permutest_ls). Attribute names use underscores where R uses dots. The text that R&#x27;s print method shows is produced by render_permutest; coefficients by coef; the permutation distribution can be plotted with plot_permutest.</p></div>
```

## Description

```{raw} html
<p>Function to carry out permutation tests for models fitted with rma_uni, including location-scale models (permutest_ls).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

permutest(
    x, exact=False, iter=1000, btt=None, permci=False, progbar=False,
    digits=None, control=None, rng=None, **ddd
)
# S3 method for class 'rma.uni'
permutest(
    x, exact=False, iter=1000, btt=None, permci=False, progbar=False,
    digits=None, control=None, rng=None, **ddd
)
# S3 method for class 'rma.ls'
permutest_ls(
    x, exact=False, iter=1000, btt=None, att=None, progbar=False, digits=None,
    control=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model from rma_uni (permutest) or a location-scale model fitted with rma_uni(..., scale=...) (permutest_ls).</td></tr><tr data-args="exact" data-r="exact"><td><code>exact</code></td><td><code>exact</code></td><td><code>False</code></td><td>Whether an exact permutation test should be carried out. Can also be &quot;i&quot; to return only the number of iterations required for an exact test. See Details.</td></tr><tr data-args="iter" data-r="iter"><td><code>iter</code></td><td><code>iter</code></td><td><code>1000</code></td><td>Integer to specify the number of iterations for the permutation test when not doing an exact test.</td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>Optional vector of indices (or list thereof) to specify which coefficients should be included in the Wald-type test. Can also be a string to search for in the coefficient names (as R&#x27;s grep).</td></tr><tr data-args="" data-r="att"><td><em>not an argument of permutest</em></td><td><code>att</code></td><td><code>n/a</code></td><td>Optional vector of indices (or list thereof) to specify which scale coefficients should be included in the Wald-type test. Can also be a string to search for in the coefficient names.<br><span class="small">Python: permutest_ls only.</span><br><span class="small">Python: taken by <a href="permutest_ls.html"><code>permutest_ls</code></a> (<code>att</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="permci" data-r="permci"><td><code>permci</code></td><td><code>permci</code></td><td><code>False</code></td><td>Whether permutation-based confidence intervals should also be constructed. Can also be a vector of indices to specify for which coefficients a permutation-based CI should be obtained.<br><span class="small">Python: Permutest only; for permutest_ls it is accepted through **ddd and gives a warning, as in R.</span></td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td>Whether a progress bar should be shown.<br><span class="small">Python: R&#x27;s default is TRUE. Accepted, but no progress bar is shown yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>A dict of control values for numerical comparisons (comptol) and for the root finder (tol and maxiter; only relevant when permci=True). Also accepted: alternative, p2defn, stat, cialt, distfac, extendInt. Names may be abbreviated, as in R. See Note.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Extra keywords: seed (seeds the random draws), tol (alias of control comptol), fixed (match btt strings literally), and for permutest_ls also skip_beta and skip_alpha (R: skip.beta, skip.alpha) and permci. Other names give R&#x27;s &#x27;Extra argument disregarded&#x27; warning.</td></tr><tr data-args="rng" data-r=""><td><code>rng</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A numpy Generator or an integer seed for the random draws (only used when the random version of the test is run). <span class="small">Permutest only.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>For models without moderators, the permutation test is carried out by permuting the signs of the estimates. The (two-sided) p-value of the permutation test is then equal to the proportion of times that the absolute value of the test statistic under the permuted data is as extreme or more extreme than under the actually observed data. See Follmann and Proschan (1999) for more details.</p><p>For models with moderators, the permutation test is carried out by permuting the rows of the model matrix (i.e., $X$). The (two-sided) p-value for a particular model coefficient is then equal to the proportion of times that the absolute value of the test statistic for the coefficient under the permuted data is as extreme or more extreme than under the actually observed data. Similarly, for the omnibus test, the p-value is the proportion of times that the test statistic for the omnibus test is as extreme or more extreme than the actually observed one (argument btt can be used to specify which coefficients should be included in this test). See Higgins and Thompson (2004) and Viechtbauer et al. (2015) for more details.</p><h3 class="rd-sub">Exact versus Approximate Permutation Tests</h3><p>If exact=True, the function will try to carry out an exact permutation test. An exact permutation test requires fitting the model to each possible permutation. However, the number of possible permutations increases rapidly with the number of estimates (i.e., $k$). For models without moderators, there are $2^k$ possible permutations of the signs. Therefore, for $k=5$, there are 32 possible permutations, for $k=10$, there are already 1024, and for $k=20$, there are over one million such permutations.</p><p>For models with moderators, the increase in the number of possible permutations is even more severe. The total number of possible permutations of the model matrix is $k!$. Therefore, for $k=5$, there are 120 possible permutations, for $k=10$, there are 3,628,800, and for $k=20$, there are over $10^{18}$ permutations of the model matrix.</p><p>Therefore, going through all possible permutations may become infeasible. Instead of using an exact permutation test, one can set exact=False (which is also the default). In that case, the function approximates the exact permutation-based p-value(s) by going through a smaller number (as specified by the iter argument) of random permutations. Therefore, running the function twice on the same data can yield (slightly) different p-values. Setting iter sufficiently large ensures that the results become stable. Note that if exact=False and iter is actually larger than the number of iterations required for an exact permutation test, then an exact test will automatically be carried out.</p><p>For models with moderators, the exact permutation test actually only requires fitting the model to each unique permutation of the model matrix. The number of unique permutations will be smaller than $k!$ when the model matrix contains recurring rows. This may be the case when only including categorical moderators (i.e., factors) in the model or when any quantitative moderators included in the model can only take on a small number of unique values. When exact=True, the function therefore uses an algorithm to restrict the test to only the unique permutations of the model matrix, which may make the use of the exact test feasible even when $k$ is large.</p><p>One can also set exact=&quot;i&quot; in which case the function simply returns the number of iterations required for an exact permutation test.</p><p>When using random permutations, the function ensures that the very first permutation will always correspond to the original data. This avoids p-values equal to 0.</p><h3 class="rd-sub">Permutation-Based Confidence Intervals</h3><p>When permci=True, the function also tries to obtain permutation-based confidence intervals (CIs) of the model coefficient(s). This is done by shifting the effect size estimates by some amount and finding the most extreme values for this amount for which the permutation-based test would just lead to non-rejection. The calculation of such CIs is computationally expensive and may take a long time to complete. For models with moderators, one can also set permci to a vector of indices to specify for which coefficient(s) a permutation-based CI should be obtained. When the algorithm fails to determine a particular CI bound, it will be shown as NaN in the output.</p><h3 class="rd-sub">Permutation Tests for Location-Scale Models</h3><p>The function permutest_ls works with location-scale models (see rma_uni for details on such models). Permutation tests will then be carried out for both the location and scale parts of the model. However, note that permutation-based CIs are not available for location-scale models.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;permutest.rma.uni&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pval</code></td><td><code>pval</code></td><td>p-value(s) based on the permutation test.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>p-value for the omnibus test of moderators based on the permutation test.</td></tr><tr><td><code>zval_perm</code></td><td><code>zval.perm</code></td><td>Values of the test statistics of the coefficients under the various permutations (one row per permutation).</td></tr><tr><td><code>beta_perm</code></td><td><code>b.perm</code></td><td>The model coefficients under the various permutations.</td></tr><tr><td><code>QM_perm</code></td><td><code>QM.perm</code></td><td>The test statistic of the omnibus test of moderators under the various permutations.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>Lower bound of the confidence intervals for the coefficients (permutation-based when permci=True).</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>Upper bound of the confidence intervals for the coefficients (permutation-based when permci=True).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>Some additional elements (beta, se, zval, QM, QMdf, exact_iter, digits, and others) are passed on.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function. One can also use <code>coef</code> to obtain the table with the model coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds. The permutation distribution(s) can be plotted with the <code>plot</code> function.</p>
```

## Note

```{raw} html
<p>The p-values obtained with permutation tests cannot reach conventional levels of statistical significance (i.e., $p \le 0.05$) when $k$ is very small. In particular, for models without moderators, the smallest possible (two-sided) p-value is 0.0625 when $k=5$ and 0.03125 when $k=6$. Therefore, the permutation test is only able to reject the null hypothesis at $\alpha=0.05$ when $k$ is at least equal to 6. For models with moderators, the smallest possible (two-sided) p-value for a particular model coefficient is 0.0833 when $k=4$ and 0.0167 when $k=5$ (assuming that each row in the model matrix is unique). Therefore, the permutation test is only able to reject the null hypothesis at $\alpha=0.05$ when $k$ is at least equal to 5. Consequently, permutation-based CIs can also only be obtained when $k$ is sufficiently large.</p><p>When the number of permutations required for the exact test is so large as to be essentially indistinguishable from infinity (e.g., factorial(200)), the function will terminate with an error.</p><p>Determining whether a test statistic under the permuted data is as extreme or more extreme than under the actually observed data requires making &gt;= or &lt;= comparisons. To avoid problems due to the finite precision with which computers generally represent numbers, the function uses a numerical tolerance (control element comptol, which is set equal to the square root of machine epsilon by default) when making such comparisons (e.g., instead of sqrt(3)^2 &gt;= 3, which may evaluate to False, we use sqrt(3)^2 &gt;= 3 - sqrt(eps), which should evaluate to True).</p><p>By default, the desired accuracy is set equal to machine epsilon to the power 0.25 and the maximum number of iterations to 100. The desired accuracy and the maximum number of iterations can be adjusted with the control argument (i.e., control=dict(tol=value, maxiter=value)). Also, the interval searched for the CI bounds may be too narrow, leading to NaN for a bound. In this case, one can try setting control=dict(distfac=value) with a value larger than 1 to extend the interval (the value indicating a multiplicative factor by which to extend the width of the interval searched) or control=dict(extendInt=&quot;yes&quot;) to allow the interval to be extended dynamically (in which case it can happen that a bound may try to drift to $\pm\infty$).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Follmann, D. A., &amp; Proschan, M. A. (1999). Valid inference in random effects meta-analysis. Biometrics, 55(3), 732–737. <a href="https://doi.org/10.1111/j.0006-341x.1999.00732.x">https://doi.org/10.1111/j.0006-341x.1999.00732.x</a></li><li>Good, P. I. (2009). Permutation, parametric, and bootstrap tests of hypotheses (3rd ed.). New York: Springer.</li><li>Higgins, J. P. T., &amp; Thompson, S. G. (2004). Controlling the risk of spurious findings from meta-regression. Statistics in Medicine, 23(11), 1663–1682. <a href="https://doi.org/10.1002/sim.1752">https://doi.org/10.1002/sim.1752</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., López-López, J. A., Sánchez-Meca, J., &amp; Marín-Martínez, F. (2015). A comparison of procedures to test for moderators in mixed-effects meta-regression models. Psychological Methods, 20(3), 360–374. <a href="https://doi.org/10.1037/met0000023">https://doi.org/10.1037/met0000023</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697–715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="render_permutest.html"><code>render_permutest</code></a>: the printed text of a permutation test</li><li><a href="plot_permutest.html"><code>plot_permutest</code></a>: plot the permutation distribution</li><li><a href="coef.html"><code>coef</code></a>: the estimated model coefficients</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/permutest.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 3 parts that R wraps in <code>\dontrun{}</code> are marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, render_permutest, plot
import numpy as np
from metafor import escalc, rma, permutest

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### random-effects model
res = rma("yi", "vi", data=dat)
print(res)

# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### permutation test (approximate and exact)
rng = np.random.default_rng(1234)  # R: set.seed(1234) (the random numbers differ from R's)
print(render_permutest(permutest(res, rng=rng)))
print(render_permutest(permutest(res, exact=True)))
# ---- end of the part not run by default ----

### mixed-effects model with two moderators (absolute latitude and publication year)
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
print(res)

### number of iterations required for an exact permutation test
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### permutation test (approximate only; exact not feasible)
rng = np.random.default_rng(1234)  # R: set.seed(1234)
permres = permutest(res, iter=10000, rng=rng)
print(render_permutest(permres))

### plot of the permutation distribution for absolute latitude
### dashed horizontal line: the observed value of the test statistic (in both tails)
### black curve: standard normal density (theoretical reference/null distribution)
### blue curve: kernel density estimate of the permutation distribution
### note: the tail area under the permutation distribution is larger
### than under a standard normal density (hence, the larger p-value)
plot(permres, beta=2, lwd=[2, 3, 3, 4], xlim=[-5, 5])
# ---- end of the part not run by default ----
print(permutest(res, exact="i"))

### mixed-effects model with a categorical and a quantitative moderator
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(res)

# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### permutation test testing the allocation factor coefficients
rng = np.random.default_rng(1234)  # R: set.seed(1234)
print(render_permutest(permutest(res, btt="alloc", rng=rng)))
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (128 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(render_permutest(permutest(res, rng=rng)))</code></p><pre class="out">Model Results:

estimate      se     zval    pval¹    ci.lb    ci.ub     
 -0.7145  0.1798  -3.9744  0.0030   -1.0669  -0.3622  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) p-value based on permutation testing</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(render_permutest(permutest(res, exact=True)))</code></p><pre class="out">Model Results:

estimate      se     zval    pval¹    ci.lb    ci.ub     
 -0.7145  0.1798  -3.9744  0.0015   -1.0669  -0.3622  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) p-value based on permutation testing</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(render_permutest(permres))</code></p><pre class="out">Test of Moderators (coefficients 2:3):¹
QM(df = 2) = 12.2043, p-val = 0.0247

Model Results:

         estimate       se     zval    pval¹     ci.lb    ci.ub    
intrcpt   -3.5455  29.0959  -0.1219  0.9178   -60.5724  53.4814    
ablat     -0.0280   0.0102  -2.7371  0.0191    -0.0481  -0.0080  * 
year       0.0019   0.0147   0.1299  0.9130    -0.0269   0.0307    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) p-values based on permutation testing</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(permutest(res, exact=&quot;i&quot;))</code></p><pre class="out">6227020800</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1446 (SE = 0.1124)
tau (square root of estimated tau^2 value):             0.3803
I^2 (residual heterogeneity / unaccounted variability): 70.11%
H^2 (unaccounted variability / sampling variability):   3.35
R^2 (amount of heterogeneity accounted for):            53.84%

Test for Residual Heterogeneity:
QE(df = 9) = 26.2034, p-val = 0.0019

Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.0605, p-val = 0.0114

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt            0.2932  0.4050   0.7239  0.4691  -0.5006   1.0870     
ablat             -0.0273  0.0092  -2.9650  0.0030  -0.0453  -0.0092  ** 
allocrandom       -0.2675  0.3504  -0.7633  0.4453  -0.9543   0.4193     
allocsystematic    0.0585  0.3795   0.1540  0.8776  -0.6854   0.8023     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(render_permutest(permutest(res, btt=&quot;alloc&quot;, rng=rng)))</code></p><pre class="out">Test of Moderators (coefficients 3:4):¹
QM(df = 2) = 1.2850, p-val = 0.5670

Model Results:

                 estimate      se     zval    pval¹    ci.lb    ci.ub    
intrcpt            0.2932  0.4050   0.7239  0.6800   -0.5006   1.0870    
ablat             -0.0273  0.0092  -2.9650  0.0240   -0.0453  -0.0092  * 
allocrandom       -0.2675  0.3504  -0.7633  0.4870   -0.9543   0.4193    
allocsystematic    0.0585  0.3795   0.1540  0.8710   -0.6854   0.8023    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) p-values based on permutation testing</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>permutest for rma_uni (exact, seeded random, permci, print; and the error case of an rma_mv fit)</dd>
<dt>R reference cases</dt><dd>29</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>29 of the 29 R cases matched, 0 did not; 5 of the 29 are R errors, which Python also raised with the same text in 5; largest relative gap among passing value cases 9.6e-16 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Exact permutation was run only for k up to 8; the random version uses a shared seed on both sides. The rma_ls cases of the same comparison are counted for permutest_ls (owner decision of 14 December 2026: a shared record is split by R model class where the package has one name per class). Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>permutest (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>265</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>265 of the 265 compared R cases matched, 0 did not; 43 of the 265 are R errors, which Python also raised with the same text in 43; first comparison 243 of 265 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/bt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 243 of 265; the rerun of 13 December matched 265 of 265; the rerun of 16 December matched 265 of 265; the rerun of 17 December matched 265 of 265; the post-fix rerun matched 265 of 265. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 49 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). In 111 of the matched cases R&#x27;s result carries names that <code>metafor</code> for Python&#x27;s lacks (counted, not failed). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 93 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5219 of 5317 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 5312 of its 5317 compared cases (5312 of 5317 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>permutest (one non-default value for each of the 18 formal arguments of R&#x27;s permutest.rma.uni, permutest.rma.ls; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>18</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>18 of the 18 argument rows matched, 0 did not; previous run 9 of 18 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 18 matched rows of this name, 18 return a result: R&#x27;s own result changes with the argument in 10, it does not in 6 (the row shows only that Python accepts the argument), and in 2 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (argsweep_permutest_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that rerun (20 December 2026, the comparisons behind the names that became Measured that day), so it does not show which of the switches a given case depends on; rows taken from a separate harness copy (the clubSandwich, vi0, gosh cluster, profile cl, predict vcov and rma_mv dfoptim optimiser rows) were not run with the defaults off and are left out of it. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_permutest">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.permutest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/permutest.html"><code>permutest</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/permutest.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/permutest.html"><code>permutest</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/permutest.html"><code>permutest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/permutest.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>permutest</code>, <code>permutest.rma.ls</code>, <code>permutest.rma.uni</code>.</p>
<p>R help page: <a href="topics/permutest.html"><code>permutest</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
