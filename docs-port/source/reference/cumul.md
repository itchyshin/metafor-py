```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `cumul`

```{raw} html
<p class="rd-title sig-summary">Cumulative Meta-Analysis for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.cumul(</span><span class="sig-l">    x, order=None, digits=None, transf=None, targs=None, collapse=False,</span><span class="sig-l">    decreasing=False, na_action=None, time=False, code1=None, code2=None,</span><span class="sig-l">    progbar=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L494-L695">Source on GitHub</a></p></div>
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
    the value set with set_na_action() at the time of the call (&quot;na.omit&quot; unless changed).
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
[2, 3, 1, 5, 4, 7, 6]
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 17 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 17 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (17 as printed digit flip); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>cumul (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>354</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>337 of the 354 compared R cases matched, 17 did not; 46 of the 354 are R errors, which Python also raised with the same text in 46; first comparison 297 of 354 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>17 case(s) did not match. 17 case(s) (u_DL/cumul/default/print, u_DL/cumul/transf=exp/print, u_DL/cumul/order=cl,collapse=True/print and 14 more of the same kind): R numerical noise: printed last digit: the value sits on a decimal rounding tie and R and <code>metafor</code> for Python differ in the last bits (value case passes)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 297 of 354; the rerun of 13 December matched 337 of 354; the post-fix rerun matched 337 of 354. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 56 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). State of the package at run time: the counts given here are from the rerun of 16 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local git commit fad9e4f4 (not a released version; its source differs from that of local commit d85341f4 only in the print path of vif for rma.ls fits); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local git commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. </p>
<dl class="ev">
<dt>Group</dt><dd>cumul (influence and case-diagnostics comparison)</dd>
<dt>R reference cases</dt><dd>114</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>114 of the 114 R cases matched, 0 did not; 22 of the 114 are R errors, which Python also raised with the same text in 22 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 9 per-function groups that replace the group &quot;influence family&quot; (446 of 446 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of cumul</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 14 per-function groups that replace the group &quot;printed output of the influence and bias results&quot; (47 of 47 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>cumul (the progbar, parallel, ncpus and cl arguments; R: cumul)</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; the result equals Python&#x27;s own default call in 4 of 4 (run once on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job), on the package after the change that added these arguments; R&#x27;s behaviour was read from R beforehand, so the comparison is not blind to it; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-progbar-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">20 cases in all, one R call each, all compared numerically at the closed-form tolerance; the result of Python&#x27;s call with the extra arguments equals Python&#x27;s call without them bit for bit in 20 of 20, and R&#x27;s own two results are identical in 20 of 20. In plain words: the arguments are accepted, the models are fitted one after another, and the result equals the default call. No parallel processing and no progress bar is claimed (progbar = TRUE and real parallel work are not measured). The cases use progbar = FALSE and serial settings of parallel on closed-form fits (rma.uni, rma.mh, rma.peto and rma.mv with a fixed or no variance component); an rma.mv fit with estimated variance components is not covered. The warning and error texts for these arguments are checked in the package&#x27;s own tests, not in these 20 cases. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<dl class="ev">
<dt>Group</dt><dd>cumul (one non-default value for each of the 24 formal arguments of R&#x27;s cumul.rma.uni, cumul.rma.mh, cumul.rma.peto; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>24</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>24 of the 24 argument rows matched, 0 did not; previous run 21 of 21 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 24 matched rows of this name, 24 return a result: R&#x27;s own result changes with the argument in 15, it does not in 6 (the row shows only that Python accepts the argument), and in 3 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 17 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (17 as printed digit flip); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R3" data-case="u_DL/cumul/default/print"><code>u_DL/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (R 0.0171, this package 0.0170) on the tie 0.01705. Every other number of the call passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL/cumul/transf=exp/print"><code>u_DL/cumul/transf=exp/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL/cumul/order=cl,collapse=True/print"><code>u_DL/cumul/order=cl,collapse=True/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_slab/cumul/default/print"><code>u_DL_slab/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_slab/cumul/transf=exp/print"><code>u_DL_slab/cumul/transf=exp/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_slab/cumul/order=cl,collapse=True/print"><code>u_DL_slab/cumul/order=cl,collapse=True/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_wts/cumul/default/print"><code>u_DL_wts/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_wts/cumul/transf=exp/print"><code>u_DL_wts/cumul/transf=exp/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="u_DL_wts/cumul/order=cl,collapse=True/print"><code>u_DL_wts/cumul/order=cl,collapse=True/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="uNA_DL/cumul/default/print"><code>uNA_DL/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="uNA_DL_excl/cumul/default/print"><code>uNA_DL_excl/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="uk2_DL/cumul/default/print"><code>uk2_DL/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="uk2_DL/cumul/order=year/print"><code>uk2_DL/cumul/order=year/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of tau2 (0.0171 against 0.0170), tie at 0.01705. Every other number passes; R prints this package&#x27;s token in at least 7 of 20 seeds.</li><li class="setaside-case" data-rule="R3" data-case="uzh_DL/cumul/order=year/print"><code>uzh_DL/cumul/order=year/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of the estimate (R 0.2862, this package 0.2863); the value 0.28625 is a tie (R 0.28624999999999995, this package 0.28625). Every other number passes.</li><li class="setaside-case" data-rule="R3" data-case="uzh_REML/cumul/order=year/print"><code>uzh_REML/cumul/order=year/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of the estimate (R 0.2862, this package 0.2863), tie at 0.28625. Every other number passes.</li><li class="setaside-case" data-rule="R3" data-case="ueqv_DL/cumul/default/print"><code>ueqv_DL/cumul/default/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of H2 (R 1.9832, this package 1.9833); the value 1.98325 is a tie (R 1.98325, this package 1.9832500000000004). Every other number passes.</li><li class="setaside-case" data-rule="R3" data-case="ueqv_DL/cumul/order=year/print"><code>ueqv_DL/cumul/order=year/print</code> (group "cumul (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>printed digit flip</strong> (rule R3 of 12 December 2026): a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers. Evidence: file records/setaside-evidence-12dec/py-setaside-R3-13dec/evidence-cumul.md in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: One unit in the last digit of Q (R 27.6262, this package 27.6263); the value 27.62625 is a tie (R 27.626249999999999, this package 27.626250000000002). Every other number passes.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#biasall_cumul">this group on the Verification page</a>.</p>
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
