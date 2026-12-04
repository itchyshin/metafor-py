```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `influence`

```{raw} html
<p class="rd-title sig-summary">Model Diagnostics for &#x27;rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.influence(</span><span class="sig-l">    x, btt=None, digits=None, measure=&quot;all&quot;, na_action=None, progbar=False,</span><span class="sig-l">    time=False, code1=None, code2=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L955-L1159">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html"><code>influence.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/influence.html">plot page <code>influence</code></a>. Worked example: <a href="../analyses/influence.html">influence diagnostics</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Leave-one-out influence diagnostics for a model fitted with ``rma_uni``.

For each study, the model is refitted without that study and several diagnostics are computed: the externally
standardized residual, DFFITS, Cook&#x27;s distance, the covariance ratio, the leave-one-out amount of residual
heterogeneity (tau^2) and heterogeneity test statistic (QE), DFBETAS, the hat value and the weight (in percent).
R: ``influence()``.

Parameters
----------
x : RmaUni
    A fitted model from :func:`rma_uni`.
btt : int, array_like or str, optional
    Which model coefficients are used when computing Cook&#x27;s distance and the covariance ratio. If None, all
    coefficients are used.
digits : int, optional
    Number of decimal places for printing. If None, the value stored in ``x`` is used.
measure : str, default &quot;all&quot;
    &quot;all&quot; returns the full result. &quot;rstudent&quot;, &quot;cooks.distance&quot; or &quot;dfbetas&quot; return only that diagnostic
    (this is how :func:`rstudent`, :func:`cooks_distance` and :func:`dfbetas` call it).
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value the model was fitted with (``na_action`` of the fitting function, &quot;na.omit&quot; unless given).
progbar : bool, default False
    Whether a text progress bar is shown on standard output while the k leave-one-out models are fitted.
time : bool, default False
    Whether the elapsed time is printed when the function finishes, in R&#x27;s format (a blank line, then
    ``Processing time: 0 hours, 0 minutes, 0.1 seconds``).
code1, code2 : str, optional
    Python code (as a string) run once before the leave-one-out loop (``code1``) and at the start of every
    pass of the loop (``code2``), for debugging and tracing, as in R&#x27;s ``influence()``. Both run in one
    shared namespace that holds ``x``, ``k`` (number of studies), ``i`` (number of the study being deleted,
    counted from 1 as in R; in ``code1`` it is 0) and ``np``.
**ddd
    Any other argument is disregarded with a warning, as R does with unknown arguments in ``...``.

Returns
-------
ListRma
    Fields ``inf`` (a ListRma with ``rstudent``, ``dffits``, ``cook_d``, ``cov_r``, ``tau2_del``, ``QE_del``,
    ``hat``, ``weight``, ``inf`` (an asterisk for influential cases) and ``slab``), ``dfbs`` (a ListRma with the
    DFBETAS values, one column per coefficient), ``is_infl`` (1 for influential cases, 0 otherwise, NaN if
    undetermined), ``ids``, ``not_na``, ``tau2``, ``QE``, ``k``, ``p``, ``m`` and ``digits``.

Raises
------
ValueError
    If ``x`` is not an :func:`rma_uni` fit (or is a location-scale model), or has only one study.

Notes
-----
A case counts as influential if at least one of these holds: the absolute DFFITS value exceeds
``3 * sqrt(p / (k - p))``; the lower tail area of a chi-square distribution with p degrees of freedom cut off
by Cook&#x27;s distance exceeds 50%; the hat value exceeds ``3 * p / k``; or any DFBETAS value exceeds 1. These
cut-offs are somewhat arbitrary, so use substantive judgment.

The model is refitted k times, which can take a moment for large k. If the model cannot be fitted after a
deletion, that case gets NaN.

References
----------
Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. *Research
Synthesis Methods*, 1(2), 112-125.

See Also
--------
rstudent, cooks_distance, dfbetas, hatvalues, leave1out

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; infl = mf.influence(res)
&gt;&gt;&gt; np.round(infl.inf.cook_d, 3)
array([0.047, 0.152, 0.294, 0.036, 0.211, 0.193, 0.011])
&gt;&gt;&gt; np.round(infl.inf.hat, 4)
array([0.1464, 0.1114, 0.1738, 0.1265, 0.0819, 0.2137, 0.1464])
&gt;&gt;&gt; infl.is_infl.tolist()
[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>influence returns a ListRma (R class &quot;infl.rma.uni&quot;) with the components below; render_infl returns the printed text. cooks_distance returns a numpy array with one Cook&#x27;s distance per study, dfbetas a ListRma with one column per coefficient, and hatvalues a numpy array (or the hat matrix for type=&quot;matrix&quot;). The results are plotted with plot_infl.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>is_infl</code></td><td><code>is.infl</code></td><td>1 for influential cases, 0 otherwise (NaN if undetermined).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>Leave-one-out diagnostics, Cook&#x27;s distances, DFBETAS and hat values for a meta-regression of the BCG data on ablat and year.</p></div>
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
    x, cluster=None, reestimate=True, btt=None, na_action=None, progbar=False
)
# S3 method for class 'rma.uni'
dfbetas(x, cluster=None, reestimate=True, na_action=None)
# S3 method for class 'rma.uni'
hatvalues(x, type="diagonal", na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="model"><td><code>x</code></td><td><code>model</code></td><td><code>required</code></td><td>a fitted model from rma_uni (RmaUni).<br><span class="small">Python: R calls this argument model; here it is the first positional argument x.</span></td></tr><tr data-args="" data-r="x"><td><em>not an argument of influence</em></td><td><code>x</code></td><td><code>n/a</code></td><td>the result of influence() (for render_infl).<br><span class="small">Python: taken by <a href="render_infl.html"><code>render_infl</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown.<br><span class="small">Python: No progress bar is shown in Python yet, and the exported functions do not accept this argument.</span></td></tr><tr data-args="" data-r="infonly"><td><em>not an argument of influence</em></td><td><code>infonly</code></td><td><code>n/a</code></td><td>logical to specify whether only the influential cases should be printed.<br><span class="small">Python: taken by <a href="render_infl.html"><code>render_infl</code></a> (<code>infonly</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="type"><td><em>not an argument of influence</em></td><td><code>type</code></td><td><code>n/a</code></td><td>character string to specify whether only the diagonal of the hat matrix (&quot;diagonal&quot;) or the entire hat matrix (&quot;matrix&quot;) should be returned (for hatvalues).<br><span class="small">Python: taken by <a href="hatvalues.html"><code>hatvalues</code></a> (<code>type</code>, default <code>&quot;diagonal&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span><br><span class="small">Python: also accepted here: <code>cluster, reestimate</code> (Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.)</span></td></tr><tr data-args="btt" data-r=""><td><code>btt</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Which model coefficients are used when computing Cook&#x27;s distance and the covariance ratio (influence and cooks_distance). If not given, all coefficients are used.</td></tr><tr data-args="measure" data-r=""><td><code>measure</code></td><td><em>not in R</em></td><td><code>&quot;all&quot;</code></td><td><strong>Python only.</strong> &quot;all&quot; returns the full result; &quot;rstudent&quot;, &quot;cooks.distance&quot; or &quot;dfbetas&quot; return only that diagnostic (this is how rstudent, cooks_distance and dfbetas call influence).</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>cluster</code><br><em>not an argument of influence</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.<br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>cluster</code>, default <code>None</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>cluster</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>reestimate</code><br><em>not an argument of influence</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Accepted by cooks_distance and dfbetas only (not by influence); used for rma_mv fits (see influence.rma.mv) and ignored for rma_uni fits.<br><span class="small">Python: taken by <a href="cooks_distance.html"><code>cooks_distance</code></a> (<code>reestimate</code>, default <code>True</code>), <a href="dfbetas.html"><code>dfbetas</code></a> (<code>reestimate</code>, default <code>True</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

$inf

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
13 -0.8276  0.6269  0.8279 

[3.47638699e-02 6.19563707e-02 1.25031923e-02 7.31791407e+00
 3.23697384e-03 7.20524896e-01 4.17263935e-01 1.89852980e-01
 2.37229291e-02 1.46959602e-01 5.23279506e-03 4.69153992e-02
 4.99370066e-01]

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
13 -0.8276  0.6269  0.8279 

[0.1725007  0.23668273 0.04870101 0.80821407 0.24826116 0.40606407
 0.07657599 0.36274386 0.10304034 0.13102564 0.22140605 0.02353859
 0.1612458 ]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html#examples">the examples of the R help page <code>influence.rma.uni</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;influence family: hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul&quot;, matched: 409 of 446 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>influence family: hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul</dd>
<dt>R reference cases</dt><dd>446</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>409 of the 446 R cases matched, 37 did not; 61 of the 446 are R errors, which Python also raised with the same text in 57; largest relative gap among passing value cases 7.3e-11 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>rma_mv with reestimate=TRUE (20 cases): each refit is optimised by <code>metafor</code> for Python&#x27;s own optimiser, gaps up to 1.2e-5 absolute and 3.1e-3 relative. rma_uni with the uncentred year moderator (7 cases): differences up to 6.4e-9 absolute, consistent with a badly conditioned X&#x27;WX. rma_mv kon_mods with reestimate=FALSE (6 cases): up to 5.7e-11 absolute. na.fail error text with hatvalues and weights type=matrix (4 cases): R wraps the message, Python does not.</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">No per-case tolerance override (the 27 November suites had overrides up to 1e-4). </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</dd>
<dt>R reference cases</dt><dd>47</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>47 of the 47 R cases matched, 0 did not; 1 of the 47 are R errors, which Python also raised with the same text in 1 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">3 to 5 cases per function on three data sets (bcg, hackshaw1998, egger2001). Counted apart from the influence and bias groups. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#influence">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.influence(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html"><code>influence.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/influence.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/influence.html"><code>influence</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/influence.rma.uni.html"><code>influence.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>influence.rma.uni</code>.</p>
<p>R help page: <a href="topics/influence.rma.uni.html"><code>influence.rma.uni</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
