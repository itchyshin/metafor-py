```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rstandard`

```{raw} html
<p class="rd-title sig-summary">Residual Values based on &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rstandard(</span><span class="sig-l">    x, type=&quot;marginal&quot;, cluster=None, digits=None, na_action=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L795-L889">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html"><code>residuals.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Internally standardized residuals.

The observed residuals divided by their standard errors. Large absolute values suggest a study that does not
fit the model (a possible outlier). For :func:`rma_mh` and :func:`rma_peto` fits these are Pearson
(semi-standardized) residuals. R: ``rstandard()``.

Parameters
----------
x : RmaUni, RmaMh, RmaPeto or RmaMv
    A fitted model.
type : {&quot;marginal&quot;, &quot;conditional&quot;}, default &quot;marginal&quot;
    Only for :func:`rma_uni` fits. &quot;marginal&quot; gives the observed minus fitted values; &quot;conditional&quot; gives the
    deviations from the best linear unbiased predictions (BLUPs) of the study-specific true effects. The
    conditional type is not available for models with custom weights or unweighted fits.
cluster : array_like, optional
    Only for :func:`rma_mv` fits. Clustering variable used to also compute cluster-level multivariate
    standardized residuals. Subsetting and removal of missing values done in the original fit is applied to it.
digits : int, optional
    Number of decimal places for printing. If None, the value stored in ``x`` is used.
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value the model was fitted with (``na_action`` of the fitting function, &quot;na.omit&quot; unless given).

Returns
-------
ListRma
    Fields ``resid`` (observed residuals), ``se``, ``z`` (standardized residuals) and ``slab``. For
    :func:`rma_mv` with ``cluster``, the cluster-level results (``X2`` and ``k``) are returned as well.

Raises
------
ValueError
    If ``type`` is not one of the allowed values, or conditional residuals are requested for a model with
    non-standard weights.

Notes
-----
If a study fits the model, its standardized residual follows (asymptotically) a standard normal distribution.
See :func:`rstudent` for the externally standardized version.

For an equal- or random-effects model fitted with the usual inverse-variance weights, the conditional
residual equals the marginal residual times ``vi / (vi + tau2)``, and its standard error shrinks by the same
factor. The conditional and marginal ``z`` values are therefore identical (as in R); only ``resid`` and
``se`` differ.

See Also
--------
rstudent, influence

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; r = mf.rstandard(res)
&gt;&gt;&gt; np.round(r.z, 3)
array([-0.242,  1.004, -1.789,  0.606,  1.343, -0.683,  0.445])
&gt;&gt;&gt; r.slab.tolist()
[&#x27;1&#x27;, &#x27;2&#x27;, &#x27;3&#x27;, &#x27;4&#x27;, &#x27;5&#x27;, &#x27;6&#x27;, &#x27;7&#x27;]</pre></details><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In R, the refits can be spread over several worker processes (parallel=&quot;snow&quot; or &quot;multicore&quot; with ncpus &gt; 1, only for rma_mv fits); this is not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>residuals returns a vector of residuals of the requested type. rstandard and rstudent return a ListRma object (R class &quot;list.rma&quot;) with the components below. When a clustering variable is given for rma_mv fits, the result has a first element obs as described here and a second element cluster with X2 (cluster-level multivariate standardized residuals) and k (number of estimates in each cluster). The object prints like R&#x27;s print.list.rma.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Functions to compute residuals and standardized versions thereof for models fitted with rma_uni, rma_mh, rma_peto and rma_mv.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
residuals(x, type="response", **ddd)
# S3 method for class 'rma.uni'
rstandard(x, type="marginal", cluster=None, digits=None, na_action=None)
# S3 method for class 'rma.mh'
rstandard(x, type="marginal", cluster=None, digits=None, na_action=None)
# S3 method for class 'rma.peto'
rstandard(x, type="marginal", cluster=None, digits=None, na_action=None)
# S3 method for class 'rma.mv'
rstandard(x, type="marginal", cluster=None, digits=None, na_action=None)
# S3 method for class 'rma.uni'
rstudent(x, cluster=None, reestimate=True, digits=None, na_action=None)
# S3 method for class 'rma.mh'
rstudent(x, cluster=None, reestimate=True, digits=None, na_action=None)
# S3 method for class 'rma.peto'
rstudent(x, cluster=None, reestimate=True, digits=None, na_action=None)
# S3 method for class 'rma.mv'
rstudent(x, cluster=None, reestimate=True, digits=None, na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model (for residuals).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;marginal&quot;</code></td><td>The type of residuals to return. For residuals: &quot;response&quot; (default), &quot;rstandard&quot;, &quot;rstudent&quot; and &quot;pearson&quot;. For rstandard with rma_uni fits: &quot;marginal&quot; (default) and &quot;conditional&quot;. See Details.<br><span class="small">Python: Residuals also accepts &quot;cholesky&quot;.</span></td></tr><tr data-args="" data-r="model"><td><em>not an argument of rstandard</em></td><td><code>model</code></td><td><code>n/a</code></td><td>A fitted model from rma_uni, rma_mh, rma_peto or rma_mv (for rstandard and rstudent).<br><span class="small">Python: taken by <a href="rstudent.html"><code>rstudent</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>Optional vector to specify a clustering variable for computing cluster-level multivariate standardized residuals (only for rma_mv fits).</td></tr><tr data-args="" data-r="reestimate"><td><em>not an argument of rstandard</em></td><td><code>reestimate</code></td><td><code>n/a</code></td><td>Whether variance/correlation components should be re-estimated after deleting the $i$th case when computing externally standardized residuals for rma_mv fits.</td></tr><tr data-args="" data-r="parallel"><td><em>not available</em></td><td><code>parallel</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Whether parallel processing should be used (&quot;no&quot;, &quot;snow&quot; or &quot;multicore&quot;).<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="" data-r="ncpus"><td><em>not available</em></td><td><code>ncpus</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Number of processes to use in the parallel processing.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="" data-r="cl"><td><em>not available</em></td><td><code>cl</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Optional cluster to use if parallel=&quot;snow&quot;.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object.</td></tr><tr data-args="" data-r="progbar"><td><em>not available</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Whether a progress bar should be shown (only for rstudent).<br><span class="small">Python: A progress bar is not available in Python yet; rstudent runs without one.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of rstandard</em></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Not used.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from the na.action option).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The observed residuals (obtained with residuals) are simply the observed minus the fitted values. They are returned by residuals(x) (using the default type=&quot;response&quot;).</p><p>Dividing the observed residuals by the model-implied standard errors of the estimates gives Pearson (or semi-standardized) residuals: residuals(x, type=&quot;pearson&quot;).</p><p>Dividing the observed residuals by their corresponding standard errors gives (internally) standardized residuals: rstandard(x) or residuals(x, type=&quot;rstandard&quot;).</p><p>rstudent(x) (or residuals(x, type=&quot;rstudent&quot;)) gives the externally standardized residuals (also called standardized deleted residuals or (externally) studentized residuals). The externally standardized residual for the $i$th case is obtained by deleting the $i$th case from the data, fitting the model to the remaining cases, computing the predicted value for the $i$th case from that fit, taking the difference between the observed and the predicted value (the deleted residual), and then standardizing the deleted residual by its standard error.</p><p>If a case fits the model, its standardized residual follows (asymptotically) a standard normal distribution. A large standardized residual may therefore suggest that the case does not fit the assumed model (it may be an outlier).</p><p>For rma_uni fits, rstandard(x, type=&quot;conditional&quot;) computes conditional residuals, the deviations of the effect size estimates from the best linear unbiased predictions (BLUPs) of the study-specific true effects (see blup).</p><p>For rma_mv fits, a clustering variable can be given via cluster. Then rstandard(x) and rstudent(x) also compute cluster-level multivariate (internally or externally) standardized residuals. If all estimates in a cluster fit the model, the multivariate standardized residual of the cluster follows (asymptotically) a chi-square distribution with $k_i$ degrees of freedom ($k_i$ is the number of estimates in the cluster).</p><p>See also influence for other leave-one-out diagnostics that help detect influential cases in models fitted with rma_uni and rma_mv.</p>
```

## Value

```{raw} html
<p>Either a vector with the residuals of the requested type (for <code>residuals</code>) or an object of class <code>&quot;list.rma&quot;</code>, which is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>resid</code></td><td><code>resid</code></td><td>Observed residuals (rstandard) or deleted residuals (rstudent).</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>Corresponding standard errors.</td></tr><tr><td><code>z</code></td><td><code>z</code></td><td>Standardized residuals (internally for rstandard, externally for rstudent).</td></tr></tbody></table><p>When a clustering variable is specified for <code>&quot;rma.mv&quot;</code> objects, the returned object is a list with the first element (named <code>obs</code>) as described above and a second element (named <code>cluster</code>) of class <code>&quot;list.rma&quot;</code> with:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>X2</code></td><td><code>X2</code></td><td>Cluster-level multivariate standardized residuals (with cluster).</td></tr><tr><td><code>k</code></td><td><code>k</code></td><td>Number of estimates within the clusters (with cluster).</td></tr></tbody></table><p>The object is formatted and printed with <code>print</code>. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>The externally standardized residuals (rstudent) are computed by refitting the model $k$ times ($k$ is the number of cases), which may take a moment for large $k$ and can be computationally expensive for complex rma_mv models. The refits can be spread over several worker processes (parallel=&quot;snow&quot; or &quot;multicore&quot; with ncpus &gt; 1, only for rma_mv fits). Alternatively, reestimate=False skips re-estimating the variance/correlation components after deleting the $i$th case; this only approximates the externally standardized residuals (and the cluster-level ones), ignoring the influence of the $i$th case on those components, but is much faster and often gives similar results. If the model cannot be fitted after deleting the $i$th case, rstudent gives a missing value (NaN) for that case. For rma_mv fits with a clustering variable, the cluster-level residual of a cluster is missing when the var-cov matrix of its residuals is not of full rank. The variable given via cluster must have the same length as the data originally passed to rma_mv (if data was used in the fit, the variable is first looked up there); any subsetting and removal of missing values done in the fit is also applied to it. For rma_mh and rma_peto fits, rstandard actually computes Pearson (semi-standardized) residuals.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Hedges, L. V., &amp; Olkin, I. (1985). Statistical methods for meta-analysis. San Diego, CA: Academic Press.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112-125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small own-example">A short example that calls <code>rstandard</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma, rma_mh, rma_peto, rma_mv, rstandard

# BCG vaccine trials: log risk ratios and their sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

# random-effects model: internally standardized residuals (resid, their standard errors se, and z = resid / se)
res = rma("yi", "vi", data=dat)
print(rstandard(res))

# deviations from the predicted true effects of the studies instead of from the fitted values
print(rstandard(res, type="conditional"))

# Mantel-Haenszel and Peto fits
res_mh = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
print(rstandard(res_mh))
res_peto = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
print(rstandard(res_peto))

# multilevel model fitted with rma_mv()
res_mv = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
print(rstandard(res_mv))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


     resid     se       z 
1  -0.1748 0.7788 -0.2244 
2  -0.8709 0.6896 -1.2629 
3  -0.6335 0.8344 -0.7592 
4  -0.7270 0.5486 -1.3253 
5   0.4970 0.5763  0.8624 
6  -0.0716 0.5365 -0.1334 
7  -0.9064 0.7099 -1.2768 
8   0.7265 0.5337  1.3611 
9   0.2451 0.5808  0.4220 
10 -0.6568 0.5949 -1.1040 
11  0.3752 0.5416  0.6927 
12  1.1604 0.9019  1.2867 
13  0.6972 0.5936  1.1746 


     resid     se       z 
1  -0.0891 0.3969 -0.2244 
2  -0.3337 0.2642 -1.2629 
3  -0.3612 0.4757 -0.7592 
4  -0.0437 0.0329 -1.3253 
5   0.0698 0.0810  0.8624 
6  -0.0015 0.0116 -0.1334 
7  -0.3769 0.2952 -1.2768 
8   0.0091 0.0067  1.3611 
9   0.0374 0.0887  0.4220 
10 -0.1242 0.1125 -1.1040 
11  0.0143 0.0206  0.6927 
12  0.7306 0.5679  1.2867 
13  0.1294 0.1102  1.1746 


     resid     se       z 
1  -0.4356 0.5706 -0.7634 
2  -1.1317 0.4411 -2.5655 
3  -0.8944 0.6445 -1.3877 
4  -0.9878 0.1415 -6.9833 
5   0.2362 0.2263  1.0436 
6  -0.3324 0.0831 -4.0001 
7  -1.1672 0.4722 -2.4716 
8   0.4657 0.0629  7.3984 
9  -0.0157 0.2376 -0.0661 
10 -0.9176 0.2702 -3.3957 
11  0.1144 0.1114  1.0264 
12  0.8996 0.7297  1.2328 
13  0.4364 0.2672  1.6331 


     resid     se       z 
1  -0.3859 0.5318 -0.7257 
2  -0.9282 0.3479 -2.6676 
3  -0.7534 0.5426 -1.3885 
4  -0.7966 0.1143 -6.9690 
5   0.2578 0.2249  1.1459 
6  -0.4529 0.0943 -4.8030 
7  -1.7868 0.5929 -3.0137 
8   0.4865 0.0633  7.6852 
9   0.0096 0.2331  0.0410 
10 -0.7562 0.2236 -3.3823 
```

```{raw} html
<p class="small">The example of the help page <code>residuals.rma</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/residuals.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rstudent

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit random-effects model
res = rma("yi", "vi", data=dat)
### compute the studentized residuals
print(rstudent(res))
### fit mixed-effects model with absolute latitude as moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
### compute the studentized residuals
print(rstudent(res))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


     resid     se       z 
1  -0.1822 0.8354 -0.2181 
2  -0.9314 0.7210 -1.2918 
3  -0.6625 0.8778 -0.7547 
4  -0.8131 0.5603 -1.4512 
5   0.5466 0.6448  0.8477 
6  -0.0752 0.6376 -0.1180 
7  -0.9657 0.7407 -1.3037 
8   0.8067 0.5563  1.4501 
9   0.2718 0.6668  0.4076 
10 -0.7183 0.6369 -1.1277 
11  0.4185 0.6255  0.6691 
12  1.2057 0.9348  1.2898 
13  0.7602 0.6400  1.1879 


     resid     se       z 
1   0.1488 0.6587  0.2259 
2  -0.2801 0.5811 -0.4819 
3  -0.3906 0.7177 -0.5442 
4  -0.2709 0.4078 -0.6644 
5  -0.1044 0.4489 -0.2325 
6   0.3183 0.3296  0.9657 
7  -1.4026 0.5256 -2.6687 
8   0.2270 0.4082  0.5560 
9   0.0804 0.4226  0.1903 
10 -0.4538 0.4002 -1.1338 
11 -0.0704 0.3993 -0.1764 
12  1.1763 0.7867  1.4954 
13  0.7315 0.3529  2.0730
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html#examples">the examples of the R help page <code>residuals.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;influence family: hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul&quot;, matched: 409 of 446 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases; for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)&quot;, matched: 10 of 15 recorded R cases and the record lists gaps (see the gap line).</p></div>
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
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>169 of the 175 R cases matched, 6 did not; 17 of the 175 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 6.1e-11 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match: 5 with type, length or names of a returned item differ; 1 with numeric difference beyond the tolerance; largest relative gap listed among them 3.6e-05; first ids predict/vcov, anova/X-contrast, anova/att-ls</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)</dd>
<dt>R reference cases</dt><dd>15</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 15 R cases matched, 5 did not; 0 of the 15 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>5 case(s) did not match: 5 with numeric difference beyond the tolerance; largest relative gap listed among them 1.4e-04; first ids lsanova/bcg-att, lsconfint/bcg-alpha1, lsvcov/bcg</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#influence">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.rstandard(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html"><code>residuals.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/residuals.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rstandard.html"><code>rstandard</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/residuals.rma.html"><code>residuals.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>rstandard.rma.mh</code>, <code>rstandard.rma.mv</code>, <code>rstandard.rma.peto</code>, <code>rstandard.rma.uni</code>.</p>
<p>R help page: <a href="topics/residuals.rma.html"><code>residuals.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
