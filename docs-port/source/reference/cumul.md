```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `cumul`

```{raw} html
<p class="rd-title sig-summary">Cumulative Meta-Analysis for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.cumul(</span><span class="sig-l">    x, order=None, digits=None, transf=None, targs=None, collapse=False,</span><span class="sig-l">    decreasing=False, na_action=None, time=False, code1=None, code2=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L431-L622">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/cumul.html"><code>cumul</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/cumul.html">plot page <code>cumul</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Cumulative meta-analysis for a model without moderators.

Given k estimates, k meta-analyses are run: first with only the first estimate, then with the first two, and
so on until all are included. Usually the estimates are ordered chronologically, to show how the evidence
accumulates. R: ``cumul()``.

Parameters
----------
x : RmaUni, RmaMh or RmaPeto
    A fitted model from :func:`rma_uni` (no moderators), :func:`rma_mh` or :func:`rma_peto`. For the last two,
    each refit uses the 2x2 tables stored in the fitted object.
order : array_like, optional
    Variable that defines the order in which estimates are added, with the same length as the data originally
    passed to the fitting function. Subsetting and removal of missing values done in the original fit is applied
    to it automatically. If None, the original order of the data is used.
digits : int, optional
    Number of decimal places for printing. If None, the value stored in ``x`` is used.
transf : callable, optional
    Function applied to the estimates and interval bounds (e.g. ``np.exp``). The standard errors are then set to
    NaN. If None, no transformation is used.
targs : optional
    Extra arguments for ``transf``.
collapse : bool, default False
    If True and ``order`` is given, estimates with the same value of ``order`` are added at the same time.
decreasing : bool, default False
    If True, sort ``order`` in decreasing instead of increasing order.
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value the model was fitted with (``na_action`` of the fitting function, &quot;na.omit&quot; unless given).
time : bool, default False
    Whether the elapsed time is printed when the function finishes, in R&#x27;s format.
code1, code2 : str, optional
    Python code (as a string) run once before the refitting loop (``code1``) and at the start of every pass of
    the loop (``code2``), for debugging and tracing, as in R. Both run in one shared namespace that holds
    ``x``, ``i`` (number of the current pass, counted from 1 as in R; 0 in ``code1``) and ``np``.

Returns
-------
ListRma
    Fields ``k`` (number of estimates included), ``estimate``, ``se``, ``zval``, ``pval``, ``ci_lb``, ``ci_ub``,
    ``Q``, ``Qp``, ``tau2`` (random-effects models only), ``I2``, ``H2``, ``slab``, ``order`` and others. When the
    model used ``test`` &quot;t&quot;, &quot;knha&quot; or &quot;adhoc&quot;, ``zval`` is called ``tval``.

Raises
------
ValueError
    If ``x`` has moderators or ``order`` has the wrong length.

References
----------
Chalmers, T. C., &amp; Lau, J. (1993). Meta-analytic stimulus for changes in clinical trials. *Statistical Methods in
Medical Research*, 2(2), 161-172.

Lau, J., Schmid, C. H., &amp; Chalmers, T. C. (1995). Cumulative meta-analysis of clinical trials builds evidence for
exemplary medical care. *Journal of Clinical Epidemiology*, 48(1), 45-57.

See Also
--------
leave1out, forest

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; np.round(mf.cumul(res).estimate, 3)
array([0.12 , 0.255, 0.093, 0.144, 0.215, 0.166, 0.176])
&gt;&gt;&gt; year = [2001, 1999, 2000, 2003, 2002, 2005, 2004]
&gt;&gt;&gt; cm = mf.cumul(res, order=year)
&gt;&gt;&gt; cm.slab.tolist()
[&#x27;2&#x27;, &#x27;3&#x27;, &#x27;1&#x27;, &#x27;5&#x27;, &#x27;4&#x27;, &#x27;7&#x27;, &#x27;6&#x27;]
&gt;&gt;&gt; np.round(cm.estimate, 3)
array([0.45 , 0.102, 0.093, 0.196, 0.215, 0.219, 0.176])</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma object (R class c(&quot;list.rma&quot;,&quot;cumul.rma&quot;)); attributes use R&#x27;s names with &#x27;.&#x27; replaced by &#x27;_&#x27; (ci_lb), and obj[&quot;ci.lb&quot;] also works. When the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval. The object prints like R&#x27;s print.list.rma; as_data_frame gives a data frame; forest() draws a cumulative forest plot and plot_cumul offers a different visualization.</p><h4 class="py-notes-h">Examples</h4><p>R&#x27;s subset=-2 is written as a boolean mask (np.arange(13) != 1) because integer subsets are 0-based in Python.</p></div>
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
<ul class="see-also"><li><a href="topics/forest.cumul.rma.html"><code>forest.cumul.rma</code></a>: forest plot of a cumulative meta-analysis</li><li><a href="plot_cumul.html"><code>plot_cumul</code></a>: plot the results of a cumulative meta-analysis</li><li><a href="leave1out.html"><code>leave1out</code></a>: refit the model leaving out one study at a time</li></ul>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.cumul(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/cumul.html"><code>cumul</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/cumul.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/cumul.html"><code>cumul</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/cumul.html"><code>cumul</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/cumul.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>cumul</code>, <code>cumul.rma.mh</code>, <code>cumul.rma.peto</code>, <code>cumul.rma.uni</code>.</p>
<p>R help page: <a href="topics/cumul.html"><code>cumul</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
