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
    decreasing=False, na_action=None, time=False, code1=None, code2=None
)
# S3 method for class 'rma.uni'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None
)
# S3 method for class 'rma.mh'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None
)
# S3 method for class 'rma.peto'
cumul(
    x, order=None, digits=None, transf=None, targs=None, collapse=False,
    decreasing=False, na_action=None, time=False, code1=None, code2=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;rma.uni&quot;, &quot;rma.mh&quot;, or &quot;rma.peto&quot;.<br><span class="small">Python: An RmaUni (no moderators), RmaMh or RmaPeto object.</span></td></tr><tr data-args="order" data-r="order"><td><code>order</code></td><td><code>order</code></td><td><code>None</code></td><td>Optional argument to specify a variable based on which the estimates will be ordered for the cumulative meta-analysis.<br><span class="small">Python: A list or array of the same length as the original data (for example dat[&quot;year&quot;]).</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional argument to specify a function to transform the model coefficients and interval bounds (e.g., transf=exp). If unspecified, no transformation is used.<br><span class="small">Python: A callable, for example np.exp.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function specified under transf.</td></tr><tr data-args="collapse" data-r="collapse"><td><code>collapse</code></td><td><code>collapse</code></td><td><code>False</code></td><td>Logical to specify whether estimates with the same value of the order variable should be added simultaneously (the default is False).</td></tr><tr data-args="" data-r="progbar"><td><em>not available</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Logical to specify whether a progress bar should be shown (the default is False).<br><span class="small">Python: Not available in Python yet; no progress bar is shown.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; the extra arguments are listed below as named keywords.</span></td></tr><tr data-args="decreasing" data-r="..."><td><code>decreasing</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>decreasing</code>).</strong> Sort the order variable in decreasing instead of increasing order (passed through ... in R).</td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from options(na.action)).</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


                            k estimate    se   zval  pval  ci.lb  ci.ub       Q 
Aronson, 1948               1   -0.889 0.571 -1.559 0.119 -2.008  0.229   0.000 
Ferguson & Simes, 1949      2   -1.325 0.349 -3.797 0.000 -2.009 -0.641   0.931 
Stein & Aronson, 1953       3   -0.972 0.245 -3.960 0.000 -1.453 -0.491   3.188 
Rosenthal et al, 1960       4   -1.001 0.222 -4.504 0.000 -1.437 -0.565   3.861 
Rosenthal et al, 1961       5   -1.101 0.200 -5.516 0.000 -1.493 -0.710   7.642 
Coetzee & Berjak, 1968      6   -0.973 0.188 -5.188 0.000 -1.341 -0.606  10.185 
Comstock & Webster, 1969    7   -0.901 0.191 -4.725 0.000 -1.275 -0.527  13.212 
Frimodt-Moller et al, 1973  8   -0.789 0.197 -4.004 0.000 -1.175 -0.403  19.575 
Vandiviere et al, 1973      9   -0.866 0.196 -4.411 0.000 -1.250 -0.481  22.821 
Comstock et al, 1974       10   -0.785 0.180 -4.359 0.000 -1.138 -0.432  34.120 
Comstock et al, 1976       11   -0.708 0.178 -3.970 0.000 -1.058 -0.359  39.612 
Hart & Sutherland, 1977    12   -0.795 0.180 -4.418 0.000 -1.147 -0.442  67.986 
TPT Madras, 1980           13   -0.715 0.180 -3.974 0.000 -1.067 -0.362 152.233 
                              Qp  tau2     I2     H2 
Aronson, 1948              1.000 0.000  0.000  1.000 
Ferguson & Simes, 1949     0.334 0.000  0.000  1.000 
Stein & Aronson, 1953      0.203 0.087 40.709  1.687 
Rosenthal et al, 1960      0.277 0.076 33.975  1.515 
Rosenthal et al, 1961      0.106 0.086 48.412  1.938 
Coetzee & Berjak, 1968     0.070 0.105 60.001  2.500 
Comstock & Webster, 1969   0.040 0.120 59.998  2.500 
Frimodt-Moller et al, 1973 0.007 0.178 72.390  3.622 
Vandiviere et al, 1973     0.004 0.202 73.506  3.775 
Comstock et al, 1974       0.000 0.201 81.403  5.377 
Comstock et al, 1976       0.000 0.228 83.011  5.886 
Hart & Sutherland, 1977    0.000 0.273 87.031  7.711 
TPT Madras, 1980           0.000 0.313 92.221 12.856 


                            k estimate   zval  pval ci.lb ci.ub       Q    Qp 
Aronson, 1948               1    0.411 -1.559 0.119 0.134 1.257   0.000 1.000 
Ferguson & Simes, 1949      2    0.266 -3.797 0.000 0.134 0.527   0.931 0.334 
Stein & Aronson, 1953       3    0.378 -3.960 0.000 0.234 0.612   3.188 0.203 
Rosenthal et al, 1960       4    0.367 -4.504 0.000 0.238 0.568   3.861 0.277 
Rosenthal et al, 1961       5    0.332 -5.516 0.000 0.225 0.492   7.642 0.106 
Coetzee & Berjak, 1968      6    0.378 -5.188 0.000 0.262 0.546  10.185 0.070 
Comstock & Webster, 1969    7    0.406 -4.725 0.000 0.279 0.590  13.212 0.040 
Frimodt-Moller et al, 1973  8    0.454 -4.004 0.000 0.309 0.669  19.575 0.007 
Vandiviere et al, 1973      9    0.421 -4.411 0.000 0.286 0.618  22.821 0.004 
Comstock et al, 1974       10    0.456 -4.359 0.000 0.320 0.649  34.120 0.000 
Comstock et al, 1976       11    0.493 -3.970 0.000 0.347 0.699  39.612 0.000 
Hart & Sutherland, 1977    12    0.452 -4.418 0.000 0.317 0.643  67.986 0.000 
TPT Madras, 1980           13    0.489 -3.974 0.000 0.344 0.696 152.233 0.000 
                            tau2     I2     H2 
Aronson, 1948              0.000  0.000  1.000 
Ferguson & Simes, 1949     0.000  0.000  1.000 
Stein & Aronson, 1953      0.087 40.709  1.687 
Rosenthal et al, 1960      0.076 33.975  1.515 
Rosenthal et al, 1961      0.086 48.412  1.938 
Coetzee & Berjak, 1968     0.105 60.001  2.500 
Comstock & Webster, 1969   0.120 59.998  2.500 
Frimodt-Moller et al, 1973 0.178 72.390  3.622 
Vandiviere et al, 1973     0.202 73.506  3.775 
Comstock et al, 1974       0.201 81.403  5.377 
Comstock et al, 1976       0.228 83.011  5.886 
Hart & Sutherland, 1977    0.273 87.031  7.711 
TPT Madras, 1980           0.313 92.221 12.856 
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/cumul.html#examples">the examples of the R help page <code>cumul</code></a>.</p>
```
