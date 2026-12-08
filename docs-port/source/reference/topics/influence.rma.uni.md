---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `influence.rma.uni`

```{raw} html
<p class="rd-title">Model Diagnostics for &#x27;rma.uni&#x27; Objects</p><p class="small">R help page <a href="influence.rma.uni.html"><code>influence.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>influence.rma.uni</code>, <code>print.infl.rma.uni</code>, <code>cooks.distance.rma.uni</code>, <code>dfbetas.rma.uni</code>, <code>hatvalues.rma.uni</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../cooks_distance.html"><code>cooks_distance</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../hatvalues.html"><code>hatvalues</code></a> <span class="badge ok" title="Measured, 1 case set aside">Measured, 1 case set aside</span></li><li><a href="../influence.html"><code>influence</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../dfbetas.html"><code>dfbetas</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../render_infl.html"><code>render_infl</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>influence returns a ListRma (R class &quot;infl.rma.uni&quot;) with the components below; render_infl returns the printed text. cooks_distance returns a numpy array with one Cook&#x27;s distance per study, dfbetas a ListRma with one column per coefficient, and hatvalues a numpy array (or the hat matrix for type=&quot;matrix&quot;). The results are plotted with plot_infl.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>is_infl</code></td><td><code>is.infl</code></td><td>1 for influential cases, 0 otherwise (NaN if undetermined).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>Leave-one-out diagnostics, Cook&#x27;s distances, DFBETAS and hat values for a meta-regression of the BCG data on ablat and year.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="model"><td><code>x</code></td><td><code>model</code></td><td><code>required</code></td><td>a fitted model from rma_uni (RmaUni).<br><span class="small">Python: R calls this argument model; here it is the first positional argument x.</span></td></tr><tr data-args="" data-r="x"><td><em>not available</em></td><td><code>x</code></td><td><code>n/a</code></td><td>the result of influence() (for render_infl).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown.<br><span class="small">Python: No progress bar is shown in Python yet, and the exported functions do not accept this argument.</span></td></tr><tr data-args="infonly" data-r="infonly"><td><code>infonly</code></td><td><code>infonly</code></td><td><code>False</code></td><td>logical to specify whether only the influential cases should be printed.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;diagonal&quot;</code></td><td>character string to specify whether only the diagonal of the hat matrix (&quot;diagonal&quot;) or the entire hat matrix (&quot;matrix&quot;) should be returned (for hatvalues).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span></td></tr><tr data-args="cluster" data-r=""><td><code>cluster</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.</td></tr><tr data-args="reestimate" data-r=""><td><code>reestimate</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.</td></tr><tr data-args="btt" data-r=""><td><code>btt</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Which model coefficients are used when computing Cook&#x27;s distance and the covariance ratio (influence and cooks_distance). If not given, all coefficients are used.</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="parallel" data-r=""><td><code>parallel</code></td><td><em>not in R</em></td><td><code>&quot;no&quot;</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="ncpus" data-r=""><td><code>ncpus</code></td><td><em>not in R</em></td><td><code>1</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="cl" data-r=""><td><code>cl</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="measure" data-r=""><td><code>measure</code></td><td><em>not in R</em></td><td><code>&quot;all&quot;</code></td><td><strong>Python only.</strong> &quot;all&quot; returns the full result; &quot;rstudent&quot;, &quot;cooks.distance&quot; or &quot;dfbetas&quot; return only that diagnostic (this is how rstudent, cooks_distance and dfbetas call influence).</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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
<ul class="see-also"><li><a href="../plot_infl.html"><code>plot_infl</code></a>: plot the case diagnostics</li><li><a href="../rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li><li><a href="../weights.html"><code>weights</code></a>: the weight each study gets in the model</li><li><a href="influence.rma.mv.html"><code>influence.rma.mv</code></a>: case diagnostics for models fitted with rma_mv</li></ul>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html#examples">the examples of the R help page <code>influence.rma.uni</code></a>.</p>
```
