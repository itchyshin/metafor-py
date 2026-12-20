```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `hatvalues`

```{raw} html
<p class="rd-title sig-summary">Model Diagnostics for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.hatvalues(x, type=&quot;diagonal&quot;, na_action=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L749-L803">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html"><code>influence.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/influence.html">influence diagnostics</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Diagonal or full hat matrix of a fitted model.

The hat values show how much each estimate pulls the fitted values towards itself. R: ``hatvalues()``.

Parameters
----------
x : RmaUni or RmaMv
    A fitted model from :func:`rma_uni` or :func:`rma_mv`.
type : {&quot;diagonal&quot;, &quot;matrix&quot;}, default &quot;diagonal&quot;
    Return only the diagonal of the hat matrix or the whole matrix.
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value set with set_na_action() at the time of the call (&quot;na.omit&quot; unless changed).

Returns
-------
NamedVec or numpy.ndarray
    The diagonal hat values (a vector named by the study labels, as in R) or the hat matrix (its ``names``
    attribute holds the study labels).

Notes
-----
Without moderators, hat values and the weights from :func:`weights` agree up to scaling; with moderators
they differ.

See Also
--------
weights, influence

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; np.round(mf.hatvalues(res), 4)
array([0.1464, 0.1114, 0.1738, 0.1265, 0.0819, 0.2137, 0.1464])
&gt;&gt;&gt; mf.hatvalues(res, type=&quot;matrix&quot;).shape
(7, 7)</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>influence returns a ListRma (R class &quot;infl.rma.uni&quot;) with the components below; render_infl returns the printed text. cooks_distance returns a numpy array with one Cook&#x27;s distance per study, dfbetas a ListRma with one column per coefficient, and hatvalues a numpy array (or the hat matrix for type=&quot;matrix&quot;). The results are plotted with plot_infl.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>is_infl</code></td><td><code>is.infl</code></td><td>1 for influential cases, 0 otherwise (NaN if undetermined).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>Leave-one-out diagnostics, Cook&#x27;s distances, DFBETAS and hat values for a meta-regression of the BCG data on ablat and year.</p></div>
```

## Description

```{raw} html
<p>Functions to compute various outlier and influential study diagnostics (some of which indicate the influence of deleting one study at a time on the model fit or the fitted/residual values) for models fitted with rma_uni. For the corresponding documentation for rma_mv fits, see influence.rma.mv.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
influence(
    x, btt=None, digits=None, measure="all", na_action=None, progbar=False,
    time=False, code1=None, code2=None, **ddd
)
# S3 method for class 'infl.rma.uni'
render_infl(x, digits=None, infonly=False)
# S3 method for class 'rma.uni'
cooks_distance(
    x, cluster=None, reestimate=True, btt=None, na_action=None, progbar=False,
    parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.uni'
dfbetas(
    x, cluster=None, reestimate=True, na_action=None, progbar=False,
    parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.uni'
hatvalues(x, type="diagonal", na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="model"><td><code>x</code></td><td><code>model</code></td><td><code>required</code></td><td>a fitted model from rma_uni (RmaUni).<br><span class="small">Python: R calls this argument model; here it is the first positional argument x.</span></td></tr><tr data-args="" data-r="x"><td><em>not an argument of hatvalues</em></td><td><code>x</code></td><td><code>n/a</code></td><td>the result of influence() (for render_infl).<br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>x</code>, default <code>required</code>), <a href="render_infl.html"><code>render_infl</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="digits"><td><em>not an argument of hatvalues</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.<br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>digits</code>, default <code>None</code>), <a href="render_infl.html"><code>render_infl</code></a> (<code>digits</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="progbar"><td><em>not available</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown.<br><span class="small">Python: No progress bar is shown in Python yet, and the exported functions do not accept this argument.</span></td></tr><tr data-args="" data-r="infonly"><td><em>not an argument of hatvalues</em></td><td><code>infonly</code></td><td><code>n/a</code></td><td>logical to specify whether only the influential cases should be printed.<br><span class="small">Python: taken by <a href="render_infl.html"><code>render_infl</code></a> (<code>infonly</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;diagonal&quot;</code></td><td>character string to specify whether only the diagonal of the hat matrix (&quot;diagonal&quot;) or the entire hat matrix (&quot;matrix&quot;) should be returned (for hatvalues).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="" data-r=""><td><code>cluster</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.<br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>cluster</code>, default <code>None</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>cluster</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>reestimate</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.<br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>reestimate</code>, default <code>True</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>reestimate</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>btt</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Which model coefficients are used when computing Cook&#x27;s distance and the covariance ratio (influence and cooks_distance). If not given, all coefficients are used.<br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>btt</code>, default <code>None</code>), <a href="influence.html"><code>influence</code></a> (<code>btt</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>parallel</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>parallel</code>, default <code>&quot;no&quot;</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>parallel</code>, default <code>&quot;no&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ncpus</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>ncpus</code>, default <code>1</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>ncpus</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>cl</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>cl</code>, default <code>None</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>cl</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>measure</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> &quot;all&quot; returns the full result; &quot;rstudent&quot;, &quot;cooks.distance&quot; or &quot;dfbetas&quot; return only that diagnostic (this is how rstudent, cooks_distance and dfbetas call influence).<br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>measure</code>, default <code>&quot;all&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>time</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>time</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>code1</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>code1</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>code2</code><br><em>not an argument of hatvalues</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="influence.html"><code>influence</code></a> (<code>code2</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The term &#x27;case&#x27; below refers to a particular row from the dataset used in the model fitting (which is typically synonymous with &#x27;study&#x27;).</p><p>The influence function calculates the following leave-one-out diagnostics for each case: the externally standardized residual; the DFFITS value; Cook&#x27;s distance; the covariance ratio; the leave-one-out amount of (residual) heterogeneity; the leave-one-out test statistic of the test for (residual) heterogeneity; the DFBETAS value(s).</p><p>The diagonal elements of the hat matrix and the weights (in %) given to the estimates during the model fitting are also provided (except for their scaling, the hat values and weights are the same for models without moderators, but will differ when moderators are included).</p><p>For details on externally standardized residuals, see rstudent.</p><p>The DFFITS value essentially indicates by how many standard deviations the predicted value for the i-th case changes after excluding the i-th case from the model fitting.</p><p>Cook&#x27;s distance can be interpreted as the Mahalanobis distance between the entire set of predicted values once with the i-th case included and once with the i-th case excluded from the model fitting.</p><p>The covariance ratio is defined as the determinant of the variance-covariance matrix of the parameter estimates based on the dataset with the i-th case removed divided by the determinant of the variance-covariance matrix of the parameter estimates based on the complete dataset. A value below 1 therefore indicates that removal of the i-th case yields more precise estimates of the model coefficients.</p><p>The leave-one-out amount of (residual) heterogeneity is the estimated value of τ² based on the dataset with the i-th case removed. This is always equal to 0 for equal-effects models.</p><p>Similarly, the leave-one-out test statistic of the test for (residual) heterogeneity is the value of the test statistic of the test for (residual) heterogeneity calculated based on the dataset with the i-th case removed.</p><p>Finally, the DFBETAS value(s) essentially indicate(s) how many standard deviations the estimated coefficient(s) change(s) after excluding the i-th case from the model fitting.</p><p>A case may be considered to be &#x27;influential&#x27; if at least one of the following is true: the absolute DFFITS value is larger than $3 \times \sqrt{p/(k-p)}$, where p is the number of model coefficients and k the number of cases; the lower tail area of a chi-square distribution with p degrees of freedom cut off by the Cook&#x27;s distance is larger than 50%; the hat value is larger than $3 \times (p/k)$; any DFBETAS value is larger than 1.</p><p>Cases which are considered influential with respect to any of these measures are marked with an asterisk. Note that the chosen cut-offs are (somewhat) arbitrary. Substantively informed judgment should always be used when examining the influence of each case on the results.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;infl.rma.uni&quot;</code>, which is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>inf</code></td><td><code>inf</code></td><td>the externally standardized residuals (rstudent), DFFITS values (dffits), Cook&#x27;s distances (cook_d), covariance ratios (cov_r), leave-one-out τ² estimates (tau2_del), leave-one-out (residual) heterogeneity test statistics (QE_del), hat values (hat), weights (weight), and an indicator whether a case is influential (inf), plus slab.</td></tr><tr><td><code>dfbs</code></td><td><code>dfbs</code></td><td>an element of class <code>&quot;list.rma&quot;</code> with the DFBETAS values.<br><span class="small">Python: the DFBETAS values (one element per coefficient), plus slab.</span></td></tr><tr><td><code>ids, not_na, tau2, QE, k, p, m, digits</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are printed with <code>print</code> and plotted with <code>plot</code>. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>Leave-one-out diagnostics are calculated by refitting the model k times. Depending on how large k is, it may take a few moments to finish the calculations. There are shortcuts for calculating at least some of these values without refitting the model each time, but these are currently not implemented (and may not exist for all of the leave-one-out diagnostics calculated by the function).</p><p>It may not be possible to fit the model after deletion of the i-th case from the dataset. This will result in missing (NaN) values for that case.</p><p>Certain relationships between the leave-one-out diagnostics and the (internally or externally) standardized residuals (Belsley, Kuh, &amp; Welsch, 1980; Cook &amp; Weisberg, 1982) no longer hold for meta-analytic models. Maybe there are other relationships. These remain to be determined.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Belsley, D. A., Kuh, E., &amp; Welsch, R. E. (1980). Regression diagnostics. New York: Wiley.</li><li>Cook, R. D., &amp; Weisberg, S. (1982). Residuals and influence in regression. London: Chapman and Hall.</li><li>Hedges, L. V., &amp; Olkin, I. (1985). Statistical methods for meta-analysis. San Diego, CA: Academic Press.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219–254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112–125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="plot_infl.html"><code>plot_infl</code></a>: plot the case diagnostics</li><li><a href="rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li><li><a href="weights.html"><code>weights</code></a>: the weight each study gets in the model</li><li><a href="topics/influence.rma.mv.html"><code>influence.rma.mv</code></a>: case diagnostics for models fitted with rma_mv</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/influence.rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### fit mixed-effects model with absolute latitude and publication year as moderators
### compute the diagnostics
inf = influence(res)
print(inf)
### plot the values
plot_infl(inf)
### compute Cook's distances, DFBETAS values, and hat values
print(cooks_distance(res))
print(dfbetas(res))
print(hatvalues(res))
plot_infl(influence(res))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (57 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(inf)</code></p><pre class="out">$inf

   rstudent  dffits cook.d  cov.r tau2.del  QE.del    hat  weight inf 
1    0.2978  0.1785 0.0348 1.8003   0.1317 28.3142 0.1725  3.3664     
2   -0.4303 -0.2368 0.0620 1.9207   0.1308 27.5744 0.2367  4.8106     
3   -0.5100 -0.1094 0.0125 1.2348   0.1191 27.7572 0.0487  2.7920     
4   -1.4032 -2.9415 7.3179 3.5225   0.0906 23.1836 0.8082 11.2312   * 
5   -0.1490 -0.0263 0.0032 2.6341   0.1497 27.2543 0.2483  9.0681     
6    1.0551  0.8926 0.7205 1.3621   0.0994 21.2875 0.4061 12.4817     
7   -2.5961 -0.6815 0.4173 0.2379   0.0544 19.1240 0.0766  4.4008     
8    0.4793  0.3703 0.1899 2.9984   0.1498 24.1266 0.3627 12.8020     
9    0.2027  0.1305 0.0237 2.2071   0.1501 28.2874 0.1030  8.7848     
10  -0.9872 -0.3870 0.1470 1.0702   0.1072 24.7567 0.1310  7.9919     
11  -0.1197 -0.0030 0.0052 2.8336   0.1583 25.5103 0.2214 11.9238     
12   1.4677  0.2171 0.0469 0.9274   0.1059 26.1197 0.0235  2.2836     
13   2.1302  0.8150 0.4994 0.2178   0.0498 21.4920 0.1612  8.0630     

$dfbs

   intrcpt   ablat    year 
1   0.1492 -0.0622 -0.1491 
2  -0.0949 -0.1001  0.0963 
3  -0.0280 -0.0403  0.0283 
4   2.2248 -2.5380 -2.2161 
5   0.0350  0.0063 -0.0354 
6   0.5935 -0.0008 -0.5954 
7  -0.2659  0.5368  0.2591 
8  -0.0394 -0.2110  0.0431 
9   0.0728 -0.0865 -0.0718 
10 -0.1188 -0.0973  0.1194 
11  0.0631 -0.0343 -0.0631 
12 -0.0413  0.0465  0.0419 
13 -0.8276  0.6269  0.8279 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cooks_distance(res))</code></p><pre class="out">[3.47638699e-02 6.19563707e-02 1.25031923e-02 7.31791407e+00
 3.23697384e-03 7.20524896e-01 4.17263935e-01 1.89852980e-01
 2.37229291e-02 1.46959602e-01 5.23279506e-03 4.69153992e-02
 4.99370066e-01]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dfbetas(res))</code></p><pre class="out">   intrcpt   ablat    year 
1   0.1492 -0.0622 -0.1491 
2  -0.0949 -0.1001  0.0963 
3  -0.0280 -0.0403  0.0283 
4   2.2248 -2.5380 -2.2161 
5   0.0350  0.0063 -0.0354 
6   0.5935 -0.0008 -0.5954 
7  -0.2659  0.5368  0.2591 
8  -0.0394 -0.2110  0.0431 
9   0.0728 -0.0865 -0.0718 
10 -0.1188 -0.0973  0.1194 
11  0.0631 -0.0343 -0.0631 
12 -0.0413  0.0465  0.0419 
13 -0.8276  0.6269  0.8279 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(hatvalues(res))</code></p><pre class="out">[0.1725007  0.23668273 0.04870101 0.80821407 0.24826116 0.40606407
 0.07657599 0.36274386 0.10304034 0.13102564 0.22140605 0.02353859
 0.1612458 ]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>hatvalues (influence and case-diagnostics comparison)</dd>
<dt>R reference cases</dt><dd>40</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>40 of the 40 R cases matched, 0 did not; 4 of the 40 are R errors, which Python also raised with the same text in 4; largest relative gap among passing value cases 1.3e-11 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 9 per-function groups that replace the group &quot;influence family&quot; (446 of 446 cases in all): each case is counted for the function its R call ends in. On 8 December 2026 the comparison script was repaired after the results were seen (not blind): the R side wrapped two error cases so that R&#x27;s message was changed (those two cases were run again in R), and the Python side did not read a named result vector. The R script drops the names of the result vectors, so this comparison checks their values only, not their names. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>hatvalues() on rma_uni fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni fits&quot; (175 of 175 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>hatvalues() on rma_mv fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 12 per-function groups that replace the group &quot;result methods of rma_mv fits&quot; (44 of 44 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>hatvalues on all six model classes and edge inputs</dd>
<dt>R reference cases</dt><dd>135</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>135 of the 135 compared R cases matched, 0 did not; 4 further cases were skipped and are not counted; 41 of the compared cases are R errors, which Python also raised with the same text in 41 (first run on 5 December 2026 on the package as it stood at about 10:48 that morning (after the fixes made up to then, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-resid-influence-allclasses-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/ri); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/ri); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/ri))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1, 2 and 3, ties, zero variance, zero cells); each case is counted for the R function its call exercises. Closed-form fits are held to the kind A tolerance and iterative or optimiser fits to kind B, fixed per model before the run. The whole comparison compared 2340 cases, 2340 matched and 0 did not. Of the 0: 0 are numbers of weakly identified rma_ls scale models and 0 are printed text, all 0 classed as R numerical noise because R&#x27;s own value or text moves under a change of 1e-12 in one input; the other 0 are classed as differences of the package (one rma_ls fit on a flat likelihood, and printed digits). 382 further cases were skipped and are not counted (models whose R fit stops, and print calls that stop in R). A second check on the first comparison re-counted every figure and re-ran failing cases by hand; it noted that 502 matches had R names or labels that the Python result lacked (names are compared only where the Python result carries names) and that the noise class rests on one change of 1e-12 in the first input value. The comparison script had one fault of its own, repaired after the first run (1734 of 2340 matched at first); the first run is kept. The set-up fits of the models (124 cases, 0 not matched, all rma_ls fits on flat likelihoods) belong to no exported name and are not counted here. Post-fix rerun, 6 December 2026: the first comparison gave 1734 of 2340 (1739 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 2308 of 2340, and no case changed from matched to unmatched. 413 of the matches are cases where R stops with an error and <code>metafor</code> for Python stops with the same message (259 in the first comparison); 562 matches have R names or labels that the Python result lacks. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 2316 of its 2340 compared cases (2308 of 2340 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local commit 960739fd (the merged local build, which carries the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with the runner, the specification, the stored R results, the comparison, the classification and the tolerances of the run of 15 December 2026, and the old runner, oracles and records untouched. Eight cases changed to matched (printed text of dfbetas, influence, rstandard and rstudent: three dfbetas and three influence cases of uzy_DL, uzy_FE and uzy_REML, one rstudent case of uk3_REML and one rstandard case of ueqv_FE), none to not matched; the comparison as a whole then matched 2324 of its 2340 compared cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 16 cases changed to matched and none to not matched; the comparison as a whole now matches 2340 of its 2340 compared cases (2324 of 2340 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2340 of its 2340 compared cases (2340 of 2340 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (ri_hatvalues_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#infl_hatvalues">this group on the Verification page</a>.</p>
<div class="notice"><p><strong>Caution.</strong> For rma.mv, the 3 December comparison builds the model with the variance components held at R&#x27;s estimates, so it checks the hat matrix itself but not the estimation of those components. The 27 November records disagreed about rma.mv hatvalues; they no longer stand behind this name.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.hatvalues(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.mv.html"><code>influence.rma.mv</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/influence.rma.mv.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html"><code>influence.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/influence.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/hatvalues.html"><code>hatvalues</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/influence.rma.uni.html"><code>influence.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>hatvalues.rma.mv</code>, <code>hatvalues.rma.uni</code>.</p>
<p>R help page: <a href="topics/influence.rma.uni.html"><code>influence.rma.uni</code></a> (translated for Python on this page). Also documented on: <a href="topics/influence.rma.mv.html"><code>influence.rma.mv</code></a>.</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
