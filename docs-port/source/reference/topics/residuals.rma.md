---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `residuals.rma`

```{raw} html
<p class="rd-title">Residual Values based on &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="residuals.rma.html"><code>residuals.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>residuals.rma</code>, <code>rstandard.rma.uni</code>, <code>rstandard.rma.mh</code>, <code>rstandard.rma.peto</code>, <code>rstandard.rma.mv</code>, <code>rstudent.rma.uni</code>, <code>rstudent.rma.mh</code>, <code>rstudent.rma.peto</code>, <code>rstudent.rma.mv</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../rstandard.html"><code>rstandard</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../rstudent.html"><code>rstudent</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../residuals.html"><code>residuals</code></a> <span class="badge ok" title="Measured">Measured</span></li><li><a href="../residuals_mv.html"><code>residuals_mv</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In R, the refits can be spread over several worker processes (parallel=&quot;snow&quot; or &quot;multicore&quot; with ncpus &gt; 1, only for rma_mv fits); this is not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>residuals returns a vector of residuals of the requested type. rstandard and rstudent return a ListRma object (R class &quot;list.rma&quot;) with the components below. When a clustering variable is given for rma_mv fits, the result has a first element obs as described here and a second element cluster with X2 (cluster-level multivariate standardized residuals) and k (number of estimates in each cluster). The object prints like R&#x27;s print.list.rma.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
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
rstudent(
    x, cluster=None, reestimate=True, digits=None, na_action=None,
    progbar=False, parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.mh'
rstudent(
    x, cluster=None, reestimate=True, digits=None, na_action=None,
    progbar=False, parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.peto'
rstudent(
    x, cluster=None, reestimate=True, digits=None, na_action=None,
    progbar=False, parallel="no", ncpus=1, cl=None
)
# S3 method for class 'rma.mv'
rstudent(
    x, cluster=None, reestimate=True, digits=None, na_action=None,
    progbar=False, parallel="no", ncpus=1, cl=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model (for residuals).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;marginal&quot;</code></td><td>The type of residuals to return. For residuals: &quot;response&quot; (default), &quot;rstandard&quot;, &quot;rstudent&quot; and &quot;pearson&quot;. For rstandard with rma_uni fits: &quot;marginal&quot; (default) and &quot;conditional&quot;. See Details.<br><span class="small">Python: Residuals also accepts &quot;cholesky&quot;.</span></td></tr><tr data-args="" data-r="model"><td><em>not available</em></td><td><code>model</code></td><td><code>n/a</code></td><td>A fitted model from rma_uni, rma_mh, rma_peto or rma_mv (for rstandard and rstudent).</td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>Optional vector to specify a clustering variable for computing cluster-level multivariate standardized residuals (only for rma_mv fits).</td></tr><tr data-args="reestimate" data-r="reestimate"><td><code>reestimate</code></td><td><code>reestimate</code></td><td><code>True</code></td><td>Whether variance/correlation components should be re-estimated after deleting the $i$th case when computing externally standardized residuals for rma_mv fits.</td></tr><tr data-args="parallel" data-r="parallel"><td><code>parallel</code></td><td><code>parallel</code></td><td><code>&quot;no&quot;</code></td><td><strong>Not available yet.</strong> Whether parallel processing should be used (&quot;no&quot;, &quot;snow&quot; or &quot;multicore&quot;).<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="ncpus" data-r="ncpus"><td><code>ncpus</code></td><td><code>ncpus</code></td><td><code>1</code></td><td><strong>Not available yet.</strong> Number of processes to use in the parallel processing.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="cl" data-r="cl"><td><code>cl</code></td><td><code>cl</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> Optional cluster to use if parallel=&quot;snow&quot;.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> Whether a progress bar should be shown (only for rstudent).<br><span class="small">Python: A progress bar is not available in Python yet; rstudent runs without one.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Not used.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (R takes this from the na.action option).</td></tr></tbody></table>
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
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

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
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (31 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(rstudent(res))</code></p><pre class="out">     resid     se       z 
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
13  0.7602 0.6400  1.1879 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rstudent(res))</code></p><pre class="out">     resid     se       z 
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
13  0.7315 0.3529  2.0730 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html#examples">the examples of the R help page <code>residuals.rma</code></a>.</p>
```
