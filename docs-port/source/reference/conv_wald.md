```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `conv_wald`

```{raw} html
<p class="rd-title sig-summary">Convert Wald-Type Confidence Intervals and Tests to Sampling Variances</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.conv_wald(</span><span class="sig-l">    out=None, ci_lb=None, ci_ub=None, zval=None, pval=None, n=None, data=None,</span><span class="sig-l">    include=None, level=95, transf=False, check=True, var_names=None,</span><span class="sig-l">    append=True, replace=&quot;ifna&quot;, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/conv.py#L454-L666">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/conv.wald.html"><code>conv.wald</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Convert Wald-type confidence intervals and tests to sampling variances.

Back-calculates sampling variances from reported confidence interval
(CI) bounds, test statistics or p-values, assuming they come from Wald-type
CIs and tests (R: ``conv.wald()``). Reported estimates (``out``) can be
substituted for missing effect size estimates, optionally after a
transformation such as ``numpy.log``.

With bounds from a Wald-type CI ``y_i +/- z_crit * sqrt(v_i)`` (on the
transformed scale, if ``transf`` is given), the sampling variance is
``v_i = ((ci_ub - ci_lb) / (2 * z_crit))**2``. If ``ci_lb`` is missing,
``v_i = ((ci_ub - yi) / z_crit)**2`` is used, which is often more accurate
for rounded, log-transformed bounds. With a test statistic
``zval = y_i / sqrt(v_i)`` (or a two-sided p-value, converted to
``zval = qnorm(1 - pval / 2)``), ``v_i = (y_i / zval)**2``. If both CI
bounds and a test statistic (or p-value) are available, the CI is used.

Parameters
----------
out : array_like or str, optional
    Reported effect size estimates (or a column name in ``data``).
ci_lb : array_like or str, optional
    Lower bounds of the corresponding Wald-type CIs.
ci_ub : array_like or str, optional
    Upper bounds of the corresponding Wald-type CIs.
zval : array_like or str, optional
    Wald-type test statistics.
pval : array_like or str, optional
    Two-sided p-values of the Wald-type tests.
n : array_like or str, optional
    Total sample sizes of the studies. They play no role in the
    calculations, but are stored with the estimates and can be used by
    other functions (for example in funnel plots).
data : data frame, dict or None, optional
    Data containing the variables named in the other arguments.
include : array_like or str, optional
    Logical or 1-based numeric vector selecting the studies for which the
    conversion is carried out.
level : float or array_like, default 95
    Confidence level(s) of the CIs. A vector allows different levels for
    different studies.
transf : callable or False, default False
    Optional function (for example ``numpy.log``) applied to ``out``,
    ``ci_lb`` and ``ci_ub`` before the calculations. False means no
    transformation.
check : bool, default True
    If True, warn when the estimate is not (approximately) halfway
    between the CI bounds on the transformed scale, which may signal a
    non-Wald CI or heavy rounding.
var_names : sequence of str, optional
    Two names for the estimates and their sampling variances. If ``data``
    is an ``escalc`` object, the names are taken from it; otherwise the
    defaults are ``&quot;yi&quot;`` and ``&quot;vi&quot;``.
append : bool, default True
    If True and ``data`` is given, return ``data`` together with the new
    values; if False, return only the two new variables.
replace : {&quot;ifna&quot;, &quot;all&quot;, &quot;complete&quot;} or bool, default &quot;ifna&quot;
    How existing values in ``var_names`` are handled (only relevant when
    ``data`` is given and the variables already exist). ``&quot;ifna&quot;`` (or
    False) fills only missing values. ``&quot;all&quot;`` (or True) replaces all
    values for which a new value can be computed, but never overwrites a
    non-missing value with a missing one. ``&quot;complete&quot;`` replaces
    everything, including with missing values.
**ddd
    Only ``cifac`` is recognized (default 0.1): the largest allowed
    distance of the estimate from the CI midpoint, as a fraction of the CI
    width, before ``check`` warns.

Returns
-------
data frame
    If ``data`` is None or ``append=False``: an escalc-type data frame
    with the (transformed) estimates and the back-calculated sampling
    variances (``var_names``). Otherwise ``data`` with these variables
    added or filled in, following ``replace``.

Notes
-----
Apart from the optional ``check``, nothing can tell whether the
back-calculation is appropriate. It is valid only for Wald-type CIs and
tests; for anything else the results are not meaningful. A p-value given
as a threshold (``p &lt; 0.01``) is conservative if entered as 0.01.

See Also
--------
escalc : Compute effect sizes and sampling variances.
conv_delta : Transform estimates and variances with the delta method.

References
----------
Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
package. *Journal of Statistical Software*, 36(3), 1-48.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; nan = np.nan
&gt;&gt;&gt; dat = {&quot;oddsratio&quot;: [nan, 0.64, nan], &quot;lower&quot;: [nan, 0.33, nan],
...        &quot;upper&quot;: [nan, 1.22, nan]}
&gt;&gt;&gt; dat = mf.escalc(measure=&quot;OR&quot;, ai=[23, nan, 4], n1i=[194, 183, 46],
...                 ci=[38, nan, 7], n2i=[201, 188, 44], data=dat)
&gt;&gt;&gt; out = mf.conv_wald(out=&quot;oddsratio&quot;, ci_lb=&quot;lower&quot;, ci_ub=&quot;upper&quot;,
...                    data=dat, transf=np.log)
&gt;&gt;&gt; np.round(out[&quot;yi&quot;], 4).tolist()
[-0.55, -0.4463, -0.6864]
&gt;&gt;&gt; np.round(out[&quot;vi&quot;], 4).tolist()
[0.0818, 0.1113, 0.4437]

From an estimate and a two-sided p-value only:

&gt;&gt;&gt; out = mf.conv_wald(out=[0.64], pval=[0.17], transf=np.log)
&gt;&gt;&gt; round(float(out[&quot;vi&quot;][0]), 4)
0.1058</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>If data was not specified or append=False, an escalc data frame with two variables called var_names[0] (by default &quot;yi&quot;) and var_names[1] (by default &quot;vi&quot;) with the (transformed) estimates and the corresponding sampling variances (computed as described above).</p><p>If data was specified and append=True, then the original data are returned. If var_names[0] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the (possibly transformed) estimates from out (where possible) and otherwise a new variable called var_names[0] is added. Similarly, if var_names[1] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the sampling variances back-calculated as described above (where possible) and otherwise a new variable called var_names[1] is added.</p><p>If replace=&quot;all&quot; (or replace=True), then all values in var_names[0] and var_names[1] are replaced, even for cases where the value is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use replace=&quot;complete&quot;.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>yi</code></td><td><code>yi</code></td><td>The (transformed) estimates (named by var_names[0]).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>The back-calculated sampling variances (named by var_names[1]).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to convert Wald-type confidence intervals (CIs) and test statistics (or the corresponding p-values) to sampling variances.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

conv_wald(
    out=None, ci_lb=None, ci_ub=None, zval=None, pval=None, n=None, data=None,
    include=None, level=95, transf=False, check=True, var_names=None,
    append=True, replace="ifna", **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="out" data-r="out"><td><code>out</code></td><td><code>out</code></td><td><code>None</code></td><td>Vector with the effect size estimates; a vector, or a column name (str) in data.</td></tr><tr data-args="ci_lb" data-r="ci.lb"><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td><code>None</code></td><td>Vector with the lower bounds of the corresponding Wald-type CIs.</td></tr><tr data-args="ci_ub" data-r="ci.ub"><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td><code>None</code></td><td>Vector with the upper bounds of the corresponding Wald-type CIs.</td></tr><tr data-args="zval" data-r="zval"><td><code>zval</code></td><td><code>zval</code></td><td><code>None</code></td><td>Vector with the Wald-type test statistics.</td></tr><tr data-args="pval" data-r="pval"><td><code>pval</code></td><td><code>pval</code></td><td><code>None</code></td><td>Vector with the p-values of the Wald-type tests.</td></tr><tr data-args="n" data-r="n"><td><code>n</code></td><td><code>n</code></td><td><code>None</code></td><td>Vector with the total sample sizes of the studies.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>Optional data containing the variables given to the arguments above: a dict of columns, a pandas DataFrame or an escalc data frame.</td></tr><tr data-args="include" data-r="include"><td><code>include</code></td><td><code>include</code></td><td><code>None</code></td><td>Optional (logical or numeric) vector to specify the subset of studies for which the conversion should be carried out. Numeric positions are 1-based, as in R.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>Numeric value (or vector) to specify the confidence interval level(s).</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>False</code></td><td>Optional function to transform out, ci_lb and ci_ub (e.g., transf=np.log). The default False means no transformation.<br><span class="small">Python: R leaves this argument missing by default.</span></td></tr><tr data-args="check" data-r="check"><td><code>check</code></td><td><code>check</code></td><td><code>True</code></td><td>Logical: whether the function should check if the estimates fall (approximately) halfway between the CI bounds.</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>None</code></td><td>Vector with two names: the name of the variable for the estimates and the name of the variable for the corresponding sampling variances (if data is an escalc object, the names are taken from the object; otherwise the defaults are &quot;yi&quot; and &quot;vi&quot;).</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>Logical: whether the data given via data should be returned together with the estimated values.</td></tr><tr data-args="replace" data-r="replace"><td><code>replace</code></td><td><code>replace</code></td><td><code>&quot;ifna&quot;</code></td><td>Character string or logical to specify how values in var_names should be replaced (only relevant when using data and if variables in var_names already exist in the data). See Value.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments. Only cifac is recognized (default 0.1): the largest allowed distance of the estimate from the CI midpoint, as a fraction of the CI width, before check warns.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The escalc function can be used to compute a wide variety of effect size measures. However, the inputs required to compute certain measures with this function may not be reported for all of the studies. Under certain circumstances, other information may be available that can be converted into the appropriate format needed for a meta-analysis. The purpose of the present function is to facilitate this process.</p><p>The function typically takes a data frame created with escalc as input via the data argument. This object should contain variables yi and vi (unless var_names was used to adjust these variable names when the escalc object was created) for the effect size estimates and the corresponding sampling variances, respectively. For some studies, the values for these variables may be missing.</p><h3 class="rd-sub">Converting Estimates and Confidence Intervals</h3><p>In some studies, the effect size estimate of interest may already be reported. If so, such values can be supplied via the out argument and are then substituted for missing yi values. At times, it may be necessary to transform the reported values (e.g., reported odds ratios to log odds ratios). Via argument transf, an appropriate transformation function can be specified (e.g., transf=np.log), in which case $y_i = f(\text{out})$ where $f(\cdot)$ is the function specified via transf.</p><p>Moreover, a confidence interval (CI) may have been reported together with the effect size estimate. The bounds of the CI can be supplied via arguments ci_lb and ci_ub, which are also transformed if a function is specified via transf. Assume that the bounds were obtained from a Wald-type CI of the form $y_i \pm z_{crit} \sqrt{v_i}$ (on the transformed scale if transf is specified), where $v_i$ is the sampling variance corresponding to the estimate (so that $\sqrt{v_i}$ is the corresponding standard error) and $z_{crit}$ is the appropriate critical value from a standard normal distribution (e.g., 1.96 for a 95% CI). Then $v_i = \left(\frac{\text{ci.ub} - \text{ci.lb}}{2 \times z_{crit}}\right)^2$ is used to back-calculate the sampling variances of the (transformed) estimates and these values are then substituted for missing vi values in the dataset.</p><p>For example, consider the following dataset of three RCTs used as input for a meta-analysis of log odds ratios:</p><p>```python<br>
import numpy as np<br>
from metafor import escalc, conv_wald<br>
nan = np.nan<br>
dat = {&quot;study&quot;: [1, 2, 3],<br>
       &quot;cases.trt&quot;: [23, nan, 4], &quot;n.trt&quot;: [194, 183, 46],<br>
       &quot;cases.plc&quot;: [38, nan, 7], &quot;n.plc&quot;: [201, 188, 44],<br>
       &quot;oddsratio&quot;: [nan, 0.64, nan], &quot;lower&quot;: [nan, 0.33, nan], &quot;upper&quot;: [nan, 1.22, nan]}<br>
dat = escalc(measure=&quot;OR&quot;, ai=&quot;cases.trt&quot;, n1i=&quot;n.trt&quot;, ci=&quot;cases.plc&quot;, n2i=&quot;n.plc&quot;, data=dat)<br>
dat</p><p>#   study cases.trt n.trt cases.plc n.plc oddsratio lower upper      yi     vi<br>
# 1     1        23   194        38   201        NA    NA    NA -0.5500 0.0818<br>
# 2     2        NA   183        NA   188      0.64  0.33  1.22      NA     NA<br>
# 3     3         4    46         7    44        NA    NA    NA -0.6864 0.4437<br>
```</p><p>where variable yi contains the log odds ratios and vi the corresponding sampling variances as computed from the counts and group sizes by escalc().</p><p>Study 2 does not report the counts (or sufficient information to reconstruct them), but the odds ratio and a corresponding 95% confidence interval (CI) directly, as given by variables oddsratio, lower and upper. The CI is a standard Wald-type CI that was computed on the log scale (and whose bounds were then exponentiated). Then the present function can be used as follows:</p><p>```python<br>
dat2 = conv_wald(out=&quot;oddsratio&quot;, ci_lb=&quot;lower&quot;, ci_ub=&quot;upper&quot;, data=dat, transf=np.log)<br>
dat2</p><p>#   study cases.trt n.trt cases.plc n.plc oddsratio lower upper      yi     vi<br>
# 1     1        23   194        38   201        NA    NA    NA -0.5500 0.0818<br>
# 2     2        NA   183        NA   188      0.64  0.33  1.22 -0.4463 0.1113<br>
# 3     3         4    46         7    44        NA    NA    NA -0.6864 0.4437<br>
```</p><p>Now variables yi and vi in the dataset are complete.</p><p>If the CI was not a 95% CI, then one can specify the appropriate level via the level argument. This can also be an entire vector in case different studies used different levels.</p><p>By default (i.e., when check=True), the function carries out a rough check to examine if the estimate falls (approximately) halfway between the CI bounds (on the transformed scale) for each study for which the conversion was carried out. A warning is issued if there are studies where this is not the case. This may indicate that a particular CI was not a Wald-type CI or was computed on a different scale (in which case the back-calculation above would be inappropriate), but can also arise due to rounding of the reported values (in which case the back-calculation would still be appropriate, albeit possibly a bit inaccurate). Care should be taken when using such back-calculated values in a meta-analysis.</p><p>When the CI bounds are log transformed (as in the example above) and rounded, then using the lower bound in the back-calculation can be more inaccurate than using the upper CI bound and the estimate for the back-calculation. When the lower CI bounds are not specified or are missing for a study, then the function automatically uses the formula $v_i = \left(\frac{\text{ci.ub} - y_i}{z_{crit}}\right)^2$ for the back-calculation (after first applying the transformation specified via transf). In the example above, we could therefore do:</p><p>```python<br>
dat3 = conv_wald(out=&quot;oddsratio&quot;, ci_ub=&quot;upper&quot;, data=dat, transf=np.log)<br>
dat3</p><p># 2     2        NA   183        NA   188      0.64  0.33  1.22 -0.4463 0.1083<br>
```</p><p>In this case, the check that the estimate falls halfway between the CI bounds is of course skipped.</p><h3 class="rd-sub">Converting Test Statistics and P-Values</h3><p>Similarly, study authors may report the test statistic and/or p-value from a Wald-type test of the form $\text{zval} = y_i / \sqrt{v_i}$ (on the transformed scale if transf is specified), with the corresponding two-sided p-value given by $\text{pval} = 2(1 - \Phi(|\text{zval}|))$, where $\Phi(\cdot)$ denotes the cumulative distribution function of a standard normal distribution. Test statistics and/or corresponding p-values of this form can be supplied via arguments zval and pval.</p><p>A given p-value can be back-transformed into the corresponding test statistic (if it is not already available) with $\text{zval} = \Phi^{-1}(1 - \text{pval}/2)$, where $\Phi^{-1}(\cdot)$ denotes the quantile function (i.e., the inverse of the cumulative distribution function) of a standard normal distribution. Then $v_i = (y_i / \text{zval})^2$ is used to back-calculate a missing vi value in the dataset.</p><p>Note that the conversion of a p-value to the corresponding test statistic (which is then converted into a sampling variance) as shown above assumes that the exact p-value is reported. If authors only report that the p-value fell below a certain threshold (e.g., $p &lt; 0.01$, or if authors only state that the test was significant, which typically implies $p &lt; 0.05$), then a common approach is to use the value of the cutoff reported (e.g., if $p &lt; 0.01$ is reported, then assume $p = 0.01$), which is conservative (since the actual p-value was below that assumed value by some unknown amount). The conversion will therefore tend to be much less accurate.</p><p>Using the earlier example, suppose that only the odds ratio and the corresponding two-sided p-value from a Wald-type test (whether the log odds ratio differs significantly from zero) is reported for study 2.</p><p>```python<br>
dat = {&quot;study&quot;: [1, 2, 3],<br>
       &quot;cases.trt&quot;: [23, nan, 4], &quot;n.trt&quot;: [194, 183, 46],<br>
       &quot;cases.plc&quot;: [38, nan, 7], &quot;n.plc&quot;: [201, 188, 44],<br>
       &quot;oddsratio&quot;: [nan, 0.64, nan], &quot;pval&quot;: [nan, 0.17, nan]}<br>
dat = escalc(measure=&quot;OR&quot;, ai=&quot;cases.trt&quot;, n1i=&quot;n.trt&quot;, ci=&quot;cases.plc&quot;, n2i=&quot;n.plc&quot;, data=dat)<br>
```</p><p>Then the function can be used as follows:</p><p>```python<br>
dat4 = conv_wald(out=&quot;oddsratio&quot;, pval=&quot;pval&quot;, data=dat, transf=np.log)<br>
dat4</p><p># 2     2        NA   183        NA   188      0.64 0.17 -0.4463 0.1058<br>
```</p><p>Note that the back-calculated sampling variance for study 2 is not identical in these two examples, because the CI bounds and p-value are rounded to two decimal places, which introduces some inaccuracies. Also, if both (ci_lb, ci_ub) and either zval or pval is available for a study, then the back-calculation of $v_i$ via the confidence interval is preferred.</p><p>Optionally, one can use the n argument to supply the total sample sizes of the studies. This has no relevance for the calculations done by the present function, but some other functions may use this information (e.g., when drawing a funnel plot with the funnel function and one adjusts the yaxis argument to one of the options that puts the sample sizes or some transformation thereof on the y-axis).</p>
```

## Value

```{raw} html
<p>If the <code>data</code> argument was not specified or <code>append=FALSE</code>, a data frame of class <code>c(&quot;escalc&quot;,&quot;data.frame&quot;)</code> with two variables called <code>var.names[1]</code> (by default <code>&quot;yi&quot;</code>) and <code>var.names[2]</code> (by default <code>&quot;vi&quot;</code>) with the (transformed) estimates and the corresponding sampling variances (computed as described above).</p><p>If <code>data</code> was specified and <code>append=TRUE</code>, then the original data frame is returned. If <code>var.names[1]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the (possibly transformed) estimates from <code>out</code> (where possible) and otherwise a new variable called <code>var.names[1]</code> is added to the data frame. Similarly, if <code>var.names[2]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the sampling variances back-calculated as described above (where possible) and otherwise a new variable called <code>var.names[2]</code> is added to the data frame.</p><p>If <code>replace=&quot;all&quot;</code> (or <code>replace=TRUE</code>), then all values in <code>var.names[1]</code> and <code>var.names[2]</code> are replaced, even for cases where the value in <code>var.names[1]</code> and <code>var.names[2]</code> is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use <code>replace=&quot;complete&quot;</code>.</p>
```

## Note

```{raw} html
<p>A word of caution: except for the check on the CI bounds, there is no possibility to determine if the back-calculations done by the function are appropriate in a given context. They are only appropriate when the CI bounds and test statistics (or p-values) arose from Wald-type CIs / tests as described above. Using the same back-calculations for other purposes is likely to yield nonsensical values.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/conv.wald.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, conv_wald, summary_escalc
from metafor._rhelp import R_NA

def col(s, *names):
    for n in names:
        try:
            return np.asarray(s[n], float)
        except Exception:
            pass
    raise KeyError(names)

### a very simple example
dat = {"or": np.array([1.37, 1.89]), "or.lb": np.array([1.03, 1.60]), "or.ub": np.array([1.82, 2.23])}
print(dat)

### convert the odds ratios and CIs into log odds ratios with corresponding sampling variances
dat = conv_wald(out="or", ci_lb="or.lb", ci_ub="or.ub", data=dat, transf=np.log)
print(dat.to_pandas())

############################################################################

### a more elaborate example based on the BCG vaccine dataset
d0 = load_dataset("dat.bcg")
dat = {k: d0[k] for k in ("author", "year", "tpos", "tneg", "cpos", "cneg")}   # dat.bcg[, c(2:7)]
print(dat)

### with complete data, we can use escalc() in the usual way
dat1 = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)
print(dat1)

### random-effects model fitted to these data
res1 = rma("yi", "vi", data=dat1)
print(res1)

### now suppose that the 2x2 table data are not reported in all studies, but that the
### following dataset could be assembled based on information reported in the studies
dat2 = None
s1 = summary_escalc(dat1)
s2 = summary_escalc(dat1, transf=np.exp)
r2 = lambda v: np.round(np.asarray(v, float), 2)
dat2 = {"author": np.asarray(dat["author"], dtype=object), "year": np.asarray(dat["year"], float)}
for k in ("tpos", "tneg", "cpos", "cneg"):
    dat2[k] = np.array(dat[k], float)
dat2["or"] = r2(col(s2, "yi"))
dat2["pval"] = r2(col(s1, "pval"))
dat2["ci.lb"] = r2(col(s2, "ci.lb", "ci_lb"))
dat2["ci.ub"] = r2(col(s2, "ci.ub", "ci_ub"))
dat2["ntot"] = dat2["tpos"] + dat2["tneg"] + dat2["cpos"] + dat2["cneg"]
four = ("tpos", "tneg", "cpos", "cneg")
for i in (0, 11):      # dat2[c(1,12), c(3:6, 9:10)] <- NA
    for k in four + ("ci.lb", "ci.ub"):
        dat2[k][i] = R_NA
for i in (3, 8):       # dat2[c(4,9), c(3:6, 8)] <- NA
    for k in four + ("pval",):
        dat2[k][i] = R_NA
for i in (1, 2, 4, 5, 6, 7, 9, 10, 12):   # dat2[c(2:3,5:8,10:11,13), c(7:10)] <- NA
    for k in ("or", "pval", "ci.lb", "ci.ub"):
        dat2[k][i] = R_NA
dat2["ntot"][~np.isnan(dat2["tpos"])] = R_NA   # dat2$ntot[!is.na(dat2$tpos)] <- NA
print(dat2)

### in studies 1 and 12, authors reported only the odds ratio and the corresponding p-value
### in studies 4 and 9, authors reported only the odds ratio and the corresponding 95% CI

### use the escalc() function first to compute log odds ratios and corresponding sampling
### variances for the studies for which we have 2x2 table data
dat2 = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat2)
print(dat2)

### fill in the missing log odds ratios and sampling variances using conv.wald()
dat2 = conv_wald(out="or", ci_lb="ci.lb", ci_ub="ci.ub", pval="pval", n="ntot", data=dat2, transf=np.log)
print(dat2.to_pandas())

### random-effects model fitted to these data
res2 = rma("yi", "vi", data=dat2)
print(res2)

### any differences between res1 and res2 are a result of or, ci_lb, ci_ub, and pval being
### rounded in dat2 to two decimal places; without rounding, the results would be identical
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (197 lines, click to show)</summary><pre class="out">{&#x27;or&#x27;: array([1.37, 1.89]), &#x27;or.lb&#x27;: array([1.03, 1.6 ]), &#x27;or.ub&#x27;: array([1.82, 2.23])}
     or  or.lb  or.ub        yi        vi
0  1.37   1.03   1.82  0.314811  0.021091
1  1.89   1.60   2.23  0.636577  0.007173
{&#x27;author&#x27;: 0                  Aronson
1         Ferguson &amp; Simes
2          Rosenthal et al
3        Hart &amp; Sutherland
4     Frimodt-Moller et al
5          Stein &amp; Aronson
6         Vandiviere et al
7               TPT Madras
8         Coetzee &amp; Berjak
9          Rosenthal et al
10          Comstock et al
11      Comstock &amp; Webster
12          Comstock et al
Name: author, dtype: str, &#x27;year&#x27;: 0     1948
1     1949
2     1960
3     1977
4     1973
5     1953
6     1973
7     1980
8     1968
9     1961
10    1974
11    1969
12    1976
Name: year, dtype: int64, &#x27;tpos&#x27;: 0       4
1       6
2       3
3      62
4      33
5     180
6       8
7     505
8      29
9      17
10    186
11      5
12     27
Name: tpos, dtype: int64, &#x27;tneg&#x27;: 0       119
1       300
2       228
3     13536
4      5036
5      1361
6      2537
7     87886
8      7470
9      1699
10    50448
11     2493
12    16886
Name: tneg, dtype: int64, &#x27;cpos&#x27;: 0      11
1      29
2      11
3     248
4      47
5     372
6      10
7     499
8      45
9      65
10    141
11      3
12     29
Name: cpos, dtype: int64, &#x27;cneg&#x27;: 0       128
1       274
2       209
3     12619
4      5761
5      1079
6       619
7     87892
8      7232
9      1600
10    27197
11     2338
12    17825
Name: cneg, dtype: int64}

                 author year tpos  tneg cpos  cneg      yi     vi 
1               Aronson 1948    4   119   11   128 -0.9387 0.3571 
2      Ferguson &amp; Simes 1949    6   300   29   274 -1.6662 0.2081 
3       Rosenthal et al 1960    3   228   11   209 -1.3863 0.4334 
4     Hart &amp; Sutherland 1977   62 13536  248 12619 -1.4564 0.0203 
5  Frimodt-Moller et al 1973   33  5036   47  5761 -0.2191 0.0520 
6       Stein &amp; Aronson 1953  180  1361  372  1079 -0.9581 0.0099 
7      Vandiviere et al 1973    8  2537   10   619 -1.6338 0.2270 
8            TPT Madras 1980  505 87886  499 87892  0.0120 0.0040 
9      Coetzee &amp; Berjak 1968   29  7470   45  7232 -0.4717 0.0570 
10      Rosenthal et al 1961   17  1699   65  1600 -1.4012 0.0754 
11       Comstock et al 1974  186 50448  141 27197 -0.3408 0.0125 
12   Comstock &amp; Webster 1969    5  2493    3  2338  0.4466 0.5342 
13       Comstock et al 1976   27 16886   29 17825 -0.0173 0.0716 


Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3378 (SE = 0.1784)
tau (square root of estimated tau^2 value):      0.5812
I^2 (total heterogeneity / total variability):   92.07%
H^2 (total variability / sampling variability):  12.61

Test for Heterogeneity:
Q(df = 12) = 163.1649, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7452  0.1860  -4.0057  &lt;.0001  -1.1098  -0.3806  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

{&#x27;author&#x27;: array([&#x27;Aronson&#x27;, &#x27;Ferguson &amp; Simes&#x27;, &#x27;Rosenthal et al&#x27;,
       &#x27;Hart &amp; Sutherland&#x27;, &#x27;Frimodt-Moller et al&#x27;, &#x27;Stein &amp; Aronson&#x27;,
       &#x27;Vandiviere et al&#x27;, &#x27;TPT Madras&#x27;, &#x27;Coetzee &amp; Berjak&#x27;,
       &#x27;Rosenthal et al&#x27;, &#x27;Comstock et al&#x27;, &#x27;Comstock &amp; Webster&#x27;,
       &#x27;Comstock et al&#x27;], dtype=object), &#x27;year&#x27;: array([1948., 1949., 1960., 1977., 1973., 1953., 1973., 1980., 1968.,
       1961., 1974., 1969., 1976.]), &#x27;tpos&#x27;: array([ nan,   6.,   3.,  nan,  33., 180.,   8., 505.,  nan,  17., 186.,
        nan,  27.]), &#x27;tneg&#x27;: array([   nan,   300.,   228.,    nan,  5036.,  1361.,  2537., 87886.,
          nan,  1699., 50448.,    nan, 16886.]), &#x27;cpos&#x27;: array([ nan,  29.,  11.,  nan,  47., 372.,  10., 499.,  nan,  65., 141.,
        nan,  29.]), &#x27;cneg&#x27;: array([   nan,   274.,   209.,    nan,  5761.,  1079.,   619., 87892.,
          nan,  1600., 27197.,    nan, 17825.]), &#x27;or&#x27;: array([0.39,  nan,  nan, 0.23,  nan,  nan,  nan,  nan, 0.62,  nan,  nan,
       1.56,  nan]), &#x27;pval&#x27;: array([0.12,  nan,  nan,  nan,  nan,  nan,  nan,  nan,  nan,  nan,  nan,
       0.54,  nan]), &#x27;ci.lb&#x27;: array([ nan,  nan,  nan, 0.18,  nan,  nan,  nan,  nan, 0.39,  nan,  nan,
        nan,  nan]), &#x27;ci.ub&#x27;: array([ nan,  nan,  nan, 0.31,  nan,  nan,  nan,  nan, 1.  ,  nan,  nan,
        nan,  nan]), &#x27;ntot&#x27;: array([  262.,    nan,    nan, 26465.,    nan,    nan,    nan,    nan,
       14776.,    nan,    nan,  4839.,    nan])}

                 author year tpos  tneg cpos  cneg   or pval ci.lb ci.ub  ntot 
1               Aronson 1948   NA    NA   NA    NA 0.39 0.12    NA    NA   262 
2      Ferguson &amp; Simes 1949    6   300   29   274   NA   NA    NA    NA    NA 
3       Rosenthal et al 1960    3   228   11   209   NA   NA    NA    NA    NA 
4     Hart &amp; Sutherland 1977   NA    NA   NA    NA 0.23   NA  0.18  0.31 26465 
5  Frimodt-Moller et al 1973   33  5036   47  5761   NA   NA    NA    NA    NA 
6       Stein &amp; Aronson 1953  180  1361  372  1079   NA   NA    NA    NA    NA 
7      Vandiviere et al 1973    8  2537   10   619   NA   NA    NA    NA    NA 
8            TPT Madras 1980  505 87886  499 87892   NA   NA    NA    NA    NA 
9      Coetzee &amp; Berjak 1968   NA    NA   NA    NA 0.62   NA  0.39  1.00 14776 
10      Rosenthal et al 1961   17  1699   65  1600   NA   NA    NA    NA    NA 
11       Comstock et al 1974  186 50448  141 27197   NA   NA    NA    NA    NA 
12   Comstock &amp; Webster 1969   NA    NA   NA    NA 1.56 0.54    NA    NA  4839 
13       Comstock et al 1976   27 16886   29 17825   NA   NA    NA    NA    NA 
        yi     vi 
1       NA     NA 
2  -1.6662 0.2081 
3  -1.3863 0.4334 
4       NA     NA 
5  -0.2191 0.0520 
6  -0.9581 0.0099 
7  -1.6338 0.2270 
8   0.0120 0.0040 
9       NA     NA 
10 -1.4012 0.0754 
11 -0.3408 0.0125 
12      NA     NA 
13 -0.0173 0.0716 

                  author    year   tpos  ...     ntot        yi        vi
0                Aronson  1948.0    NaN  ...    262.0 -0.941609  0.366781
1       Ferguson &amp; Simes  1949.0    6.0  ...      NaN -1.666191  0.208132
2        Rosenthal et al  1960.0    3.0  ...      NaN -1.386294  0.433413
3      Hart &amp; Sutherland  1977.0    NaN  ...  26465.0 -1.469676  0.019232
4   Frimodt-Moller et al  1973.0   33.0  ...      NaN -0.219141  0.051952
5        Stein &amp; Aronson  1953.0  180.0  ...      NaN -0.958122  0.009905
6       Vandiviere et al  1973.0    8.0  ...      NaN -1.633776  0.227010
7             TPT Madras  1980.0  505.0  ...      NaN  0.012021  0.004007
8       Coetzee &amp; Berjak  1968.0    NaN  ...  14776.0 -0.478036  0.057701
9        Rosenthal et al  1961.0   17.0  ...      NaN -1.401210  0.075422
10        Comstock et al  1974.0  186.0  ...      NaN -0.340850  0.012525
11    Comstock &amp; Webster  1969.0    NaN  ...   4839.0  0.444686  0.526563
12        Comstock et al  1976.0   27.0  ...      NaN -0.017342  0.071635

[13 rows x 13 columns]

Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3408 (SE = 0.1798)
tau (square root of estimated tau^2 value):      0.5838
I^2 (total heterogeneity / total variability):   92.18%
H^2 (total variability / sampling variability):  12.80

Test for Heterogeneity:
Q(df = 12) = 167.4513, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7472  0.1867  -4.0015  &lt;.0001  -1.1132  -0.3812  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>conv.wald</dd>
<dt>R reference cases</dt><dd>66</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>66 of the 66 R cases matched, 0 did not; 0 of the 66 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#conv_wald">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.conv_wald(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/conv.wald.html"><code>conv.wald</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/conv.wald.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/conv_wald.html"><code>conv_wald</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/conv.wald.html"><code>conv.wald</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/conv.wald.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>conv.wald</code>.</p>
<p>R help page: <a href="topics/conv.wald.html"><code>conv.wald</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
