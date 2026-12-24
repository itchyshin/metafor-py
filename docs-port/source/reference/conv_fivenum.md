```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `conv_fivenum`

```{raw} html
<p class="rd-title sig-summary">Estimate Means and Standard Deviations from Five-Number Summary Values</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.conv_fivenum(</span><span class="sig-l">    min=None, q1=None, median=None, q3=None, max=None, n=None, data=None,</span><span class="sig-l">    include=None, method=&quot;default&quot;, dist=&quot;norm&quot;, transf=True, test=True,</span><span class="sig-l">    var_names=(&#x27;mean&#x27;, &#x27;sd&#x27;), append=True, replace=&quot;ifna&quot;, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/conv.py#L1030-L1466">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/conv.fivenum.html"><code>conv.fivenum</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Estimate means and SDs from five-number summary values.

Estimates means and standard deviations (SDs) from the minimum, lower
quartile, median, upper quartile and maximum of a sample, together with
the sample size (R: ``conv.fivenum()``). This is useful when studies
report such summaries instead of means and SDs. Only a subset of the
values need be available for a study.

With ``method=&quot;default&quot;`` (the same as ``&quot;luo/wan/shi&quot;``), three cases
are distinguished:

* min, median, max: mean from Luo et al. (2016), eq. 7; SD from Wan et
  al. (2014), eq. 9.
* q1, median, q3: mean from Luo et al. (2016), eq. 11; SD from Wan et
  al. (2014), eq. 16.
* all five values: mean from Luo et al. (2016), eq. 15; SD from Shi et
  al. (2020a), eq. 10.

The median is not needed for the SD, so an SD can be estimated even if the
median is missing. The sample size must be at least 5; other studies
are skipped. The function checks that ``min &lt;= q1 &lt;= median &lt;= q3 &lt;= max``
and raises an error otherwise.

Parameters
----------
min : array_like or str, optional
    Minimum values (or a column name in ``data``).
q1 : array_like or str, optional
    Lower (first) quartiles.
median : array_like or str, optional
    Medians.
q3 : array_like or str, optional
    Upper (third) quartiles.
max : array_like or str, optional
    Maximum values.
n : array_like or str, optional
    Sample sizes.
data : data frame, dict or None, optional
    Data containing the variables named in the other arguments.
include : array_like or str, optional
    Logical or 1-based numeric vector selecting the studies for which
    means and SDs are estimated.
method : str, default &quot;default&quot;
    ``&quot;default&quot;`` (same as ``&quot;luo/wan/shi&quot;``), ``&quot;hozo2005&quot;``,
    ``&quot;wan2014&quot;``, ``&quot;bland2015&quot;``, ``&quot;luo2016&quot;``, ``&quot;shi2020&quot;``,
    ``&quot;walter2007&quot;``, or one of the methods of the R packages estmeansd
    and metaBLUE, translated here: ``&quot;qe&quot;`` (quantile estimation),
    ``&quot;bc&quot;`` (Box-Cox), ``&quot;mln&quot;`` (unknown non-normal distribution) and
    ``&quot;blue&quot;`` (best linear unbiased estimators). ``&quot;bc&quot;`` and ``&quot;mln&quot;``
    are Monte Carlo methods that use R&#x27;s random number generator (set
    ``seed`` for reproducible results; with the same seed they give R&#x27;s
    values). For ``&quot;qe&quot;``, ``&quot;bc&quot;`` and ``&quot;mln&quot;`` the skewness test is not
    applied (except for ``&quot;qe&quot;`` with negative values), and a study for
    which the method fails gets NA.
dist : {&quot;norm&quot;, &quot;lnorm&quot;} or array_like, default &quot;norm&quot;
    Assumed distribution of the data: normal or log-normal. A vector
    allows different distributions for different studies. Only used
    with ``method=&quot;default&quot;``.
transf : bool, default True
    If True and ``dist=&quot;lnorm&quot;``, back-transform the estimated mean and
    SD of the log-transformed data to the raw scale with the
    bias-corrected method of Shi et al. (2020b).
test : bool, default True
    If True, exclude studies for which the test for skewness
    (Shi et al., 2023) is significant. Set False to include all studies;
    accuracy will tend to be poorer for apparently skewed data.
var_names : sequence of str, default (&quot;mean&quot;, &quot;sd&quot;)
    Names for the estimated means and SDs.
append : bool, default True
    If True and ``data`` is given, return ``data`` together with the
    estimates; if False, return only the two new variables.
replace : {&quot;ifna&quot;, &quot;all&quot;, &quot;complete&quot;} or bool, default &quot;ifna&quot;
    How existing values in ``var_names`` are handled (only relevant when
    ``data`` is given and the variables already exist). ``&quot;ifna&quot;`` (or
    False) fills only missing values. ``&quot;all&quot;`` (or True) replaces all
    values for which an estimate can be computed, but never overwrites a
    non-missing value with a missing one. ``&quot;complete&quot;`` replaces
    everything, including with missing values.
**ddd
    Only ``verbose`` and ``seed`` are accepted (they matter only for the
    R-package-based methods).

Returns
-------
data frame
    If ``data`` is None or ``append=False``: a data frame with the
    estimated means and SDs (``var_names``). Otherwise ``data`` with
    these variables added or filled in, following ``replace``. When
    missing values are filled in, the column carries an ``&quot;est&quot;``
    attribute flagging the estimated values, and the means column also
    carries the skewness test results (``&quot;tval&quot;``, ``&quot;crit&quot;``, ``&quot;sig&quot;``)
    and the assumed distribution (``&quot;dist&quot;``).

Notes
-----
The estimates are approximately unbiased under the distributional
assumptions, but more variable than directly reported means and SDs
(especially in the min/median/max case). Sampling variances computed as
if they were reported values therefore tend to be too small, so effect
sizes based on estimated means and SDs deserve a sensitivity analysis
(McGrath et al., 2023). Research on these methods is active, so
``&quot;default&quot;`` may change; set ``method=&quot;luo/wan/shi&quot;`` explicitly for
reproducibility.

See Also
--------
escalc : Compute effect sizes from means and SDs.
conv_delta : Transform estimates and variances with the delta method.

References
----------
Luo, D., Wan, X., Liu, J., &amp; Tong, T. (2016). Optimally estimating the
sample mean from the sample size, median, mid-range, and/or mid-quartile
range. *Statistical Methods in Medical Research*, 27(6), 1785-1805.

Wan, X., Wang, W., Liu, J., &amp; Tong, T. (2014). Estimating the sample
mean and standard deviation from the sample size, median, range and/or
interquartile range. *BMC Medical Research Methodology*, 14, 135.

Shi, J., Luo, D., Weng, H., et al. (2020a). Optimally estimating the
sample standard deviation from the five-number summary. *Research
Synthesis Methods*, 11(5), 641-654.

Shi, J., Tong, T., Wang, Y., &amp; Genton, M. G. (2020b). Estimating the mean
and variance from the five-number summary of a log-normal distribution.
*Statistics and Its Interface*, 13(4), 519-531.

Shi, J., Luo, D., Wan, X., et al. (2023). Detecting the skewness of data
from the five-number summary and its application in meta-analysis.
*Statistical Methods in Medical Research*, 32(7), 1338-1360.

McGrath, S., Katzenschlager, S., Zimmer, A. J., Seitel, A., Steele, R.,
&amp; Benedetti, A. (2023). Standard error estimation in meta-analysis of
studies reporting medians. *Statistical Methods in Medical Research*,
32(2), 373-388.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; nan = np.nan
&gt;&gt;&gt; out = mf.conv_fivenum(min=[2.0, 1.0], q1=[4.0, nan],
...                       median=[6.0, 5.0], q3=[8.0, nan],
...                       max=[10.0, 9.5], n=[40, 50])
&gt;&gt;&gt; np.round(out[&quot;mean&quot;], 3).tolist()
[6.0, 5.044]
&gt;&gt;&gt; np.round(out[&quot;sd&quot;], 3).tolist()
[2.331, 1.895]

Skewed summaries are skipped unless ``test=False``:

&gt;&gt;&gt; out = mf.conv_fivenum(min=[2.0], median=[6.0], max=[15.0], n=[40])
&gt;&gt;&gt; bool(np.isnan(out[&quot;mean&quot;][0]))
True
&gt;&gt;&gt; out = mf.conv_fivenum(min=[2.0], median=[6.0], max=[15.0], n=[40],
...                       test=False)
&gt;&gt;&gt; bool(np.isnan(out[&quot;mean&quot;][0]))
False</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python these four methods are translated from the R packages estmeansd and metaBLUE, so they run without those R packages.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>If data was not given or append=False, a data frame with two variables named var_names[0] (default &quot;mean&quot;) and var_names[1] (default &quot;sd&quot;) holding the estimated means and SDs. If data was given and append=True, the data frame is returned with these variables added or filled in. If a variable in var_names already exists and replace=&quot;ifna&quot; (or False), only its missing values are replaced with the estimates (where possible). With replace=&quot;all&quot; (or True), every value for which an estimate can be computed is replaced, but a non-missing value is never replaced with a missing one; replace=&quot;complete&quot; replaces all values. Per-column attributes are kept in the col_attrs of the result.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>col_attrs[&lt;mean or sd column&gt;][&quot;est&quot;]</code></td><td><code>attr &quot;est&quot;</code></td><td>Logical vector that is true for values that were estimated (added when missing values of an existing variable are replaced).</td></tr><tr><td><code>col_attrs[&lt;mean column&gt;][&quot;tval&quot;]</code></td><td><code>attr &quot;tval&quot;</code></td><td>Test statistic of the test for skewness.</td></tr><tr><td><code>col_attrs[&lt;mean column&gt;][&quot;crit&quot;]</code></td><td><code>attr &quot;crit&quot;</code></td><td>Critical value of the test for skewness.</td></tr><tr><td><code>col_attrs[&lt;mean column&gt;][&quot;sig&quot;]</code></td><td><code>attr &quot;sig&quot;</code></td><td>Whether the test for skewness was significant.</td></tr><tr><td><code>col_attrs[&lt;mean column&gt;][&quot;dist&quot;]</code></td><td><code>attr &quot;dist&quot;</code></td><td>The assumed distribution.</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The R examples translated line by line. The calls that use method=&quot;qe&quot;, &quot;bc&quot;, &quot;mln&quot; or &quot;blue&quot; are left out here, because they failed in R itself when this page was made (the optional R packages these methods need were not installed). The four methods are available in Python; see Details above.</p></div>
```

## Description

```{raw} html
<p>Function to estimate means and standard deviations from five-number summary values.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

conv_fivenum(
    min=None, q1=None, median=None, q3=None, max=None, n=None, data=None,
    include=None, method="default", dist="norm", transf=True, test=True,
    var_names=('mean', 'sd'), append=True, replace="ifna", **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="min" data-r="min"><td><code>min</code></td><td><code>min</code></td><td><code>None</code></td><td>Minimum values (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="q1" data-r="q1"><td><code>q1</code></td><td><code>q1</code></td><td><code>None</code></td><td>Lower (first) quartile values (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="median" data-r="median"><td><code>median</code></td><td><code>median</code></td><td><code>None</code></td><td>Median values (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="q3" data-r="q3"><td><code>q3</code></td><td><code>q3</code></td><td><code>None</code></td><td>Upper (third) quartile values (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="max" data-r="max"><td><code>max</code></td><td><code>max</code></td><td><code>None</code></td><td>Maximum values (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="n" data-r="n"><td><code>n</code></td><td><code>n</code></td><td><code>None</code></td><td>Sample sizes (array_like (list or numpy array), or a column name of data).</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>Optional data frame containing the variables given to the arguments above. A pandas DataFrame, dict of columns or the package&#x27;s own data frame is accepted.</td></tr><tr data-args="include" data-r="include"><td><code>include</code></td><td><code>include</code></td><td><code>None</code></td><td>Optional (logical or 1-based numeric) vector to specify the subset of studies for which means and standard deviations should be estimated.</td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;default&quot;</code></td><td>String to specify the method to use. Either &quot;default&quot; (same as &quot;luo/wan/shi&quot;, which is the current default), &quot;qe&quot;, &quot;bc&quot;, &quot;mln&quot; or &quot;blue&quot;. Can be abbreviated. See Details.<br><span class="small">Python: The values &quot;qe&quot;, &quot;bc&quot;, &quot;mln&quot; and &quot;blue&quot; are translated from the R packages estmeansd and metaBLUE and are available in Python. blue, bc and mln equal R to about 5e-15 (bc and mln with seed=); qe equals R to about 1e-10, or about 1e-5 when the gamma distribution is chosen (checked by an independent reviewer on fresh R 5.3-4 runs). Licence note: the main package is GPL-2.0-only. The estmeansd translation (methods qe, bc and mln) is the separate optional add-on metafor-estmeansd, GPL-3.0-or-later (see NOTICE).</span></td></tr><tr data-args="dist" data-r="dist"><td><code>dist</code></td><td><code>dist</code></td><td><code>&quot;norm&quot;</code></td><td>String to specify the assumed distribution for the underlying data (&quot;norm&quot; for a normal distribution or &quot;lnorm&quot; for a log-normal distribution). Can also be a vector of strings if different distributions are assumed for different studies. Only relevant when method=&quot;default&quot;.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>True</code></td><td>Whether the estimated means and standard deviations of the log-transformed data should be back-transformed as described by Shi et al. (2020b). Only relevant when dist=&quot;lnorm&quot; and method=&quot;default&quot;.</td></tr><tr data-args="test" data-r="test"><td><code>test</code></td><td><code>test</code></td><td><code>True</code></td><td>Whether a study should be excluded from the estimation if the test for skewness is significant (whether this is applicable depends on the method; see Details).</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>(&#x27;mean&#x27;, &#x27;sd&#x27;)</code></td><td>Two names: the name of the variable for the estimated means and the name of the variable for the estimated standard deviations.</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>Whether the data frame given via data should be returned together with the estimated values.</td></tr><tr data-args="replace" data-r="replace"><td><code>replace</code></td><td><code>replace</code></td><td><code>&quot;ifna&quot;</code></td><td>String or logical to specify how values in var_names should be replaced (&quot;ifna&quot; or False, &quot;all&quot; or True, or &quot;complete&quot;). Only relevant when data is given and the variables in var_names already exist in it. See Value.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments. Only verbose and seed are accepted; they matter only for the methods that rely on other R packages, which are not available.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>Various effect size measures require means and standard deviations (SDs) as input (for example raw or standardized mean differences, or ratios of means / response ratios; see escalc for details). For some studies, authors may not give means and SDs, but other statistics, such as the so-called five-number summary, consisting of the minimum, lower/first quartile, median, upper/third quartile and maximum of the sample values (plus the sample sizes). Occasionally, only a subset of these values is given.</p><p>This function estimates means and standard deviations from five-number summary values based on various methods described in the literature (Bland, 2015; Cai et al., 2021; Hozo et al., 2005; Luo et al., 2016; McGrath et al., 2020; Shi et al., 2020a; Walter &amp; Yao, 2007; Wan et al., 2014; Yang et al., 2022).</p><p>When method=&quot;default&quot; (which is the same as &quot;luo/wan/shi&quot;), the following methods are used:</p><h3 class="rd-sub">Case 1: Min, Median, Max</h3><p>If only the minimum, median and maximum are available for a study (plus the sample size), the function uses the method by Luo et al. (2016), equation (7), to estimate the mean and the method by Wan et al. (2014), equation (9), to estimate the SD.</p><h3 class="rd-sub">Case 2: Q1, Median, Q3</h3><p>If only the lower/first quartile, median and upper/third quartile are available for a study (plus the sample size), the function uses the method by Luo et al. (2016), equation (11), to estimate the mean and the method by Wan et al. (2014), equation (16), to estimate the SD.</p><h3 class="rd-sub">Case 3: Min, Q1, Median, Q3, Max</h3><p>If the full five-number summary is available for a study (plus the sample size), the function uses the method by Luo et al. (2016), equation (15), to estimate the mean and the method by Shi et al. (2020a), equation (10), to estimate the SD.</p><p>The median is not actually needed in the methods by Wan et al. (2014) and Shi et al. (2020a), so the SD can be estimated even if the median is unavailable (this can be useful if a study gives the mean directly, but instead of the SD, it gives the minimum/maximum and/or first/third quartile values).</p><p>The sample size must be at least 5 to apply these methods. Studies with a smaller sample size are not included in the estimation. The function also checks that $min \le q1 \le median \le q3 \le max$ and throws an error if any study is found where this is not the case.</p><h3 class="rd-sub">Test for Skewness</h3><p>The methods above were derived under the assumption that the data are normally distributed. Testing this assumption would require the raw data, but based on the three cases above, Shi et al. (2023) derived tests for skewness that only require the given quantile values and the sample sizes. These tests are carried out automatically. When test=True (the default), a study is excluded from the estimation if the test is significant. If all studies should be included, set test=False, but note that the accuracy of the methods will tend to be poorer when the data come from an apparently skewed (and hence non-normal) distribution.</p><h3 class="rd-sub">Log-Normal Distribution</h3><p>When dist=&quot;lnorm&quot;, the raw data are assumed to follow a log-normal distribution. In this case, the methods described by Shi et al. (2020b) are used to estimate the mean and SD of the log-transformed data for the three cases above. When transf=True (the default), the estimated mean and SD of the log-transformed data are back-transformed to the estimated mean and SD of the raw data (using the bias-corrected back-transformation described by Shi et al., 2020b). The test for skewness is also carried out when dist=&quot;lnorm&quot;, but now testing whether the log-transformed data show skewness.</p><h3 class="rd-sub">Alternative Methods</h3><p>The methods of the estmeansd package can be used instead to estimate means and SDs for the three cases above: the quantile estimation method (method=&quot;qe&quot;; McGrath et al., 2020), the Box-Cox method (method=&quot;bc&quot;; McGrath et al., 2020) and the method for unknown non-normal distributions (method=&quot;mln&quot;; Cai et al., 2021). These methods do not assume normally distributed data (so test is ignored), but they can only be used when the values are positive (except for the quantile estimation method, which also works with negative values but then assumes normality, so the skewness test is applied when test=True). All of these methods may struggle when some of the values are equal (many ties or rounded values). The Box-Cox method and the method for unknown non-normal distributions use simulated data, so results change slightly on repeated runs unless the seed is set.</p><p>With method=&quot;blue&quot;, R uses the BLUE_s function of the metaBLUE package (Yang et al., 2022), which assumes normally distributed data (so the skewness test is applied when test=True).</p><p>The methods qe, bc and mln also need the optional Python add-on metafor-estmeansd (pip install ./addons/estmeansd from the repository); blue does not. Differences from R: the quantile estimation method (qe) uses SciPy for the gamma and beta quantile functions where R uses its own qgamma and qbeta, so qe agrees with R to about 1e-10 and, when the gamma distribution is chosen, to about 1e-5 (the worst case seen in an independent reviewer&#x27;s sweep of 300 random inputs was 1.7e-4); on a Mac with Apple&#x27;s own linear-algebra library R may take a different optimiser path than Python in rare cases. The estmeansd translation is the optional add-on metafor-estmeansd (GPL-3.0-or-later); install it from the addons/estmeansd folder of the repository to use qe, bc and mln (pip install ./addons/estmeansd).</p>
```

## Value

```{raw} html
<p>If the <code>data</code> argument was not specified or <code>append=FALSE</code>, a data frame with two variables called <code>var.names[1]</code> (by default <code>&quot;mean&quot;</code>) and <code>var.names[2]</code> (by default <code>&quot;sd&quot;</code>) with the estimated means and SDs.</p><p>If <code>data</code> was specified and <code>append=TRUE</code>, then the original data frame is returned. If <code>var.names[1]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the estimated means (where possible) and otherwise a new variable called <code>var.names[1]</code> is added to the data frame. Similarly, if <code>var.names[2]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the estimated SDs (where possible) and otherwise a new variable called <code>var.names[2]</code> is added to the data frame.</p><p>If <code>replace=&quot;all&quot;</code> (or <code>replace=TRUE</code>), then all values in <code>var.names[1]</code> and <code>var.names[2]</code> where an estimated mean and SD can be computed are replaced, even for cases where the value in <code>var.names[1]</code> and <code>var.names[2]</code> is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use <code>replace=&quot;complete&quot;</code>.</p><p>When missing values in <code>var.names[1]</code> are replaced, an attribute called <code>&quot;est&quot;</code> is added to the variable, which is a logical vector that is <code>TRUE</code> for values that were estimated. The same is done when missing values in <code>var.names[2]</code> are replaced.</p><p>Attributes called <code>&quot;tval&quot;</code>, <code>&quot;crit&quot;</code>, <code>&quot;sig&quot;</code>, and <code>&quot;dist&quot;</code> are also added to <code>var.names[1]</code> corresponding to the test statistic and critical value for the test for skewness, whether the test was significant, and the assumed distribution (for the quantile estimation method, this is the distribution that provides the best fit to the given values).</p>
```

## Note

```{raw} html
<p>A word of caution: under the given distributional assumptions, the estimated means and SDs are approximately unbiased, and so are effect size estimates computed from them (assuming the measure is unbiased when computed from directly given means and SDs). However, estimated means and SDs are less precise (more variable) than directly given ones (especially under case 1), so computing the sampling variance of a measure with equations that assume directly given means and SDs will tend to underestimate its actual sampling variance, giving too much weight to estimates based on estimated means and SDs (see also McGrath et al., 2023). It is therefore prudent to treat such effect size estimates with caution (for example, by examining in a moderator analysis whether studies that give means and SDs directly differ systematically from those where they had to be estimated, and/or as part of a sensitivity analysis). McGrath et al. (2023) also suggest bootstrapping to estimate the sampling variance of such effect size estimates (see the R package metamedian). Methods for estimating means and SDs from five-number summary values are an active area of research. Currently method=&quot;default&quot; is identical to method=&quot;luo/wan/shi&quot;, but this might change in the future; for reproducibility, set method=&quot;luo/wan/shi&quot; explicitly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Bland, M. (2015). Estimating mean and standard deviation from the sample size, three quartiles, minimum, and maximum. International Journal of Statistics in Medical Research, 4(1), 57-64. <a href="https://doi.org/10.6000/1929-6029.2015.04.01.6">https://doi.org/10.6000/1929-6029.2015.04.01.6</a></li><li>Cai, S., Zhou, J., &amp; Pan, J. (2021). Estimating the sample mean and standard deviation from order statistics and sample size in meta-analysis. Statistical Methods in Medical Research, 30(12), 2701-2719. <a href="https://doi.org/10.1177/09622802211047348">https://doi.org/10.1177/09622802211047348</a></li><li>Hozo, S. P., Djulbegovic, B. &amp; Hozo, I. (2005). Estimating the mean and variance from the median, range, and the size of a sample. BMC Medical Research Methodology, 5, 13. <a href="https://doi.org/10.1186/1471-2288-5-13">https://doi.org/10.1186/1471-2288-5-13</a></li><li>Luo, D., Wan, X., Liu, J. &amp; Tong, T. (2016). Optimally estimating the sample mean from the sample size, median, mid-range, and/or mid-quartile range. Statistical Methods in Medical Research, 27(6), 1785-1805. <a href="https://doi.org/10.1177/0962280216669183">https://doi.org/10.1177/0962280216669183</a></li><li>McGrath, S., Zhao, X., Steele, R., Thombs, B. D., Benedetti, A., &amp; the DEPRESsion Screening Data (DEPRESSD) Collaboration (2020). Estimating the sample mean and standard deviation from commonly reported quantiles in meta-analysis. Statistical Methods in Medical Research, 29(9), 2520-2537. <a href="https://doi.org/10.1177/0962280219889080">https://doi.org/10.1177/0962280219889080</a></li><li>McGrath, S., Katzenschlager, S., Zimmer, A. J., Seitel, A., Steele, R., &amp; Benedetti, A. (2023). Standard error estimation in meta-analysis of studies reporting medians. Statistical Methods in Medical Research, 32(2), 373-388. <a href="https://doi.org/10.1177/09622802221139233">https://doi.org/10.1177/09622802221139233</a></li><li>Shi, J., Luo, D., Weng, H., Zeng, X.-T., Lin, L., Chu, H. &amp; Tong, T. (2020a). Optimally estimating the sample standard deviation from the five-number summary. Research Synthesis Methods, 11(5), 641-654. <a href="https://doi.org/https://doi.org/10.1002/jrsm.1429">https://doi.org/https://doi.org/10.1002/jrsm.1429</a></li><li>Shi, J., Tong, T., Wang, Y. &amp; Genton, M. G. (2020b). Estimating the mean and variance from the five-number summary of a log-normal distribution. Statistics and Its Interface, 13(4), 519-531. <a href="https://doi.org/10.4310/sii.2020.v13.n4.a9">https://doi.org/10.4310/sii.2020.v13.n4.a9</a></li><li>Shi, J., Luo, D., Wan, X., Liu, Y., Liu, J., Bian, Z. &amp; Tong, T. (2023). Detecting the skewness of data from the five-number summary and its application in meta-analysis. Statistical Methods in Medical Research, 32(7), 1338-1360. <a href="https://doi.org/10.1177/09622802231172043">https://doi.org/10.1177/09622802231172043</a></li><li>Walter, S. D. &amp; Yao, X. (2007). Effect sizes can be calculated for studies reporting ranges for outcome variables in systematic reviews. Journal of Clinical Epidemiology, 60(8), 849-852. <a href="https://doi.org/10.1016/j.jclinepi.2006.11.003">https://doi.org/10.1016/j.jclinepi.2006.11.003</a></li><li>Wan, X., Wang, W., Liu, J. &amp; Tong, T. (2014). Estimating the sample mean and standard deviation from the sample size, median, range and/or interquartile range. BMC Medical Research Methodology, 14, 135. <a href="https://doi.org/10.1186/1471-2288-14-135">https://doi.org/10.1186/1471-2288-14-135</a></li><li>Yang, X., Hutson, A. D., &amp; Wang, D. (2022). A generalized BLUE approach for combining location and scale information in a meta-analysis. Journal of Applied Statistics, 49(15), 3846-3867. <a href="https://doi.org/10.1080/02664763.2021.1967890">https://doi.org/10.1080/02664763.2021.1967890</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/conv.fivenum.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import escalc, rma, predict, conv_fivenum
from metafor._rhelp import R_NA

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def mkdat(q3=(None, 10, 10, None), mx=(14, None, 14, None)):
    return dict(case=na(1, 2, 3, None), min=na(2, None, 2, None), q1=na(None, 4, 4, None), median=na(6, 6, 6, None),
                q3=na(*q3), max=na(*mx), mean=na(None, None, None, 7.0), sd=na(None, None, None, 4.2),
                n=na(20, 20, 20, 20))

def attrs_of(dat, col):
    # R: data.frame(attributes(dat$mean)); the per-column attributes tval and crit
    ca = getattr(dat, "col_attrs", None) or {}
    return {k: np.round(np.asarray(v, float), 3) for k, v in ca.get(col, {}).items() if k in ("tval", "crit")}   # R: dfround(..., digits=3)

# example data frame
dat = mkdat()
print(dat)

# note that study 4 provides the mean and SD directly, while studies 1-3 provide five-number
# summary values or a subset thereof (corresponding to cases 1-3 above)

# estimate means/SDs (note: existing values in 'mean' and 'sd' are not touched)
dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat)
print(dat.to_pandas())

# check attributes (none of the tests are significant, so means/SDs are estimated for studies 1-3)
print(attrs_of(dat, "mean"))

# calculate the log transformed coefficient of variation and corresponding sampling variance
dat = escalc(measure="CVLN", mi="mean", sdi="sd", ni="n", data=dat)
print(dat)

# fit equal-effects model to the estimates
res = None
res = rma("yi", "vi", data=dat, method="EE")
print(res)

# estimated coefficient of variation (with 95% CI)
print(predict(res, transf=np.exp, digits=2))

############################################################################

# example data frame
dat = mkdat()
print(dat)

# try out different methods
print(conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat).to_pandas())
# L46-L50 (set.seed(1234); conv.fivenum(..., method="qe"/"bc"/"mln"/"blue")) ERROR in R itself (the optional R
# packages that these methods need are not installed), so they are skipped.

############################################################################

# example data frame
dat = mkdat(q3=(None, 10, 14, None), mx=(14, None, 20, None))
print(dat)

# for study 3, the third quartile and maximum value suggest that the data have
# a right skewed distribution (they are much further away from the median than
# the minimum and first quartile)

# estimate means/SDs
dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat)
print(dat.to_pandas())

# note that the mean and SD are not estimated for study 3; this is because the
# test for skewness is significant for this study
print(attrs_of(dat, "mean"))

# estimate means/SDs, but assume that the data for study 3 come from a log-normal distribution
# and back-transform the estimated mean/SD of the log-transformed data back to the raw data
dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat,
                   dist=["norm", "norm", "lnorm", "norm"], replace="all")
print(dat.to_pandas())

# this works now because the test for skewness of the log-transformed data is not significant
print(attrs_of(dat, "mean"))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (54 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">{&#x27;case&#x27;: array([ 1.,  2.,  3., nan]), &#x27;min&#x27;: array([ 2., nan,  2., nan]), &#x27;q1&#x27;: array([nan,  4.,  4., nan]), &#x27;median&#x27;: array([ 6.,  6.,  6., nan]), &#x27;q3&#x27;: array([nan, 10., 10., nan]), &#x27;max&#x27;: array([14., nan, 14., nan]), &#x27;mean&#x27;: array([nan, nan, nan,  7.]), &#x27;sd&#x27;: array([nan, nan, nan, 4.2]), &#x27;n&#x27;: array([20., 20., 20., 20.])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.to_pandas())</code></p><pre class="out">   case  min   q1  median    q3   max      mean        sd     n
0   1.0  2.0  NaN     6.0   NaN  14.0  6.594468  3.211576  20.0
1   2.0  NaN  4.0     6.0  10.0   NaN  6.719500  4.787076  20.0
2   3.0  2.0  4.0     6.0  10.0  14.0  6.938841  3.679435  20.0
3   NaN  NaN  NaN     NaN   NaN   NaN  7.000000  4.200000  20.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(attrs_of(dat, &quot;mean&quot;))</code></p><pre class="out">{&#x27;tval&#x27;: array([0.333, 0.333, 0.491,   nan]), &#x27;crit&#x27;: array([0.416, 0.578, 0.666,   nan])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">  case min q1 median q3 max     mean       sd  n      yi     vi 
1    1   2 NA      6 NA  14 6.594468 3.211576 20 -0.6932 0.0382 
2    2  NA  4      6 10  NA 6.719500 4.787076 20 -0.3128 0.0517 
3    3   2  4      6 10  14 6.938841 3.679435 20 -0.6081 0.0404 
4   NA  NA NA     NA NA  NA 7.000000 4.200000 20 -0.4845 0.0443 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Equal-Effects Model (k = 4)

I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  0.60

Test for Heterogeneity:
Q(df = 3) = 1.7974, p-val = 0.6155

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.5405  0.1038  -5.2092  &lt;.0001  -0.7439  -0.3372  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, transf=np.exp, digits=2))</code></p><pre class="out">   pred  ci.lb  ci.ub 
 0.5824 0.4753 0.7138 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">{&#x27;case&#x27;: array([ 1.,  2.,  3., nan]), &#x27;min&#x27;: array([ 2., nan,  2., nan]), &#x27;q1&#x27;: array([nan,  4.,  4., nan]), &#x27;median&#x27;: array([ 6.,  6.,  6., nan]), &#x27;q3&#x27;: array([nan, 10., 10., nan]), &#x27;max&#x27;: array([14., nan, 14., nan]), &#x27;mean&#x27;: array([nan, nan, nan,  7.]), &#x27;sd&#x27;: array([nan, nan, nan, 4.2]), &#x27;n&#x27;: array([20., 20., 20., 20.])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_fivenum(min=&quot;min&quot;, q1=&quot;q1&quot;, median=&quot;median&quot;, q3=&quot;q3&quot;, max=&quot;max&quot;, n=&quot;n&quot;, data=dat).to_pandas())</code></p><pre class="out">   case  min   q1  median    q3   max      mean        sd     n
0   1.0  2.0  NaN     6.0   NaN  14.0  6.594468  3.211576  20.0
1   2.0  NaN  4.0     6.0  10.0   NaN  6.719500  4.787076  20.0
2   3.0  2.0  4.0     6.0  10.0  14.0  6.938841  3.679435  20.0
3   NaN  NaN  NaN     NaN   NaN   NaN  7.000000  4.200000  20.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">{&#x27;case&#x27;: array([ 1.,  2.,  3., nan]), &#x27;min&#x27;: array([ 2., nan,  2., nan]), &#x27;q1&#x27;: array([nan,  4.,  4., nan]), &#x27;median&#x27;: array([ 6.,  6.,  6., nan]), &#x27;q3&#x27;: array([nan, 10., 14., nan]), &#x27;max&#x27;: array([14., nan, 20., nan]), &#x27;mean&#x27;: array([nan, nan, nan,  7.]), &#x27;sd&#x27;: array([nan, nan, nan, 4.2]), &#x27;n&#x27;: array([20., 20., 20., 20.])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.to_pandas())</code></p><pre class="out">   case  min   q1  median    q3   max      mean        sd     n
0   1.0  2.0  NaN     6.0   NaN  14.0  6.594468  3.211576  20.0
1   2.0  NaN  4.0     6.0  10.0   NaN  6.719500  4.787076  20.0
2   3.0  2.0  4.0     6.0  14.0  20.0       NaN       NaN  20.0
3   NaN  NaN  NaN     NaN   NaN   NaN  7.000000  4.200000  20.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(attrs_of(dat, &quot;mean&quot;))</code></p><pre class="out">{&#x27;tval&#x27;: array([0.333, 0.333, 0.818,   nan]), &#x27;crit&#x27;: array([0.416, 0.578, 0.666,   nan])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.to_pandas())</code></p><pre class="out">   case  min   q1  median    q3   max      mean        sd     n
0   1.0  2.0  NaN     6.0   NaN  14.0  6.594468  3.211576  20.0
1   2.0  NaN  4.0     6.0  10.0   NaN  6.719500  4.787076  20.0
2   3.0  2.0  4.0     6.0  14.0  20.0  8.758702  6.740320  20.0
3   NaN  NaN  NaN     NaN   NaN   NaN  7.000000  4.200000  20.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(attrs_of(dat, &quot;mean&quot;))</code></p><pre class="out">{&#x27;tval&#x27;: array([0.333, 0.333, 0.353,   nan]), &#x27;crit&#x27;: array([0.416, 0.578, 0.666,   nan])}</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>conv.fivenum (all methods)</dd>
<dt>R reference cases</dt><dd>120</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>120 of the 120 R cases matched, 0 did not; 2 of the 120 are R errors, which Python also raised with the same text in 2 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>method qe, 6 cases (relative gaps 7e-8 to 3e-4): R&#x27;s L-BFGS-B stops at factr 1e7 and the gamma fit is sensitive to rounding in qgamma (SciPy&#x27;s inverse differs from R&#x27;s by up to 5e-16 relative).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Methods qe, bc and mln need the optional add-on <code>metafor</code>-estmeansd, which carries its own licence (GPL-3.0-or-later); the main package is GPL-2.0-only. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<dl class="ev">
<dt>Group</dt><dd>conv_fivenum (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>175 of the 175 compared R cases matched, 0 did not; 4 of the 175 are R errors, which Python also raised with the same text in 4; first comparison 170 of 175 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script; rerun on 9 December 2026 (1148 of 1238), after the repair of the jitter check of the comparison script, and rerun of the Python side only on 12 December 2026 (1149 of 1238); not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/profmat); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pf); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pf); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pf); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pf))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix reruns, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again the same day against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that differed in that rerun are classed in its record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and then differed only by a number that R itself does not reproduce, after the label problem was fixed. On 9 December 2026 the jitter check of the comparison script was repaired after the results were seen (not blind): the check in R now also perturbs the block that the nearest-positive-definite step works on, and only the result of that check was regenerated. In the rerun of the Python side that day, after further fixes to the package, 1148 of 1238 matched: 1 case changed to matched (matreg 1) and none to not matched; the record classes the 90 that differed as 33 differences of the package and 57 R numerical noise. On 12 December 2026, after further fixes to the package, the Python side alone was run again: 1149 of 1238 matched, 3 cases changed to matched (plot_profile 1, confint 2) and 2 to not matched (pls/bcg-scale-ablatc-ML/alpha=1/print, pls/bcg-scale-ablatc-ML/alpha=2); the record classes the 89 that differed as 38 differences of the package and 51 R numerical noise. After the fixes to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched (matreg 5, confint_matreg 2, summary_matreg 1, predict_matreg 2) and none to not matched, and 1159 of 1238 match (79 do not). The 79 that still differ are classed in the record as 35 differences of the package and 44 R numerical noise by the same rule. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 5 cases changed to matched and none to not matched; the comparison as a whole then matched 1164 of 1246 cases (1159 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 9, 12 and 13 December have not been independently verified): the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the 49 &#x27;R noise&#x27; cases of that rerun were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and those runs are tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 170 of 175; the rerun of 13 December matched 175 of 175; the rerun of 15 December matched 175 of 175; the rerun of 17 December matched 175 of 175; the post-fix rerun matched 175 of 175. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, the default grid of profile() is set with R&#x27;s qnorm(0.995), and the critical value of confint for selmodel uses R&#x27;s qnorm, both bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 1173 of its 1238 compared cases (1164 of 1238 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 61 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1173 of 1238 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1234 of 1238 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#conv_fivenum">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.conv_fivenum(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/conv.fivenum.html"><code>conv.fivenum</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/conv.fivenum.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/conv_fivenum.html"><code>conv_fivenum</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> stepcon LRT refit decided by rounding; conv.fivenum qe carry-over</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/conv.fivenum.html"><code>conv.fivenum</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/conv.fivenum.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>conv.fivenum</code>.</p>
<p>R help page: <a href="topics/conv.fivenum.html"><code>conv.fivenum</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
