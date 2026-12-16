```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `summary_escalc`

```{raw} html
<p class="rd-title sig-summary">Print and Summary Methods for &#x27;escalc&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.summary_escalc(</span><span class="sig-l">    object, out_names=(&#x27;sei&#x27;, &#x27;zi&#x27;, &#x27;pval&#x27;, &#x27;ci.lb&#x27;, &#x27;ci.ub&#x27;), var_names=None,</span><span class="sig-l">    H0=0, append=True, replace=True, level=95, olim=None, digits, transf=None,</span><span class="sig-l">    **transf_args</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/escalc_methods.py#L1335-L1535">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.escalc.html"><code>print.escalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Add standard errors, test statistics and confidence intervals to an ``Escalc`` object.

R: ``summary.escalc()``. For each estimate the function computes the standard error, the Wald
test statistic for the null value ``H0``, its p-value and a Wald-type confidence interval. These
are appended to the object (or returned alone). The same function is available as the
``summary`` method of an ``Escalc`` object.

Parameters
----------
object : Escalc
    Object created by :func:`~metafor.escalc`.
out_names : sequence of str, default (&quot;sei&quot;, &quot;zi&quot;, &quot;pval&quot;, &quot;ci.lb&quot;, &quot;ci.ub&quot;)
    Names of the new columns (standard errors, test statistics, p-values, lower and upper
    confidence bounds). Must have length 5; invalid names are adjusted with a warning.
var_names : sequence of str, optional
    Names of the columns that hold the estimates and sampling variances. By default they are taken
    from the object.
H0 : float, default 0
    Value of the estimate under the null hypothesis.
append : bool, default True
    Whether to keep the columns of ``object`` and add the new columns to them.
replace : bool, default True
    Whether existing values in columns named by ``out_names`` are overwritten (True) or only
    missing values are replaced (False).
level : float, default 95
    Confidence level in percent (between 0 and 100). A value between 0.5 and 1 is read as a
    proportion (0.95 means 95).
olim : sequence of float, optional
    Limits ``(lower, upper)`` to which the estimates and confidence bounds are truncated.
digits : int or dict, optional
    Number of decimal places used for printing. Default is the value stored in ``object``.
transf : callable, optional
    Function applied elementwise to the estimates and confidence bounds (for example
    ``numpy.exp``). The variances, standard errors, test statistics and p-values refer to the
    untransformed estimates and are then not included.
**transf_args
    Extra keyword arguments passed on to ``transf``.

Returns
-------
Escalc
    New object with the estimates, sampling variances and the columns named by ``out_names``.
    If ``transf`` is given, only the transformed estimates and the confidence bounds are added.

Notes
-----
The intervals are Wald-type intervals, which may not be the most accurate choice for every
outcome measure; for example, for log risk ratios it is usual to use ``transf=numpy.exp`` to
report them on the ratio scale.

See Also
--------
escalc : Compute the estimates and sampling variances.
print_escalc : Print an ``Escalc`` object.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(&quot;RR&quot;, ai=[4, 6, 3, 10], bi=[119, 300, 228, 200],
...                 ci=[11, 29, 11, 30], di=[128, 274, 209, 190])
&gt;&gt;&gt; s = mf.summary_escalc(dat)
&gt;&gt;&gt; np.round(np.asarray(s[&quot;sei&quot;]), 4)
array([0.5706, 0.4411, 0.6445, 0.3522])
&gt;&gt;&gt; np.round(np.asarray(s[&quot;ci.lb&quot;]), 4)
array([-2.0077, -2.45  , -2.6113, -1.7423])
&gt;&gt;&gt; sr = mf.summary_escalc(dat, transf=np.exp)
&gt;&gt;&gt; sr.keys()
[&#x27;yi&#x27;, &#x27;ci.lb&#x27;, &#x27;ci.ub&#x27;]
&gt;&gt;&gt; np.round(np.asarray(sr[&quot;yi&quot;]), 4)
array([0.4109, 0.2049, 0.2597, 0.3492])</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>The print function formats and prints the data, so that the estimates and sampling variances are rounded (to the number of digits specified). The summary function creates an object containing the original data (if append is set) and the components listed below. When the transf argument is specified, elements vi, sei, zi, and pval are not included (since these only apply to the untransformed estimates). Note that the actual variable names depend on the out_names (and var_names) arguments. If the data already contain variables with names as specified by out_names, the values for these variables will be overwritten when replace is set (the default); otherwise only missing values are replaced. Printing the result again rounds the added variables to the number of digits specified. In Python, print_escalc returns None. summary_escalc returns a new Escalc object. The text can also be obtained as a string with format_escalc.</p></div>
```

## Description

```{raw} html
<p>Function to print escalc results (and to obtain inferences for the individual studies/rows in such an object).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'escalc'
print_escalc(x, digits=None, file=None, **kwargs)
# S3 method for class 'escalc'
summary_escalc(
    object, out_names=('sei', 'zi', 'pval', 'ci.lb', 'ci.ub'), var_names=None,
    H0=0, append=True, replace=True, level=95, olim=None, digits, transf=None,
    **transf_args
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not an argument of summary_escalc</em></td><td><code>x</code></td><td><code>n/a</code></td><td>An Escalc object obtained with escalc (print_escalc).<br><span class="small">Python: taken by <a href="print_escalc.html"><code>print_escalc</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>An Escalc object obtained with escalc (summary_escalc).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>unset</code></td><td>Integer (or dict) to specify the number of decimal places to which the printed results should be rounded. The default is to take the value from the object.<br><span class="small">Python: R default for print: digits=attr(x,&quot;digits&quot;).</span></td></tr><tr data-args="out_names" data-r="out.names"><td><code>out_names</code></td><td><code>out.names</code></td><td><code>(&#x27;sei&#x27;, &#x27;zi&#x27;, &#x27;pval&#x27;, &#x27;ci.lb&#x27;, &#x27;ci.ub&#x27;)</code></td><td>Sequence of five strings to specify the variable names for the standard errors, test statistics, p-values, and lower/upper confidence interval bounds. Invalid names are adjusted with a warning.</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>None</code></td><td>Sequence of two strings to specify the variable names for the estimates and the corresponding sampling variances (the default is to take the value from the object if possible).</td></tr><tr data-args="H0" data-r="H0"><td><code>H0</code></td><td><code>H0</code></td><td><code>0</code></td><td>Numeric value to specify the value under the null hypothesis.</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>Whether the data in object should be returned together with the additional variables that are calculated by the summary function.</td></tr><tr data-args="replace" data-r="replace"><td><code>replace</code></td><td><code>replace</code></td><td><code>True</code></td><td>Whether existing values for sei, zi, ci.lb, and ci.ub in the data should be replaced. Only relevant when the data already contain these variables. If True, all of the existing values will be overwritten. If False, only missing (NaN) values will be replaced.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>Numeric value between 0 and 100 to specify the confidence interval level (a value between 0.5 and 1 is read as a proportion).</td></tr><tr data-args="olim" data-r="olim"><td><code>olim</code></td><td><code>olim</code></td><td><code>None</code></td><td>Observation limits (lower, upper). If unspecified, no limits are used.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>A function to transform the estimates and interval bounds (e.g., transf=numpy.exp; see also the transf_* functions). If unspecified, no transformation is used. Any additional arguments needed for the function can be passed as extra keywords.</td></tr><tr data-args="transf_args" data-r="..."><td><code>**transf_args</code></td><td><code>...</code></td><td><code>n/a</code></td><td>print_escalc: further arguments for format_escalc (row_names, right, max, width). summary_escalc: extra keyword arguments passed on to transf.<br><span class="small">Python: also accepted here: <code>file</code> (Object with a write method to print to. Default is standard output.)</span></td></tr><tr data-args="" data-r=""><td><code>row_names</code><br><em>not an argument of summary_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>row_names</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>right</code><br><em>not an argument of summary_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>right</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>max</code><br><em>not an argument of summary_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>max</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>width</code><br><em>not an argument of summary_escalc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>width</code>, default <code>80</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>The <code>print.escalc</code> function formats and prints the data frame, so that the estimates and sampling variances are rounded (to the number of digits specified).</p><p>The <code>summary.escalc</code> function creates an object that is a data frame containing the original data (if <code>append=TRUE</code>) and the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>yi</code></td><td><code>yi</code></td><td>Estimates (transformed if transf is specified).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>Corresponding sampling variances.</td></tr><tr><td><code>sei</code></td><td><code>sei</code></td><td>Corresponding standard errors.</td></tr><tr><td><code>zi</code></td><td><code>zi</code></td><td>Test statistics for testing $H_0{:}\; \theta_i = \text{H0}$ (i.e., (yi-H0)/sei).</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>Corresponding p-values.</td></tr><tr><td><code>ci.lb</code></td><td><code>ci.lb</code></td><td>Lower confidence interval bounds (transformed if transf is specified).</td></tr><tr><td><code>ci.ub</code></td><td><code>ci.ub</code></td><td>Upper confidence interval bounds (transformed if transf is specified).</td></tr></tbody></table><p>When the <code>transf</code> argument is specified, elements <code>vi</code>, <code>sei</code>, <code>zi</code>, and <code>pval</code> are not included (since these only apply to the untransformed estimates).</p><p>Note that the actual variable names above depend on the <code>out.names</code> (and <code>var.names</code>) arguments. If the data frame already contains variables with names as specified by the <code>out.names</code> argument, the values for these variables will be overwritten when <code>replace=TRUE</code> (which is the default). By setting <code>replace=FALSE</code>, only values that are <code>NA</code> will be replaced.</p><p>The <code>print.escalc</code> function again formats and prints the data frame, rounding the added variables to the number of digits specified.</p>
```

## Note

```{raw} html
<p>If some transformation function has been specified for the transf argument, then yi, ci.lb, and ci.ub will be transformed accordingly. However, vi and sei then still reflect the sampling variances and standard errors of the untransformed values.</p><p>The summary function computes level% Wald-type confidence intervals, which may or may not be the most accurate method for computing confidence intervals for the chosen effect size or outcome measure.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits (i.e., the estimates and confidence interval bounds cannot exceed those limits then).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="format_escalc.html"><code>format_escalc</code></a>: the text that printing an effect size table produces</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/print.escalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, summary_escalc

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
print(dat)
### apply summary function
print(summary_escalc(dat))
print(summary_escalc(dat, transf=np.exp))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (89 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi 
1  -0.8893 0.3256 
2  -1.5854 0.1946 
3  -1.3481 0.4154 
4  -1.4416 0.0200 
5  -0.2175 0.0512 
6  -0.7861 0.0069 
7  -1.6209 0.2230 
8   0.0120 0.0040 
9  -0.4694 0.0564 
10 -1.3713 0.0730 
11 -0.3394 0.0124 
12  0.4459 0.5325 
13 -0.0173 0.0714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_escalc(dat))</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi    sei       zi   pval   ci.lb   ci.ub 
1  -0.8893 0.3256 0.5706  -1.5586 0.1191 -2.0077  0.2290 
2  -1.5854 0.1946 0.4411  -3.5941 0.0003 -2.4500 -0.7208 
3  -1.3481 0.4154 0.6445  -2.0917 0.0365 -2.6113 -0.0849 
4  -1.4416 0.0200 0.1415 -10.1908 &lt;.0001 -1.7188 -1.1643 
5  -0.2175 0.0512 0.2263  -0.9613 0.3364 -0.6611  0.2260 
6  -0.7861 0.0069 0.0831  -9.4599 &lt;.0001 -0.9490 -0.6232 
7  -1.6209 0.2230 0.4722  -3.4323 0.0006 -2.5465 -0.6953 
8   0.0120 0.0040 0.0629   0.1899 0.8494 -0.1114  0.1353 
9  -0.4694 0.0564 0.2376  -1.9760 0.0482 -0.9350 -0.0038 
10 -1.3713 0.0730 0.2702  -5.0747 &lt;.0001 -1.9010 -0.8417 
11 -0.3394 0.0124 0.1114  -3.0460 0.0023 -0.5577 -0.1210 
12  0.4459 0.5325 0.7297   0.6111 0.5412 -0.9843  1.8762 
13 -0.0173 0.0714 0.2672  -0.0648 0.9483 -0.5410  0.5064 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_escalc(dat, transf=np.exp))</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc     yi 
1      1              Aronson 1948    4   119   11   128    44     random 0.4109 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 0.2049 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 0.2597 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 0.2366 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 0.8045 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 0.4556 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 0.1977 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 1.0120 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 0.6254 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 0.2538 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 0.7122 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 1.5619 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 0.9828 
    ci.lb  ci.ub 
1  0.1343 1.2574 
2  0.0863 0.4864 
3  0.0734 0.9186 
4  0.1793 0.3121 
5  0.5163 1.2536 
6  0.3871 0.5362 
7  0.0784 0.4989 
8  0.8946 1.1449 
9  0.3926 0.9962 
10 0.1494 0.4310 
11 0.5725 0.8860 
12 0.3737 6.5284 
13 0.5821 1.6593 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>escalc methods (summary, aggregate, head, [, $, $&lt;-, rbind, cbind, print, format)</dd>
<dt>R reference cases</dt><dd>46</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>46 of the 46 R cases matched, 0 did not; 3 of the 46 are R errors, which Python also raised with the same text in 3 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<dl class="ev">
<dt>Group</dt><dd>summary_escalc (the printed summary of the escalc data sets)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 compared cases matched, 0 did not; first comparison 22 of 22; previous rerun 22 of 22 (first comparison on 6 December 2026 (256 of 283), blind as to the tolerances and the comparison script; first post-fix rerun the same day of the Python side only (258 of 283); second post-fix rerun the same day of the Python side only (283 of 283), against the same stored R results and tolerances, not blind to the fixes, which are the two changes the first comparison itself proposed (R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-measure-attr-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Post-fix rerun, not blind: the first comparison matched 256 of 283 cases (27 did not); a first rerun after two fixes (the width rule of the printed layout, and a copy of the data frame so that its attributes reach a column taken from it) matched 258 of 283 (the two printed-output cases that were known to fail); a second rerun, after two more fixes in the fit functions (the measure and the sample sizes are now read from the attributes of a pandas column, and the measure of the second to fourth outcome column of an escalc object is read from that column&#x27;s own attribute), matched 283 of 283. Each rerun was of the Python side alone, against the same stored R results and the same tolerances. 25 cases changed from not matched to matched in the second rerun (27 against the first comparison) and no case changed from matched to not matched, against either earlier run (regressions: none). The two fixes of the second rerun are the changes that the first comparison itself proposed, so a match after them is not independent evidence of agreement. R and Python numbers are compared from 15-digit text, so agreement is shown to about 1e-13 relative at best. Independent check, with caveats: the verifier&#x27;s own comparator gives 283 of 283 (258 and 256 for the earlier runs) and found no loosening. It could not confirm that the package source stayed unchanged while these runs were made: the runs ended about 05:59 on 6 December 2026, and the source files of rma_uni, rma_mv and rma_glmm had a later modification time (06:00) and checksums that differ from those recorded before the runs, so the result holds for the source as it stood at about 05:58 and cannot be reproduced byte for byte now (the working copy is shared and uncommitted, and was being edited by others). The fixes themselves read correctly against R, but the same two files carry unrelated edits of others, so the change cannot be attributed to these fixes alone; one possible side effect was not tested: in rma_mv a measure read from a pandas column&#x27;s attributes may override a measure the user passed. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc_methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.summary_escalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.escalc.html"><code>print.escalc</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.escalc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/Escalc.html"><code>Escalc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.escalc.html"><code>print.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.escalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>summary.escalc</code>.</p>
<p>R help page: <a href="topics/print.escalc.html"><code>print.escalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#print-methods">Print Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
