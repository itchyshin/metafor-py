```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `aggregate`

```{raw} html
<p class="rd-title sig-summary">Aggregate Multiple Estimates Within Studies</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.aggregate(x, *args, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L439-L445">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/aggregate.escalc.html"><code>aggregate.escalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: aggregate() for escalc objects (aggregate.escalc).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An Escalc object (R class c(&quot;escalc&quot;,&quot;data.frame&quot;)) that contains the (selected) variables aggregated to the cluster level. The object is formatted and printed with print_escalc() (or print()).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to aggregate multiple estimates belonging to the same study (or to the same level of some other clustering variable) into a single combined estimate.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'escalc'
aggregate_escalc(
    x, cluster=None, time=None, obs=None, V=None, struct="CS", rho=None,
    phi=None, weighted=True, checkpd=True, fun=None, na_rm=True, addk=False,
    subset=None, select=None, digits, var_names=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an Escalc object (as created by escalc()).</td></tr><tr data-args="" data-r="cluster"><td><em>not an argument of aggregate</em></td><td><code>cluster</code></td><td><code>n/a</code></td><td>vector to specify the clustering variable (e.g., study). A string names a column of x; a callable receives the columns and returns the variable.<br><span class="small">Python: Required.</span><br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>cluster</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="time"><td><em>not an argument of aggregate</em></td><td><code>time</code></td><td><code>n/a</code></td><td>optional vector to specify the time points (only relevant when struct=&quot;CAR&quot;, &quot;CS+CAR&quot;, or &quot;CS*CAR&quot;). Can also name a column of x.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>time</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="obs"><td><em>not an argument of aggregate</em></td><td><code>obs</code></td><td><code>n/a</code></td><td>optional vector to distinguish different estimates measured at the same time point (only relevant when struct=&quot;CS*CAR&quot;). Can also name a column of x.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>obs</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="V"><td><em>not an argument of aggregate</em></td><td><code>V</code></td><td><code>n/a</code></td><td>optional argument to specify the variance-covariance matrix of the sampling errors. If unspecified, argument struct is used to specify the variance-covariance structure.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>V</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="struct"><td><em>not an argument of aggregate</em></td><td><code>struct</code></td><td><code>n/a</code></td><td>string to specify the variance-covariance structure of the sampling errors within the same cluster (either &quot;ID&quot;, &quot;CS&quot;, &quot;CAR&quot;, &quot;CS+CAR&quot;, or &quot;CS*CAR&quot;). See &#x27;Details&#x27;.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>struct</code>, default <code>&quot;CS&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="rho"><td><em>not an argument of aggregate</em></td><td><code>rho</code></td><td><code>n/a</code></td><td>value of the correlation of the sampling errors within clusters (when struct=&quot;CS&quot;, &quot;CS+CAR&quot;, or &quot;CS*CAR&quot;). Can also be a vector with the value of the correlation for each cluster.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>rho</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="phi"><td><em>not an argument of aggregate</em></td><td><code>phi</code></td><td><code>n/a</code></td><td>value of the autocorrelation of the sampling errors within clusters (when struct=&quot;CAR&quot;, &quot;CS+CAR&quot;, or &quot;CS*CAR&quot;). Can also be a vector with the value of the autocorrelation for each cluster.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>phi</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="weighted"><td><em>not an argument of aggregate</em></td><td><code>weighted</code></td><td><code>n/a</code></td><td>logical to specify whether estimates within clusters should be aggregated using inverse-variance weighting (the default is True). If set to False, unweighted averages are computed.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>weighted</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="checkpd"><td><em>not an argument of aggregate</em></td><td><code>checkpd</code></td><td><code>n/a</code></td><td>logical to specify whether to check that the variance-covariance matrices of the sampling errors within clusters are positive definite (the default is True).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>checkpd</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="fun"><td><em>not an argument of aggregate</em></td><td><code>fun</code></td><td><code>n/a</code></td><td>optional sequence of three functions for aggregating other variables besides the estimates within clusters (for numeric/integer variables, for logicals, and for all other types, respectively).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>fun</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="na.rm"><td><em>not an argument of aggregate</em></td><td><code>na.rm</code></td><td><code>n/a</code></td><td>logical to specify whether missing values should be removed before aggregating values within clusters (the default is True). Can also be a pair of logicals (the first pertaining to the estimates, the second to all other variables).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>na_rm</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="addk"><td><em>not an argument of aggregate</em></td><td><code>addk</code></td><td><code>n/a</code></td><td>logical to specify whether to add the cluster size as a new variable (called ki) to the dataset (the default is False).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>addk</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="subset"><td><em>not an argument of aggregate</em></td><td><code>subset</code></td><td><code>n/a</code></td><td>optional (logical or numeric) vector to specify the subset of rows to include when aggregating the estimates (numeric values are 1-based row numbers, negative values exclude rows, as in R).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>subset</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="select"><td><em>not an argument of aggregate</em></td><td><code>select</code></td><td><code>n/a</code></td><td>optional vector to specify the names (or 0-based positions) of the variables to include in the aggregated dataset.<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>select</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="digits"><td><em>not an argument of aggregate</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>digits</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="var.names"><td><em>not an argument of aggregate</em></td><td><code>var.names</code></td><td><code>n/a</code></td><td>optional vector with two strings to specify the name of the variable that contains the estimates and the name of the variable with the corresponding sampling variances (when unspecified, the function attempts to set these automatically based on the object).<br><span class="small">Python: taken by <a href="aggregate_escalc.html"><code>aggregate_escalc</code></a> (<code>var_names</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: aggregate_escalc() takes no further arguments; unknown keyword arguments raise an error.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>In meta-analyses, one can often extract multiple estimates from the same study. Ideally, such structures should be analyzed using an appropriate multilevel/multivariate model as can be fitted with the rma_mv() function. However, there may occasionally be reasons for aggregating multiple estimates belonging to the same study (or to the same level of some other clustering variable) into a single combined estimate. The present function can be used for this purpose.</p><p>The input must be an Escalc object; a plain data frame does not work. One can turn a regular data frame (containing the estimates and the corresponding sampling variances) into an Escalc object with the escalc() function (e.g., escalc(measure=&quot;SMD&quot;, yi=&quot;yi&quot;, vi=&quot;vi&quot;, data=df)). See the &#x27;Examples&#x27; below for an illustration of this.</p><p>The cluster variable is used to specify which estimates belong to the same study/cluster.</p><p>In the simplest case, the estimates within clusters (or, to be precise, their sampling errors) are assumed to be independent. This is usually a safe assumption as long as each study participant (or whatever the study units are) only contributes data to a single estimate. For example, if a study provides effect size estimates for male and female subjects separately, then the sampling errors can usually be assumed to be independent. In this case, one can set struct=&quot;ID&quot; and multiple estimates within the same cluster are combined using standard inverse-variance weighting (i.e., using weighted least squares) under the assumption of independence.</p><p>In other cases, the estimates within clusters cannot be assumed to be independent. For example, if multiple effect size estimates are computed for the same group of subjects (e.g., based on different scales to measure some construct of interest), then the estimates are likely to be correlated. If the actual correlation between the estimates is unknown, one can often still make an educated guess and set argument rho to this value, which is then assumed to be the same for all pairs of estimates within clusters when struct=&quot;CS&quot; (for a compound symmetric structure). Multiple estimates within the same cluster are then combined using inverse-variance weighting taking their correlation into consideration (i.e., using generalized least squares). One can also specify a different value of rho for each cluster by passing a vector (of the same length as the number of clusters) to this argument.</p><p>If multiple effect size estimates are computed for the same group of subjects at different time points, then it may be more sensible to assume that the correlation between the estimates decreases as a function of the distance between the time points. If so, one can specify struct=&quot;CAR&quot; (for a continuous-time autoregressive structure), set phi to the autocorrelation (for two estimates one time-unit apart), and use argument time to specify the actual time points corresponding to the estimates. The correlation between two estimates, y_it and y_it&#x27;, in the ith cluster, with time points time_it and time_it&#x27;, is then given by φ^|time_it − time_it&#x27;|. One can also specify a different value of phi for each cluster by passing a vector (of the same length as the number of clusters) to this argument.</p><p>One can also combine the compound symmetric and autoregressive structures if there are multiple time points and multiple effect size estimates available at these time points. One option is struct=&quot;CS+CAR&quot;. In this case, one must specify the time argument and both rho and phi. The correlation between two estimates, y_it and y_it&#x27;, in the ith cluster, with time points time_it and time_it&#x27;, is then given by ρ + (1 − ρ) φ^|time_it − time_it&#x27;|.</p><p>Alternatively, one can specify struct=&quot;CS*CAR&quot;. In this case, one must specify both the time and obs arguments and both rho and phi. The correlation between two estimates, y_ijt and y_ijt&#x27;, with the same value for obs but different values for time, is then given by φ^|time_ijt − time_ijt&#x27;|, the correlation between two estimates, y_ijt and y_ij&#x27;t, with different values for obs but the same value for time, is then given by ρ, and the correlation between two estimates, y_ijt and y_ij&#x27;t&#x27;, with different values for obs and different values for time, is then given by ρ × φ^|time_ijt − time_ijt&#x27;|.</p><p>Finally, if one actually knows the correlation (and hence the covariance) between each pair of estimates (or has an approximation thereof), one can also specify the entire variance-covariance matrix of the estimates (or more precisely, their sampling errors) via the V argument (in this case, arguments struct, time, obs, rho, and phi are ignored). Note that the vcalc() function can be used to construct such a V matrix and provides even more flexibility for specifying various types of dependencies. See the &#x27;Examples&#x27; below for an illustration of this.</p><p>Instead of using inverse-variance weighting (i.e., weighted/generalized least squares) to combine the estimates within clusters, one can set weighted=False in which case the estimates are averaged within clusters without any weighting (although the correlations between estimates as specified are still taken into consideration).</p><p>Other variables (besides the estimates) will also be aggregated to the cluster level. By default, numeric/integer type variables are averaged, logicals are also averaged (yielding the proportion of True values), and for all other types of variables (e.g., strings or factors) the most frequent category/level is returned. One can also specify three functions via the fun argument for aggregating variables belonging to these three types.</p><p>Argument na_rm controls how missing values should be handled. By default, any missing estimates are first removed before aggregating the non-missing values within each cluster. The same applies when aggregating the other variables. One can also specify a pair of logicals for the na_rm argument to control how missing values should be handled when aggregating the estimates and when aggregating all other variables.</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;escalc&quot;,&quot;data.frame&quot;)</code> that contains the (selected) variables aggregated to the cluster level.</p><p>The object is formatted and printed with the <code>print</code> function.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="vcalc.html"><code>vcalc</code></a>: build a covariance matrix for dependent effect sizes</li><li><a href="summary_escalc.html"><code>summary_escalc</code></a>: add standard errors, test statistics and confidence limits to the effect sizes</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/aggregate.escalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, vcalc, aggregate_escalc

### copy data into 'dat' and examine data  (the metadat data sets are escalc objects in R; wrap them here)
dk = load_dataset("dat.konstantopoulos2011")
dat = escalc(measure="GEN", yi="yi", vi="vi", data=dk)

### aggregate estimates to the district level, assuming independent sampling
### errors for multiples studies/schools within the same district
agg = aggregate_escalc(dat, cluster="district", struct="ID", addk=True)
print(agg)

### copy data into 'dat' and examine data
da = load_dataset("dat.assink2016")

### note: 'dat' is an 'escalc' object
# Python: class(dat) is not translated

### turn 'dat' into a regular data frame
# Python: as.data.frame() is not needed, da holds plain columns

### turn data frame into an 'escalc' object
dat = escalc(measure="SMD", yi="yi", vi="vi", data=da)

### aggregate the estimates to the study level, assuming a CS structure for
### the sampling errors within studies with a correlation of 0.6
agg = aggregate_escalc(dat, cluster="study", rho=0.6)
print(agg)

### use vcalc() and then the V argument
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)
agg = aggregate_escalc(dat, cluster="study", V=V)
print(agg)

### use a correlation of 0.7 for effect sizes corresponding to the same type of
### delinquent behavior and a correlation of 0.5 for effect sizes corresponding
### to different types of delinquent behavior
V = vcalc("vi", cluster="study", type="deltype", obs="esid", data=dat, rho=[0.7, 0.5])
agg = aggregate_escalc(dat, cluster="study", V=V)
print(agg)

### reshape 'dat.ishak2007' into long format (R: reshape(direction="long", ...), then order, drop NA yi)
di = load_dataset("dat.ishak2007")
rows = []
for t in range(1, 5):
    for i in range(len(di["study"])):
        rows.append((str(di["study"][i]), float(di["mdur"][i]), float(di["mbase"][i]), t,
                     float(di["y%di" % t][i]), float(di["v%di" % t][i])))
rows.sort(key=lambda r: (r[0], r[3]))
rows = [r for r in rows if not np.isnan(r[4])]
long = dict(study=np.array([r[0] for r in rows], dtype=object), mdur=np.array([r[1] for r in rows]),
            mbase=np.array([r[2] for r in rows]), time=np.array([r[3] for r in rows], dtype=float),
            yi=np.array([r[4] for r in rows]), vi=np.array([r[5] for r in rows]))
print({k: v[:8] for k, v in long.items()})   # head(dat, 8)
# Python: wrap the long data in an escalc object, as reshape() keeps that class in R
dat = escalc(measure="GEN", yi="yi", vi="vi", data=long)

### aggregate the estimates to the study level, assuming a CAR structure for
### the sampling errors within studies with an autocorrelation of 0.9
agg = aggregate_escalc(dat, cluster="study", struct="CAR", time="time", phi=0.9)
print({k: np.asarray(agg[k])[:5] for k in ("mdur", "mbase", "time", "yi", "vi")})   # head(agg, 5)
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (80 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(agg)</code></p><pre class="out">   district school study   year      yi     vi ki 
1        11    2.5   2.5 1976.0 -0.1257 0.0324  4 
2        12    2.5   6.5 1989.0  0.0665 0.0040  4 
3        18    2.0  10.0 1994.0  0.3503 0.0067  3 
4        27    2.5  13.5 1976.0  0.4997 0.0014  4 
5        56    2.5  17.5 1997.0  0.0510 0.0015  4 
6        58    6.0  25.0 1976.0 -0.0418 0.0010 11 
7        71    2.0  32.0 1997.0  0.8855 0.0039  3 
8        86    4.5  37.5 1997.0 -0.0288 0.0001  8 
9        91    3.5  44.5 2000.0  0.2505 0.0018  6 
10      108    3.0  50.0 2000.0  0.0150 0.0061  5 
11      644    2.5  54.5 1994.5  0.1619 0.0187  4 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(agg)</code></p><pre class="out">   study esid   id      yi     vi pubstatus  year deltype 
1      1  3.5  3.5  0.1629 0.0197         1   4.5 general 
2      2  2.0  8.0  0.4060 0.0056         1   1.5 general 
3      3  5.5 14.5  1.0790 0.0832         1  -7.7 general 
4      4  1.0 20.0 -0.0447 0.0331         1  -7.5 general 
5      5  1.0 21.0  1.5490 0.1384         1 -11.5 general 
6      6  3.0 24.0 -0.0550 0.0214         1   5.5 general 
7      7  3.5 29.5  1.0072 0.0545         1   3.5 general 
8      8  1.0 33.0  0.3695 0.0199         1   1.5 general 
9      9  1.5 34.5  0.1379 0.0271         1   5.5 general 
10    10  3.0 38.0  0.1167 0.0107         1   4.5 general 
11    11 11.5 51.5  0.5258 0.0114         0  -6.5 general 
12    12  3.0 65.0  0.2805 0.0028         0   4.5   overt 
13    13  1.5 68.5  0.3018 0.0110         1  -3.5 general 
14    14  3.5 72.5  0.0356 0.0014         1  -1.5 general 
15    15  2.0 77.0  0.0908 0.1269         1 -13.5 general 
16    16  8.5 86.5  0.0181 0.0169         1   2.5  covert 
17    17  3.5 97.5 -0.0552 0.0072         1   5.5 general </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(agg)</code></p><pre class="out">   study esid   id      yi     vi pubstatus  year deltype 
1      1  3.5  3.5  0.1629 0.0197         1   4.5 general 
2      2  2.0  8.0  0.4060 0.0056         1   1.5 general 
3      3  5.5 14.5  1.0790 0.0832         1  -7.7 general 
4      4  1.0 20.0 -0.0447 0.0331         1  -7.5 general 
5      5  1.0 21.0  1.5490 0.1384         1 -11.5 general 
6      6  3.0 24.0 -0.0550 0.0214         1   5.5 general 
7      7  3.5 29.5  1.0072 0.0545         1   3.5 general 
8      8  1.0 33.0  0.3695 0.0199         1   1.5 general 
9      9  1.5 34.5  0.1379 0.0271         1   5.5 general 
10    10  3.0 38.0  0.1167 0.0107         1   4.5 general 
11    11 11.5 51.5  0.5258 0.0114         0  -6.5 general 
12    12  3.0 65.0  0.2805 0.0028         0   4.5   overt 
13    13  1.5 68.5  0.3018 0.0110         1  -3.5 general 
14    14  3.5 72.5  0.0356 0.0014         1  -1.5 general 
15    15  2.0 77.0  0.0908 0.1269         1 -13.5 general 
16    16  8.5 86.5  0.0181 0.0169         1   2.5  covert 
17    17  3.5 97.5 -0.0552 0.0072         1   5.5 general </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(agg)</code></p><pre class="out">   study esid   id      yi     vi pubstatus  year deltype 
1      1  3.5  3.5  0.1275 0.0190         1   4.5 general 
2      2  2.0  8.0  0.3922 0.0059         1   1.5 general 
3      3  5.5 14.5  0.9909 0.0783         1  -7.7 general 
4      4  1.0 20.0 -0.0447 0.0331         1  -7.5 general 
5      5  1.0 21.0  1.5490 0.1384         1 -11.5 general 
6      6  3.0 24.0 -0.0838 0.0193         1   5.5 general 
7      7  3.5 29.5  1.0821 0.0573         1   3.5 general 
8      8  1.0 33.0  0.3695 0.0199         1   1.5 general 
9      9  1.5 34.5  0.1372 0.0287         1   5.5 general 
10    10  3.0 38.0  0.1025 0.0102         1   4.5 general 
11    11 11.5 51.5  0.4522 0.0093         0  -6.5 general 
12    12  3.0 65.0  0.2840 0.0028         0   4.5   overt 
13    13  1.5 68.5  0.3016 0.0117         1  -3.5 general 
14    14  3.5 72.5  0.0334 0.0012         1  -1.5 general 
15    15  2.0 77.0  0.0827 0.1359         1 -13.5 general 
16    16  8.5 86.5 -0.2268 0.0176         1   2.5  covert 
17    17  3.5 97.5 -0.0914 0.0071         1   5.5 general </pre><p class="small ex-call">Printed by <code class="ex-call-src">print({k: v[:8] for k, v in long.items()})</code></p><pre class="out">{&#x27;study&#x27;: array([&#x27;Alegret (2001)&#x27;, &#x27;Barichella (2003)&#x27;, &#x27;Barichella (2003)&#x27;,
       &#x27;Berney (2002)&#x27;, &#x27;Burchiel (1999)&#x27;, &#x27;Burchiel (1999)&#x27;,
       &#x27;Burchiel (1999)&#x27;, &#x27;Chen (2003)&#x27;], dtype=object), &#x27;mdur&#x27;: array([16.1, 13.5, 13.5, 13.6, 13.6, 13.6, 13.6, 12.1]), &#x27;mbase&#x27;: array([53.6, 45.3, 45.3, 45.6, 48. , 48. , 48. , 65.7]), &#x27;time&#x27;: array([1., 1., 3., 1., 1., 2., 3., 2.]), &#x27;yi&#x27;: array([-33.4, -20. , -30. , -21.1, -20. , -20. , -18. , -32.9]), &#x27;vi&#x27;: array([ 14.3,   7.3,   5.7,   7.3,   8. ,   8. ,   5. , 125. ])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print({k: np.asarray(agg[k])[:5] for k in (&quot;mdur&quot;, &quot;mbase&quot;, &quot;time&quot;, &quot;yi&quot;, &quot;vi&quot;)})</code></p><pre class="out">{&#x27;mdur&#x27;: array([16.1, 13.5, 13.6, 13.6, 12.1]), &#x27;mbase&#x27;: array([53.6, 45.3, 45.6, 48. , 65.7]), &#x27;time&#x27;: array([1., 2., 1., 2., 2.]), &#x27;yi&#x27;: array([-33.4       , -28.13718332, -21.1       , -17.22907957,
       -32.9       ]), &#x27;vi&#x27;: array([ 14.3       ,   5.61151079,   7.3       ,   4.56237127,
       125.        ])}</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>aggregate() on escalc objects (struct CS, CAR, CS+CAR, ID, V; weighted; rho variants; edges)</dd>
<dt>R reference cases</dt><dd>28</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>28 of the 28 R cases matched, 0 did not; 8 of the 28 are R errors, which Python also raised with the same text in 8 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. These counts include 2 cases that compare R&#x27;s base behaviour (data frames and lists), not only <code>metafor</code>&#x27;s own methods. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>aggregate() on a plain data frame and a list (compared with the base R behaviour, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 2 of the 2 are R errors, which Python also raised with the same text in 2 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. These counts include 2 cases that compare R&#x27;s base behaviour (data frames and lists), not only <code>metafor</code>&#x27;s own methods. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#prd_aggregate_generic_escalc_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.aggregate(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/aggregate.escalc.html"><code>aggregate.escalc</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/aggregate.escalc.html"><code>aggregate.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/aggregate.escalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>aggregate.escalc</code>.</p>
<p>R help page: <a href="topics/aggregate.escalc.html"><code>aggregate.escalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
