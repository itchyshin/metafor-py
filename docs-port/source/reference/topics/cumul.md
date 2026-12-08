---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `cumul`

```{raw} html
<p class="rd-title">Cumulative Meta-Analysis for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="cumul.html"><code>cumul</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/cumul.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>cumul</code>, <code>cumul.rma.uni</code>, <code>cumul.rma.mh</code>, <code>cumul.rma.peto</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../cumul.html"><code>cumul</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma object (R class c(&quot;list.rma&quot;,&quot;cumul.rma&quot;)); attributes use R&#x27;s names with &#x27;.&#x27; replaced by &#x27;_&#x27; (ci_lb), and obj[&quot;ci.lb&quot;] also works. When the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval. The object prints like R&#x27;s print.list.rma; as_data_frame gives a data frame; forest() draws a cumulative forest plot and plot_cumul offers a different visualization.</p><h4 class="py-notes-h">Examples</h4><p>R&#x27;s subset=-2 is written as a boolean mask (np.arange(13) != 1) because integer subsets are 0-based in Python.</p></div>
```

## Description

```{raw} html
<p>Function to carry out a &#x27;cumulative meta-analysis&#x27;, by repeatedly fitting the specified model adding one estimate at a time.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None,
    progbar=False, **ddd
)
# S3 method for class 'rma.uni'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None,
    progbar=False, **ddd
)
# S3 method for class 'rma.mh'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None,
    progbar=False, **ddd
)
# S3 method for class 'rma.peto'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None,
    progbar=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;rma.uni&quot;, &quot;rma.mh&quot;, or &quot;rma.peto&quot;.<br><span class="small">Python: An RmaUni (no moderators), RmaMh or RmaPeto object.</span></td></tr><tr data-args="order" data-r="order"><td><code>order</code></td><td><code>order</code></td><td><code>None</code></td><td>Optional argument to specify a variable based on which the estimates will be ordered for the cumulative meta-analysis.<br><span class="small">Python: A list or array of the same length as the original data (for example dat[&quot;year&quot;]).</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional argument to specify a function to transform the model coefficients and interval bounds (e.g., transf=exp). If unspecified, no transformation is used.<br><span class="small">Python: A callable, for example np.exp.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function specified under transf.</td></tr><tr data-args="collapse" data-r="collapse"><td><code>collapse</code></td><td><code>collapse</code></td><td><code>False</code></td><td>Logical to specify whether estimates with the same value of the order variable should be added simultaneously (the default is False).</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> Logical to specify whether a progress bar should be shown (the default is False).<br><span class="small">Python: Not available in Python yet; no progress bar is shown.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; the extra arguments are listed below as named keywords.</span></td></tr><tr data-args="decreasing" data-r="..."><td><code>decreasing</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>decreasing</code>).</strong> Sort the order variable in decreasing instead of increasing order (passed through ... in R).</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>A cumulative meta-analysis describes the accumulation of evidence (e.g., about the effectiveness of a particular treatment or intervention) as the effect sizes estimates are added to the analysis in (typically) chronological order (Chalmers &amp; Lau, 1993; Lau et al., 1995). Therefore, given $k$ estimates, we conduct $k$ meta-analyses, first only including the first estimate, then including the first and second estimate, then estimates 1 through 3, and so on, until all $k$ estimates are included.</p><p>For models fitted with rma_uni, the model must be a model without moderators (i.e., either an equal- or a random-effects model).</p><p>If argument order is not specified, the estimates are added according to their order in the original dataset.</p><p>When a variable is specified for order, the variable is assumed to be of the same length as the original dataset that was used in the model fitting. Any subsetting and removal of rows with missing values that was applied during the model fitting is also automatically applied to the variable specified via the order argument.</p><p>By default, estimates are added one at a time. However, if a variable is specified for the order argument and collapse is true, then estimates with the same value of the order variable are added simultaneously.</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;list.rma&quot;,&quot;cumul.rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>k</code></td><td><code>k</code></td><td>number of estimates included in the analysis.</td></tr><tr><td><code>estimate</code></td><td><code>estimate</code></td><td>the pooled estimates.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard errors.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>corresponding test statistics.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bounds of the confidence intervals.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bounds of the confidence intervals.</td></tr><tr><td><code>Q</code></td><td><code>Q</code></td><td>test statistics for the test of heterogeneity.</td></tr><tr><td><code>Qp</code></td><td><code>Qp</code></td><td>corresponding p-values.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>estimated amount of heterogeneity (only for random-effects models).</td></tr><tr><td><code>I2</code></td><td><code>I2</code></td><td>values of $I^2$.</td></tr><tr><td><code>H2</code></td><td><code>H2</code></td><td>values of $H^2$.</td></tr><tr><td><code>order</code></td><td><code>order</code></td><td>values of the order variable (if specified).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>other arguments.</td></tr></tbody></table><p>When the model was fitted with <code>test=&quot;t&quot;</code>, <code>test=&quot;knha&quot;</code>, <code>test=&quot;hksj&quot;</code>, or <code>test=&quot;adhoc&quot;</code>, then <code>zval</code> is called <code>tval</code> in the object that is returned by the function.</p><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function. A forest plot showing the results from the cumulative meta-analysis can be obtained with <code>forest</code>. Alternatively, <code>plot</code> can also be used to visualize the results.</p>
```

## Note

```{raw} html
<p>When using the transf option, the transformation is applied to the pooled estimates and the corresponding interval bounds. The standard errors are then set equal to missing (NaN) and are omitted from the printed output.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Chalmers, T. C., &amp; Lau, J. (1993). Meta-analytic stimulus for changes in clinical trials. Statistical Methods in Medical Research, 2(2), 161-172. <a href="https://doi.org/10.1177/096228029300200204">https://doi.org/10.1177/096228029300200204</a></li><li>Lau, J., Schmid, C. H., &amp; Chalmers, T. C. (1995). Cumulative meta-analysis of clinical trials builds evidence for exemplary medical care. Journal of Clinical Epidemiology, 48(1), 45-57. <a href="https://doi.org/10.1016/0895-4356(94)00106-z">https://doi.org/10.1016/0895-4356(94)00106-z</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="forest.cumul.rma.html"><code>forest.cumul.rma</code></a>: forest plot of a cumulative meta-analysis</li><li><a href="../plot_cumul.html"><code>plot_cumul</code></a>: plot the results of a cumulative meta-analysis</li><li><a href="../leave1out.html"><code>leave1out</code></a>: refit the model leaving out one study at a time</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/cumul.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
slab = [str(a) + ", " + str(int(y)) for a, y in zip(bcg["author"], bcg["year"])]
year = bcg["year"]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)

### fit random-effects model
res = rma("yi", "vi", data=dat, digits=3)

### cumulative meta-analysis (in the order of publication year)
print(cumul(res, order=year))
print(cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
print(cumul(res, order=year, transf=np.exp, collapse=True))

### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab, digits=3)

### cumulative meta-analysis
print(cumul(res, order=year))
print(cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
print(cumul(res, order=year, transf=np.exp, collapse=True))

### meta-analysis of the (log) odds ratios using Peto's method
res = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab, digits=3)

### cumulative meta-analysis
print(cumul(res, order=year))
print(cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
print(cumul(res, order=year, transf=np.exp, collapse=True))

### make the first log risk ratio missing and fit the model without study 2;
### then the variable specified via 'order' should still be of the same length
### as the original dataset; subsetting and removal of studies with missing
### values is automatically done by the cumul() function
yi = np.array(dat["yi"], dtype=float); yi[0] = np.nan
dat["yi"] = yi

# R: subset=-2 (drop study 2).  A logical mask is used here; numeric subsets are 1-based, as in R.
res = rma("yi", "vi", data=dat, subset=np.arange(13) != 1, digits=3)
print(cumul(res, transf=np.exp, order=year))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (250 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year))</code></p><pre class="out">                            k estimate    se   zval  pval  ci.lb  ci.ub       Q 
Aronson, 1948               1   -0.889 0.571 -1.559 0.119 -2.008  0.229   0.000 
Ferguson &amp; Simes, 1949      2   -1.325 0.349 -3.797 0.000 -2.009 -0.641   0.931 
Stein &amp; Aronson, 1953       3   -0.972 0.245 -3.960 0.000 -1.453 -0.491   3.188 
Rosenthal et al, 1960       4   -1.001 0.222 -4.504 0.000 -1.437 -0.565   3.861 
Rosenthal et al, 1961       5   -1.101 0.200 -5.516 0.000 -1.493 -0.710   7.642 
Coetzee &amp; Berjak, 1968      6   -0.973 0.188 -5.188 0.000 -1.341 -0.606  10.185 
Comstock &amp; Webster, 1969    7   -0.901 0.191 -4.725 0.000 -1.275 -0.527  13.212 
Frimodt-Moller et al, 1973  8   -0.789 0.197 -4.004 0.000 -1.175 -0.403  19.575 
Vandiviere et al, 1973      9   -0.866 0.196 -4.411 0.000 -1.250 -0.481  22.821 
Comstock et al, 1974       10   -0.785 0.180 -4.359 0.000 -1.138 -0.432  34.120 
Comstock et al, 1976       11   -0.708 0.178 -3.970 0.000 -1.058 -0.359  39.612 
Hart &amp; Sutherland, 1977    12   -0.795 0.180 -4.418 0.000 -1.147 -0.442  67.986 
TPT Madras, 1980           13   -0.715 0.180 -3.974 0.000 -1.067 -0.362 152.233 
                              Qp  tau2     I2     H2 
Aronson, 1948              1.000 0.000  0.000  1.000 
Ferguson &amp; Simes, 1949     0.334 0.000  0.000  1.000 
Stein &amp; Aronson, 1953      0.203 0.087 40.709  1.687 
Rosenthal et al, 1960      0.277 0.076 33.975  1.515 
Rosenthal et al, 1961      0.106 0.086 48.412  1.938 
Coetzee &amp; Berjak, 1968     0.070 0.105 60.001  2.500 
Comstock &amp; Webster, 1969   0.040 0.120 59.998  2.500 
Frimodt-Moller et al, 1973 0.007 0.178 72.390  3.622 
Vandiviere et al, 1973     0.004 0.202 73.506  3.775 
Comstock et al, 1974       0.000 0.201 81.403  5.377 
Comstock et al, 1976       0.000 0.228 83.011  5.886 
Hart &amp; Sutherland, 1977    0.000 0.273 87.031  7.711 
TPT Madras, 1980           0.000 0.313 92.221 12.856 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp))</code></p><pre class="out">                            k estimate   zval  pval ci.lb ci.ub       Q    Qp 
Aronson, 1948               1    0.411 -1.559 0.119 0.134 1.257   0.000 1.000 
Ferguson &amp; Simes, 1949      2    0.266 -3.797 0.000 0.134 0.527   0.931 0.334 
Stein &amp; Aronson, 1953       3    0.378 -3.960 0.000 0.234 0.612   3.188 0.203 
Rosenthal et al, 1960       4    0.367 -4.504 0.000 0.238 0.568   3.861 0.277 
Rosenthal et al, 1961       5    0.332 -5.516 0.000 0.225 0.492   7.642 0.106 
Coetzee &amp; Berjak, 1968      6    0.378 -5.188 0.000 0.262 0.546  10.185 0.070 
Comstock &amp; Webster, 1969    7    0.406 -4.725 0.000 0.279 0.590  13.212 0.040 
Frimodt-Moller et al, 1973  8    0.454 -4.004 0.000 0.309 0.669  19.575 0.007 
Vandiviere et al, 1973      9    0.421 -4.411 0.000 0.286 0.618  22.821 0.004 
Comstock et al, 1974       10    0.456 -4.359 0.000 0.320 0.649  34.120 0.000 
Comstock et al, 1976       11    0.493 -3.970 0.000 0.347 0.699  39.612 0.000 
Hart &amp; Sutherland, 1977    12    0.452 -4.418 0.000 0.317 0.643  67.986 0.000 
TPT Madras, 1980           13    0.489 -3.974 0.000 0.344 0.696 152.233 0.000 
                            tau2     I2     H2 
Aronson, 1948              0.000  0.000  1.000 
Ferguson &amp; Simes, 1949     0.000  0.000  1.000 
Stein &amp; Aronson, 1953      0.087 40.709  1.687 
Rosenthal et al, 1960      0.076 33.975  1.515 
Rosenthal et al, 1961      0.086 48.412  1.938 
Coetzee &amp; Berjak, 1968     0.105 60.001  2.500 
Comstock &amp; Webster, 1969   0.120 59.998  2.500 
Frimodt-Moller et al, 1973 0.178 72.390  3.622 
Vandiviere et al, 1973     0.202 73.506  3.775 
Comstock et al, 1974       0.201 81.403  5.377 
Comstock et al, 1976       0.228 83.011  5.886 
Hart &amp; Sutherland, 1977    0.273 87.031  7.711 
TPT Madras, 1980           0.313 92.221 12.856 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp, collapse=True))</code></p><pre class="out">      k estimate   zval  pval ci.lb ci.ub       Q    Qp  tau2     I2     H2 
1948  1    0.411 -1.559 0.119 0.134 1.257   0.000 1.000 0.000  0.000  1.000 
1949  2    0.266 -3.797 0.000 0.134 0.527   0.931 0.334 0.000  0.000  1.000 
1953  3    0.378 -3.960 0.000 0.234 0.612   3.188 0.203 0.087 40.709  1.687 
1960  4    0.367 -4.504 0.000 0.238 0.568   3.861 0.277 0.076 33.975  1.515 
1961  5    0.332 -5.516 0.000 0.225 0.492   7.642 0.106 0.086 48.412  1.938 
1968  6    0.378 -5.188 0.000 0.262 0.546  10.185 0.070 0.105 60.001  2.500 
1969  7    0.406 -4.725 0.000 0.279 0.590  13.212 0.040 0.120 59.998  2.500 
1973  9    0.421 -4.411 0.000 0.286 0.618  22.821 0.004 0.202 73.506  3.775 
1974 10    0.456 -4.359 0.000 0.320 0.649  34.120 0.000 0.201 81.403  5.377 
1976 11    0.493 -3.970 0.000 0.347 0.699  39.612 0.000 0.228 83.011  5.886 
1977 12    0.452 -4.418 0.000 0.317 0.643  67.986 0.000 0.273 87.031  7.711 
1980 13    0.489 -3.974 0.000 0.344 0.696 152.233 0.000 0.313 92.221 12.856 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year))</code></p><pre class="out">                            k estimate    se    zval  pval  ci.lb  ci.ub 
Aronson, 1948               1   -0.889 0.571  -1.559 0.119 -2.008  0.229 
Ferguson &amp; Simes, 1949      2   -1.352 0.346  -3.912 0.000 -2.029 -0.675 
Stein &amp; Aronson, 1953       3   -0.827 0.081 -10.237 0.000 -0.986 -0.669 
Rosenthal et al, 1960       4   -0.838 0.080 -10.449 0.000 -0.995 -0.681 
Rosenthal et al, 1961       5   -0.894 0.077 -11.625 0.000 -1.045 -0.743 
Coetzee &amp; Berjak, 1968      6   -0.851 0.073 -11.648 0.000 -0.994 -0.708 
Comstock &amp; Webster, 1969    7   -0.836 0.073 -11.528 0.000 -0.978 -0.694 
Frimodt-Moller et al, 1973  8   -0.774 0.069 -11.262 0.000 -0.909 -0.640 
Vandiviere et al, 1973      9   -0.790 0.068 -11.619 0.000 -0.923 -0.656 
Comstock et al, 1974       10   -0.666 0.058 -11.537 0.000 -0.779 -0.553 
Comstock et al, 1976       11   -0.635 0.056 -11.281 0.000 -0.745 -0.525 
Hart &amp; Sutherland, 1977    12   -0.776 0.052 -14.927 0.000 -0.878 -0.674 
TPT Madras, 1980           13   -0.454 0.039 -11.534 0.000 -0.531 -0.377 
                                 Q    Qp     I2     H2 
Aronson, 1948                0.000 1.000  0.000  1.000 
Ferguson &amp; Simes, 1949       0.937 0.333  0.000  0.937 
Stein &amp; Aronson, 1953        3.211 0.201 37.713  1.605 
Rosenthal et al, 1960        3.895 0.273 22.969  1.298 
Rosenthal et al, 1961        7.759 0.101 48.446  1.940 
Coetzee &amp; Berjak, 1968      10.266 0.068 51.296  2.053 
Comstock &amp; Webster, 1969    13.277 0.039 54.808  2.213 
Frimodt-Moller et al, 1973  19.613 0.006 64.309  2.802 
Vandiviere et al, 1973      22.844 0.004 64.980  2.856 
Comstock et al, 1974        34.138 0.000 73.636  3.793 
Comstock et al, 1976        39.623 0.000 74.762  3.962 
Hart &amp; Sutherland, 1977     68.376 0.000 83.913  6.216 
TPT Madras, 1980           152.568 0.000 92.135 12.714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp))</code></p><pre class="out">                            k estimate    zval  pval ci.lb ci.ub       Q    Qp 
Aronson, 1948               1    0.411  -1.559 0.119 0.134 1.257   0.000 1.000 
Ferguson &amp; Simes, 1949      2    0.259  -3.912 0.000 0.131 0.509   0.937 0.333 
Stein &amp; Aronson, 1953       3    0.437 -10.237 0.000 0.373 0.512   3.211 0.201 
Rosenthal et al, 1960       4    0.433 -10.449 0.000 0.370 0.506   3.895 0.273 
Rosenthal et al, 1961       5    0.409 -11.625 0.000 0.352 0.476   7.759 0.101 
Coetzee &amp; Berjak, 1968      6    0.427 -11.648 0.000 0.370 0.493  10.266 0.068 
Comstock &amp; Webster, 1969    7    0.434 -11.528 0.000 0.376 0.500  13.277 0.039 
Frimodt-Moller et al, 1973  8    0.461 -11.262 0.000 0.403 0.527  19.613 0.006 
Vandiviere et al, 1973      9    0.454 -11.619 0.000 0.397 0.519  22.844 0.004 
Comstock et al, 1974       10    0.514 -11.537 0.000 0.459 0.575  34.138 0.000 
Comstock et al, 1976       11    0.530 -11.281 0.000 0.475 0.592  39.623 0.000 
Hart &amp; Sutherland, 1977    12    0.460 -14.927 0.000 0.416 0.510  68.376 0.000 
TPT Madras, 1980           13    0.635 -11.534 0.000 0.588 0.686 152.568 0.000 
                               I2     H2 
Aronson, 1948               0.000  1.000 
Ferguson &amp; Simes, 1949      0.000  0.937 
Stein &amp; Aronson, 1953      37.713  1.605 
Rosenthal et al, 1960      22.969  1.298 
Rosenthal et al, 1961      48.446  1.940 
Coetzee &amp; Berjak, 1968     51.296  2.053 
Comstock &amp; Webster, 1969   54.808  2.213 
Frimodt-Moller et al, 1973 64.309  2.802 
Vandiviere et al, 1973     64.980  2.856 
Comstock et al, 1974       73.636  3.793 
Comstock et al, 1976       74.762  3.962 
Hart &amp; Sutherland, 1977    83.913  6.216 
TPT Madras, 1980           92.135 12.714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp, collapse=True))</code></p><pre class="out">      k estimate    zval  pval ci.lb ci.ub       Q    Qp     I2     H2 
1948  1    0.411  -1.559 0.119 0.134 1.257   0.000 1.000  0.000  1.000 
1949  2    0.259  -3.912 0.000 0.131 0.509   0.937 0.333  0.000  0.937 
1953  3    0.437 -10.237 0.000 0.373 0.512   3.211 0.201 37.713  1.605 
1960  4    0.433 -10.449 0.000 0.370 0.506   3.895 0.273 22.969  1.298 
1961  5    0.409 -11.625 0.000 0.352 0.476   7.759 0.101 48.446  1.940 
1968  6    0.427 -11.648 0.000 0.370 0.493  10.266 0.068 51.296  2.053 
1969  7    0.434 -11.528 0.000 0.376 0.500  13.277 0.039 54.808  2.213 
1973  9    0.454 -11.619 0.000 0.397 0.519  22.844 0.004 64.980  2.856 
1974 10    0.514 -11.537 0.000 0.459 0.575  34.138 0.000 73.636  3.793 
1976 11    0.530 -11.281 0.000 0.475 0.592  39.623 0.000 74.762  3.962 
1977 12    0.460 -14.927 0.000 0.416 0.510  68.376 0.000 83.913  6.216 
1980 13    0.635 -11.534 0.000 0.588 0.686 152.568 0.000 92.135 12.714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year))</code></p><pre class="out">                            k estimate    se    zval  pval  ci.lb  ci.ub 
Aronson, 1948               1   -0.860 0.532  -1.618 0.106 -1.903  0.182 
Ferguson &amp; Simes, 1949      2   -1.240 0.291  -4.259 0.000 -1.811 -0.669 
Stein &amp; Aronson, 1953       3   -0.957 0.090 -10.669 0.000 -1.133 -0.781 
Rosenthal et al, 1960       4   -0.964 0.089 -10.895 0.000 -1.138 -0.791 
Rosenthal et al, 1961       5   -1.000 0.082 -12.156 0.000 -1.162 -0.839 
Coetzee &amp; Berjak, 1968      6   -0.941 0.078 -12.126 0.000 -1.093 -0.789 
Comstock &amp; Webster, 1969    7   -0.925 0.077 -11.987 0.000 -1.076 -0.773 
Frimodt-Moller et al, 1973  8   -0.850 0.073 -11.652 0.000 -0.993 -0.707 
Vandiviere et al, 1973      9   -0.871 0.072 -12.030 0.000 -1.013 -0.729 
Comstock et al, 1974       10   -0.727 0.061 -11.827 0.000 -0.847 -0.606 
Comstock et al, 1976       11   -0.691 0.060 -11.542 0.000 -0.809 -0.574 
Hart &amp; Sutherland, 1977    12   -0.816 0.053 -15.384 0.000 -0.920 -0.712 
TPT Madras, 1980           13   -0.474 0.041 -11.669 0.000 -0.554 -0.395 
                                 Q    Qp     I2     H2 
Aronson, 1948                0.000 1.000  0.000  1.000 
Ferguson &amp; Simes, 1949       0.728 0.394  0.000  0.728 
Stein &amp; Aronson, 1953        1.772 0.412  0.000  0.886 
Rosenthal et al, 1960        2.015 0.569  0.000  0.672 
Rosenthal et al, 1961        3.243 0.518  0.000  0.811 
Coetzee &amp; Berjak, 1968       7.934 0.160 36.981  1.587 
Comstock &amp; Webster, 1969    11.673 0.070 48.599  1.945 
Frimodt-Moller et al, 1973  20.536 0.005 65.913  2.934 
Vandiviere et al, 1973      26.116 0.001 69.367  3.264 
Comstock et al, 1974        40.319 0.000 77.678  4.480 
Comstock et al, 1976        46.997 0.000 78.722  4.700 
Hart &amp; Sutherland, 1977     67.184 0.000 83.627  6.108 
TPT Madras, 1980           167.730 0.000 92.846 13.978 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp))</code></p><pre class="out">                            k estimate    zval  pval ci.lb ci.ub       Q    Qp 
Aronson, 1948               1    0.423  -1.618 0.106 0.149 1.200   0.000 1.000 
Ferguson &amp; Simes, 1949      2    0.289  -4.259 0.000 0.164 0.512   0.728 0.394 
Stein &amp; Aronson, 1953       3    0.384 -10.669 0.000 0.322 0.458   1.772 0.412 
Rosenthal et al, 1960       4    0.381 -10.895 0.000 0.321 0.454   2.015 0.569 
Rosenthal et al, 1961       5    0.368 -12.156 0.000 0.313 0.432   3.243 0.518 
Coetzee &amp; Berjak, 1968      6    0.390 -12.126 0.000 0.335 0.454   7.934 0.160 
Comstock &amp; Webster, 1969    7    0.397 -11.987 0.000 0.341 0.461  11.673 0.070 
Frimodt-Moller et al, 1973  8    0.427 -11.652 0.000 0.370 0.493  20.536 0.005 
Vandiviere et al, 1973      9    0.418 -12.030 0.000 0.363 0.482  26.116 0.001 
Comstock et al, 1974       10    0.483 -11.827 0.000 0.429 0.545  40.319 0.000 
Comstock et al, 1976       11    0.501 -11.542 0.000 0.445 0.563  46.997 0.000 
Hart &amp; Sutherland, 1977    12    0.442 -15.384 0.000 0.398 0.491  67.184 0.000 
TPT Madras, 1980           13    0.622 -11.669 0.000 0.575 0.674 167.730 0.000 
                               I2     H2 
Aronson, 1948               0.000  1.000 
Ferguson &amp; Simes, 1949      0.000  0.728 
Stein &amp; Aronson, 1953       0.000  0.886 
Rosenthal et al, 1960       0.000  0.672 
Rosenthal et al, 1961       0.000  0.811 
Coetzee &amp; Berjak, 1968     36.981  1.587 
Comstock &amp; Webster, 1969   48.599  1.945 
Frimodt-Moller et al, 1973 65.913  2.934 
Vandiviere et al, 1973     69.367  3.264 
Comstock et al, 1974       77.678  4.480 
Comstock et al, 1976       78.722  4.700 
Hart &amp; Sutherland, 1977    83.627  6.108 
TPT Madras, 1980           92.846 13.978 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, order=year, transf=np.exp, collapse=True))</code></p><pre class="out">      k estimate    zval  pval ci.lb ci.ub       Q    Qp     I2     H2 
1948  1    0.423  -1.618 0.106 0.149 1.200   0.000 1.000  0.000  1.000 
1949  2    0.289  -4.259 0.000 0.164 0.512   0.728 0.394  0.000  0.728 
1953  3    0.384 -10.669 0.000 0.322 0.458   1.772 0.412  0.000  0.886 
1960  4    0.381 -10.895 0.000 0.321 0.454   2.015 0.569  0.000  0.672 
1961  5    0.368 -12.156 0.000 0.313 0.432   3.243 0.518  0.000  0.811 
1968  6    0.390 -12.126 0.000 0.335 0.454   7.934 0.160 36.981  1.587 
1969  7    0.397 -11.987 0.000 0.341 0.461  11.673 0.070 48.599  1.945 
1973  9    0.418 -12.030 0.000 0.363 0.482  26.116 0.001 69.367  3.264 
1974 10    0.483 -11.827 0.000 0.429 0.545  40.319 0.000 77.678  4.480 
1976 11    0.501 -11.542 0.000 0.445 0.563  46.997 0.000 78.722  4.700 
1977 12    0.442 -15.384 0.000 0.398 0.491  67.184 0.000 83.627  6.108 
1980 13    0.622 -11.669 0.000 0.575 0.674 167.730 0.000 92.846 13.978 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(cumul(res, transf=np.exp, order=year))</code></p><pre class="out">                            k estimate   zval  pval ci.lb ci.ub       Q    Qp 
Stein &amp; Aronson, 1953       1    0.456 -9.460 0.000 0.387 0.536   0.000 1.000 
Rosenthal et al, 1960       2    0.451 -9.650 0.000 0.384 0.531   0.748 0.387 
Rosenthal et al, 1961       3    0.350 -4.321 0.000 0.218 0.564   4.905 0.086 
Coetzee &amp; Berjak, 1968      4    0.410 -4.268 0.000 0.272 0.617   7.149 0.067 
Comstock &amp; Webster, 1969    5    0.448 -3.670 0.000 0.292 0.688  10.067 0.039 
Frimodt-Moller et al, 1973  6    0.507 -3.167 0.002 0.334 0.772  15.924 0.007 
Vandiviere et al, 1973      7    0.458 -3.554 0.000 0.298 0.705  19.344 0.004 
Comstock et al, 1974        8    0.497 -3.680 0.000 0.342 0.721  29.434 0.000 
Comstock et al, 1976        9    0.539 -3.344 0.001 0.375 0.774  34.595 0.000 
Hart &amp; Sutherland, 1977    10    0.484 -3.729 0.000 0.330 0.708  64.205 0.000 
TPT Madras, 1980           11    0.526 -3.358 0.001 0.362 0.765 144.639 0.000 
                            tau2     I2     H2 
Stein &amp; Aronson, 1953      0.000  0.000  1.000 
Rosenthal et al, 1960      0.000  0.000  1.000 
Rosenthal et al, 1961      0.101 59.691  2.481 
Coetzee &amp; Berjak, 1968     0.103 66.811  3.013 
Comstock &amp; Webster, 1969   0.130 66.725  3.005 
Frimodt-Moller et al, 1973 0.170 75.563  4.092 
Vandiviere et al, 1973     0.213 77.609  4.466 
Comstock et al, 1974       0.188 83.286  5.983 
Comstock et al, 1976       0.208 84.088  6.284 
Hart &amp; Sutherland, 1977    0.283 89.108  9.181 
TPT Madras, 1980           0.314 93.304 14.935 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/cumul.html#examples">the examples of the R help page <code>cumul</code></a>.</p>
```
