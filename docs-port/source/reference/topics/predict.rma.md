---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `predict.rma`

```{raw} html
<p class="rd-title">Predicted Values for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="predict.rma.html"><code>predict.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/predict.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>predict.rma</code>, <code>predict.rma.ls</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../predict.html"><code>predict</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, row names can be given as a dict of named rows or a pandas DataFrame index, and a dict of named values can replace a named vector.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma result object (R class c(&quot;predict.rma&quot;,&quot;list.rma&quot;)); fields are attributes (x.ci_lb) and can also be read with R&#x27;s names (x[&quot;ci.lb&quot;]). It prints like R; use as_data_frame to turn it into a data frame. If vcov=True, the result is a pair: the object described here and the variance-covariance matrix of the predicted values.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>The function computes predicted values, corresponding standard errors, confidence intervals, and prediction intervals for fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
predict(
    x, newmods=None, intercept=None, tau2_levels=None, gamma2_levels=None,
    hetvar=None, prob=None, addx=False, level=None, adjust=False, digits=None,
    transf=None, targs=None, vcov=False, newscale=None, addz=False, **ddd
)
# S3 method for class 'rma.ls'
predict(
    x, newmods=None, intercept=None, tau2_levels=None, gamma2_levels=None,
    hetvar=None, prob=None, addx=False, level=None, adjust=False, digits=None,
    transf=None, targs=None, vcov=False, newscale=None, addz=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted model: the result of rma_uni (also location-scale fits), rma_mh, rma_peto or rma_mv.<br><span class="small">Python: Named object in R; the first positional argument here.</span></td></tr><tr data-args="newmods" data-r="newmods"><td><code>newmods</code></td><td><code>newmods</code></td><td><code>None</code></td><td>Optional vector or matrix with the values of the moderators for which the predicted values should be calculated. See Details. A list, numpy array or a dict of named values is accepted.</td></tr><tr data-args="intercept" data-r="intercept"><td><code>intercept</code></td><td><code>intercept</code></td><td><code>None</code></td><td>Logical: whether the intercept should be included when calculating the predicted values for newmods. If unspecified, the intercept is automatically added when the model also included an intercept.</td></tr><tr data-args="tau2_levels" data-r="tau2.levels"><td><code>tau2_levels</code></td><td><code>tau2.levels</code></td><td><code>None</code></td><td>Optional vector with the levels of the inner factor when computing prediction intervals. Only relevant for rma_mv models that include more than a single tau^2 value. See Details.<br><span class="small">Python: Used for rma_mv fits only.</span></td></tr><tr data-args="gamma2_levels" data-r="gamma2.levels"><td><code>gamma2_levels</code></td><td><code>gamma2.levels</code></td><td><code>None</code></td><td>Optional vector with the levels of the inner factor when computing prediction intervals. Only relevant for rma_mv models that include more than a single gamma^2 value. See Details.<br><span class="small">Python: Used for rma_mv fits only.</span></td></tr><tr data-args="hetvar" data-r="hetvar"><td><code>hetvar</code></td><td><code>hetvar</code></td><td><code>None</code></td><td>Optional numeric vector with the amount of heterogeneity for computing prediction intervals. See Details.</td></tr><tr data-args="prob" data-r="prob"><td><code>prob</code></td><td><code>prob</code></td><td><code>None</code></td><td>Optional character string (e.g., &quot;&lt;0&quot; or &quot;&gt;0&quot;) to obtain probabilistic estimates from the predictive distribution. See Details.<br><span class="small">Python: For rma_mv fits, prob, digits, transf, targs and vcov are not used yet (they are not passed on to predict_rma_mv).</span></td></tr><tr data-args="addx" data-r="addx"><td><code>addx</code></td><td><code>addx</code></td><td><code>False</code></td><td>Logical: whether the values of the moderator variables should be added to the returned object. See Examples.</td></tr><tr data-args="newscale" data-r="newscale"><td><code>newscale</code></td><td><code>newscale</code></td><td><code>None</code></td><td>Optional vector or matrix with the values of the scale variables for which the predicted values should be calculated. Only relevant for location-scale models. See Details.</td></tr><tr data-args="addz" data-r="addz"><td><code>addz</code></td><td><code>addz</code></td><td><code>False</code></td><td>Logical: whether the values of the scale variables should be added to the returned object (location-scale models only).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>Numeric value between 0 and 100 for the confidence and prediction interval level. If unspecified, the value stored in the fitted model is used.</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>False</code></td><td>Logical: whether the width of the confidence and prediction intervals should be adjusted with a Bonferroni correction.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer: number of decimal places to which the printed results are rounded.<br><span class="small">Python: For rma_mv fits, prob, digits, transf, targs and vcov are not used yet (they are not passed on to predict_rma_mv).</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional function to transform the predicted values and interval bounds (e.g., transf=np.exp; see also the transf_* functions). If unspecified, no transformation is used.<br><span class="small">Python: For rma_mv fits, prob, digits, transf, targs and vcov are not used yet (they are not passed on to predict_rma_mv).</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function given to transf. For transf_exp_int and similar integral transformations the tau^2 value is taken from the model when targs is not given.<br><span class="small">Python: For rma_mv fits, prob, digits, transf, targs and vcov are not used yet (they are not passed on to predict_rma_mv).</span></td></tr><tr data-args="vcov" data-r="vcov"><td><code>vcov</code></td><td><code>vcov</code></td><td><code>False</code></td><td>Logical: whether the variance-covariance matrix of the predicted values should also be returned. Ignored when transf is used.<br><span class="small">Python: For rma_mv fits, prob, digits, transf, targs and vcov are not used yet (they are not passed on to predict_rma_mv).</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments. The R argument predtype (and its older name pi.type), which selects how the prediction interval is computed (see Note), is given here.<br><span class="small">Python: also accepted here: <code>predtype</code> (How the prediction interval is computed: &quot;default&quot;, &quot;simple&quot;, &quot;riley&quot; (Riley et al., 2011; see Note) or &quot;t&quot; followed by a number of degrees of freedom (e.g., &quot;t5&quot;).); <code>pi_type</code> (Older name of predtype, kept for compatibility.); <code>newvi</code> (Optional sampling variance(s) of new studies, added to the variance of the prediction interval.); <code>verbose (via **ddd)</code> (Accepted for compatibility with R&#x27;s internal call; it has no visible effect.)</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>For an equal-effects model, predict(x) returns the estimated (average) effect for the set of studies included in the meta-analysis. This is the same as the estimated intercept in the equal-effects model (i.e., $\hat{\theta}$).</p><p>For a random-effects model, predict(x) returns the estimated (average) effect in the hypothetical population of studies from which the set of studies included in the meta-analysis are assumed to be a random selection. This is the same as the estimated intercept in the random-effects model (i.e., $\hat{\mu}$).</p><p>For models including one or more moderators, predict(x) returns $\hat{y} = Xb$, where $X$ denotes the model matrix (see model_matrix) and $b$ the estimated model coefficients (see coef), or in words, the estimated (average) effects for values of the moderator(s) equal to those of the $k$ studies included in the meta-analysis (i.e., the &#x27;fitted values&#x27; for the $k$ studies).</p><p>For models including $p&#x27;$ moderator variables, new moderator values (for $k_{new}$ hypothetical new studies) can be specified by setting newmods equal to a $k_{new} \times p&#x27;$ matrix with the corresponding new moderator values (if newmods is a vector, then only a single predicted value is computed unless the model only includes a single moderator variable, in which case predicted values corresponding to all the vector values are computed). If the model includes an intercept (so that the model matrix has $p&#x27; + 1$ columns), then it will be automatically added to newmods unless one sets intercept=False; alternatively, if newmods is a $k_{new} \times (p&#x27;+1)$ matrix, then the intercept argument is ignored and the first column of the matrix determines whether the intercept is included when computing the predicted values or not. Note that any factors in the original model get turned into the appropriate contrast variables within the rma_uni function, so that newmods should actually include the values for the contrast variables. If the matrix given via newmods has row names, then these are used to label the predicted values in the output.</p><p>For random/mixed-effects models, a prediction interval is also computed (Riley et al., 2011, but see Note). The interval estimates where level% of the true effects fall in the population of studies (and hence where the true effect of a new study from the population of studies should fall in level% of the cases).</p><p>Analogously, argument prob can be used to specify a string along the lines of prob=&quot;&lt;0&quot; or prob=&quot;&gt;0&quot; to estimate, based on the predictive distribution, the proportion of true effects below/above 0 (or some other cutoff, such as a minimally clinically useful value). Equivalently, this is the probability that the true effect in a new study (from the same population of studies) will fall below/above the specified cutoff value (e.g., $\Pr(\theta_{i,new} &lt; 0)$ or $\Pr(\theta_{i,new} &gt; 0)$).</p><p>For random-effects models fitted with rma_mv, the model may include multiple $\tau^2$ values (i.e., when the random argument includes an &#x27;~ inner | outer&#x27; term and struct=&quot;HCS&quot;, &quot;DIAG&quot;, &quot;HAR&quot; or &quot;UN&quot;). In that case, the function provides prediction intervals for each level of the inner factor (since the prediction intervals differ depending on the $\tau^2$ value). Alternatively, one can use the tau2_levels argument to specify for which level(s) the prediction interval should be provided. If the model includes a second &#x27;~ inner | outer&#x27; term with multiple $\gamma^2$ values, prediction intervals for each combination of levels of the inner factors will be provided. Alternatively, one can use the tau2_levels and gamma2_levels arguments to specify for which level combination(s) the prediction interval should be provided.</p><p>When using newmods for mixed-effects models fitted with rma_mv, if the model includes multiple $\tau^2$ (and multiple $\gamma^2$) values, then one must use the tau2_levels (and gamma2_levels) argument to specify the levels of the inner factor(s) (i.e., a vector of length $k_{new}$) to obtain the appropriate prediction interval(s); otherwise the bounds are missing. Alternatively, one can use the hetvar argument to specify a vector with the amount of heterogeneity for the predicted values.</p><p>For location-scale models fitted with rma_uni, one can use newmods to specify the values of the $p&#x27;$ moderator variables included in the model and newscale to specify the values of the $q&#x27;$ scale variables included in the model. Whenever newmods is specified, the function computes predicted effects for the specified moderator values. To obtain the corresponding prediction intervals, one must also specify the corresponding newscale values. If only newscale is specified (and not newmods), the function computes the predicted log-transformed $\tau^2$ values (when using a log link) for the specified scale values. By setting transf=np.exp, one can then obtain the predicted $\tau^2$ values.</p><p>When computing multiple predicted values, one can set adjust=True to obtain confidence/prediction intervals whose width is adjusted based on a Bonferroni correction (e.g., instead of 95% CIs, the function provides $(100 - 5/k_{new})$% CIs, where $k_{new}$ denotes the number of predicted values computed).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;predict.rma&quot;,&quot;list.rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pred</code></td><td><code>pred</code></td><td>Predicted value(s).</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>Corresponding standard error(s).</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>Lower bound of the confidence interval(s).</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>Upper bound of the confidence interval(s).</td></tr><tr><td><code>pi_lb</code></td><td><code>pi.lb</code></td><td>Lower bound of the prediction interval(s) (only for random/mixed-effects models).</td></tr><tr><td><code>pi_ub</code></td><td><code>pi.ub</code></td><td>Upper bound of the prediction interval(s) (only for random/mixed-effects models).</td></tr><tr><td><code>prob</code></td><td><code>prob</code></td><td>Probabilistic estimate(s) from the predictive distribution (only when prob was specified).</td></tr><tr><td><code>tau2_level</code></td><td><code>tau2.level</code></td><td>The level(s) of the inner factor (only for rma_mv models with multiple tau^2 values).</td></tr><tr><td><code>gamma2_level</code></td><td><code>gamma2.level</code></td><td>The level(s) of the inner factor (only for rma_mv models with multiple gamma^2 values).</td></tr><tr><td><code>X</code></td><td><code>X</code></td><td>The moderator value(s) used to calculate the predicted values (only when addx=True).</td></tr><tr><td><code>Z</code></td><td><code>Z</code></td><td>The scale value(s) used to calculate the predicted values (only when addz=True and only for location-scale models).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>Some additional elements (e.g., slab, digits, transf).</td></tr></tbody></table><p>If <code>vcov=TRUE</code>, then the returned object is a list with the first element equal to the one as described above and the second element equal to the variance-covariance matrix of the predicted values.</p><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>Confidence and prediction intervals are constructed based on the critical values from a standard normal distribution (i.e., $\pm 1.96$ for level=95). When the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, then a t-distribution with $k-p$ degrees of freedom is used, where $p$ denotes the total number of columns of the model matrix (i.e., counting the intercept term if the model includes one).</p><p>For a random-effects model (where $p=1$) fitted with rma_uni, note that this differs slightly from Riley et al. (2011), who suggest to use a t-distribution with $k-2$ degrees of freedom for constructing the prediction interval. Neither a normal, nor a t-distribution with $k-1$ or $k-2$ degrees of freedom is correct; all of these are approximations. The computations are done in the way described above, so that the prediction interval is identical to the confidence interval when $\hat{\tau}^2 = 0$, which could be argued is the logical thing that should happen. If the prediction interval for a random-effects model should be computed as described by Riley et al. (2011), then one can use predtype=&quot;riley&quot; (and for mixed-effects meta-regression models, the function then uses $k-p-1$ degrees of freedom).</p><p>The predicted values are based only on the fixed effects of the model. Best linear unbiased predictions (BLUPs) that combine the fitted values based on the fixed effects and the estimated contributions of the random effects can be obtained with blup (currently only for rma_uni fits).</p><p>When using the transf argument, the transformation is applied to the predicted values and the corresponding interval bounds. The standard errors are omitted from the printed output. Also, vcov=True is ignored when using the transf argument.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Hedges, L. V., &amp; Olkin, I. (1985). Statistical methods for meta-analysis. San Diego, CA: Academic Press.</li><li>Riley, R. D., Higgins, J. P. T., &amp; Deeks, J. J. (2011). Interpretation of random effects meta-analyses. British Medical Journal, 342, d549. <a href="https://doi.org/10.1136/bmj.d549">https://doi.org/10.1136/bmj.d549</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697--715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../fitted.html"><code>fitted</code></a>: fitted values of the studies</li><li><a href="../blup.html"><code>blup</code></a>: best linear unbiased predictions of the true effects of the studies</li><li><a href="../addpoly.html"><code>addpoly</code></a>: add summary polygons to a forest plot</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/predict.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, predict, transf_exp_int

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### fit random-effects model
res = rma("yi", "vi", data=dat)

### estimated average log risk ratio with 95% CI/PI
print(predict(res, digits=2))

### estimated average risk ratio with 95% CI/PI
print(predict(res, transf=np.exp, digits=2))

### note: strictly speaking, the value obtained is the estimated median risk ratio
### because exponentiation is a non-linear transformation; but we can estimate the
### average risk ratio by using the integral transformation
print(predict(res, transf=transf_exp_int, targs=res.tau2, digits=2))

### predict() can automatically extract the tau^2 value needed for the integral
### transformation from the model object, so we don't need to specify it
print(predict(res, transf=transf_exp_int, digits=2))

### note: the prediction interval is not printed here, because the regular back-
### transformation gives the correct bounds for the PI (the integral transformation
### is only needed to obtain the estimated average risk ratio and its CI)

### estimate the probability that the true log risk ratio is below 0 in a new study
print(predict(res, digits=2, prob="<0"))

### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
### predicted average risk ratios for given absolute latitude values
print(predict(res, transf=np.exp, addx=True))

### predicted average risk ratios for 10-60 degrees absolute latitude
print(predict(res, newmods=[10, 20, 30, 40, 50, 60], transf=np.exp, addx=True))

### can also include the intercept term in the 'newmods' matrix
nm = np.column_stack([np.ones(6), [10, 20, 30, 40, 50, 60]])
print(predict(res, newmods=nm, transf=np.exp, addx=True))

### apply a Bonferroni correction for obtaining the interval bounds
print(predict(res, newmods=nm, transf=np.exp, addx=True, adjust=True))

### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### predicted average risk ratios for 10 and 60 degrees latitude in 1950 and 1980
print(predict(res, newmods=np.column_stack([[10, 60, 10, 60], [1950, 1950, 1980, 1980]]), transf=np.exp, addx=True))

### predicted average risk ratios for 10 and 60 degrees latitude in 1970 (row names as labels)
print(predict(res, newmods=np.array([[10, 1970], [60, 1970]]), transf=np.exp))   # R row names at10/at60 not passed

### fit mixed-effects model with two moderators (one of which is a factor)
res = rma("yi", "vi", mods="~ ablat + factor(alloc)", data=dat)
### examine how the factor was actually coded for the studies in the dataset
print(predict(res, addx=True))

### predicted average risk ratios at 30 degrees for the three factor levels
### note: the contrast (dummy) variables need to specified explicitly here
print(predict(res, newmods=[30, 0, 0], addx=True))   # for alternate  allocation
print(predict(res, newmods=[30, 1, 0], addx=True))   # for random     allocation
print(predict(res, newmods=[30, 0, 1], addx=True))   # for systematic allocation

### can also use a named vector with arbitrary order and abbreviated variable names
print(predict(res, newmods={"sys": 0, "ran": 0, "abl": 30}))
print(predict(res, newmods={"sys": 0, "ran": 1, "abl": 30}))
print(predict(res, newmods={"sys": 1, "ran": 0, "abl": 30}))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (134 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, digits=2))</code></p><pre class="out">    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.7145 0.1798 -1.0669 -0.3622 -1.8667 0.4376 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, transf=np.exp, digits=2))</code></p><pre class="out">   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, transf=transf_exp_int, targs=res.tau2, digits=2))</code></p><pre class="out">   pred  ci.lb  ci.ub 
 0.5724 0.4024 0.8142 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, transf=transf_exp_int, digits=2))</code></p><pre class="out">   pred  ci.lb  ci.ub 
 0.5724 0.4024 0.8142 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, digits=2, prob=&quot;&lt;0&quot;))</code></p><pre class="out">    pred     se   ci.lb   ci.ub   pi.lb  pi.ub   prob 
 -0.7145 0.1798 -1.0669 -0.3622 -1.8667 0.4376 0.8879 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, transf=np.exp, addx=True))</code></p><pre class="out">     pred  ci.lb  ci.ub  pi.lb  pi.ub X.intrcpt X.ablat 
1  0.3574 0.2714 0.4705 0.1947 0.6560         1      44 
2  0.2595 0.1749 0.3848 0.1328 0.5070         1      55 
3  0.3788 0.2927 0.4901 0.2079 0.6900         1      42 
4  0.2831 0.1977 0.4054 0.1478 0.5422         1      52 
5  0.8809 0.6321 1.2276 0.4667 1.6625         1      13 
6  0.3574 0.2714 0.4705 0.1947 0.6560         1      44 
7  0.7397 0.5639 0.9704 0.4036 1.3557         1      19 
8  0.8809 0.6321 1.2276 0.4667 1.6625         1      13 
9  0.5861 0.4716 0.7284 0.3270 1.0505         1      27 
10 0.3788 0.2927 0.4901 0.2079 0.6900         1      42 
11 0.7616 0.5752 1.0083 0.4138 1.4016         1      18 
12 0.4922 0.3989 0.6073 0.2753 0.8799         1      33 
13 0.4922 0.3989 0.6073 0.2753 0.8799         1      33 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[10, 20, 30, 40, 50, 60], transf=np.exp, addx=True))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub X.intrcpt X.ablat 
1 0.9612 0.6668 1.3857 0.5000 1.8478         1      10 
2 0.7185 0.5526 0.9343 0.3936 1.3117         1      20 
3 0.5371 0.4355 0.6623 0.3005 0.9600         1      30 
4 0.4015 0.3151 0.5115 0.2218 0.7266         1      40 
5 0.3001 0.2144 0.4201 0.1586 0.5678         1      50 
6 0.2243 0.1423 0.3538 0.1105 0.4552         1      60 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=nm, transf=np.exp, addx=True))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub X.intrcpt X.ablat 
1 0.9612 0.6668 1.3857 0.5000 1.8478         1      10 
2 0.7185 0.5526 0.9343 0.3936 1.3117         1      20 
3 0.5371 0.4355 0.6623 0.3005 0.9600         1      30 
4 0.4015 0.3151 0.5115 0.2218 0.7266         1      40 
5 0.3001 0.2144 0.4201 0.1586 0.5678         1      50 
6 0.2243 0.1423 0.3538 0.1105 0.4552         1      60 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=nm, transf=np.exp, addx=True, adjust=True))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub X.intrcpt X.ablat 
1 0.9612 0.5875 1.5727 0.3988 2.3167         1      10 
2 0.7185 0.5046 1.0232 0.3196 1.6155         1      20 
3 0.5371 0.4051 0.7121 0.2458 1.1736         1      30 
4 0.4015 0.2898 0.5562 0.1806 0.8922         1      40 
5 0.3001 0.1908 0.4720 0.1272 0.7079         1      50 
6 0.2243 0.1215 0.4142 0.0865 0.5815         1      60 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.column_stack([[10, 60, 10, 60], [1950, 1950, 1980, 1980]]), transf=np.exp, addx=True))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub X.intrcpt X.ablat X.year 
1 0.8995 0.3689 2.1933 0.2981 2.7146         1      10   1950 
2 0.2217 0.1278 0.3847 0.0944 0.5208         1      60   1950 
3 0.9525 0.6199 1.4637 0.4361 2.0802         1      10   1980 
4 0.2348 0.1005 0.5481 0.0805 0.6843         1      60   1980 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.array([[10, 1970], [60, 1970]]), transf=np.exp))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 0.9345 0.5833 1.4973 0.4179 2.0899 
2 0.2303 0.1209 0.4386 0.0921 0.5761 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, addx=True))</code></p><pre class="out">      pred     se   ci.lb   ci.ub   pi.lb   pi.ub X.intrcpt X.ablat 
1  -1.1744 0.2137 -1.5932 -0.7557 -2.0293 -0.3196         1      44 
2  -1.4745 0.2742 -2.0119 -0.9370 -2.3933 -0.5556         1      55 
3  -1.1199 0.2061 -1.5238 -0.7159 -1.9676 -0.2722         1      42 
4  -1.3926 0.2552 -1.8928 -0.8925 -2.2902 -0.4951         1      52 
5  -0.0614 0.3336 -0.7152  0.5924 -1.0528  0.9300         1      13 
6  -0.9069 0.3176 -1.5295 -0.2844 -1.8780  0.0642         1      44 
7  -0.4925 0.2338 -0.9508 -0.0343 -1.3674  0.3823         1      19 
8  -0.3289 0.2694 -0.8568  0.1991 -1.2422  0.5845         1      13 
9  -0.7107 0.2007 -1.1040 -0.3175 -1.5534  0.1320         1      27 
10 -0.7939 0.2667 -1.3166 -0.2712 -1.7042  0.1164         1      42 
11 -0.1393 0.2654 -0.6594  0.3808 -1.0481  0.7695         1      18 
12 -0.5484 0.2438 -1.0263 -0.0706 -1.4337  0.3369         1      33 
13 -0.5484 0.2438 -1.0263 -0.0706 -1.4337  0.3369         1      33 
   X.factor(alloc)random X.factor(alloc)systematic 
1                      1                         0 
2                      1                         0 
3                      1                         0 
4                      1                         0 
5                      0                         0 
6                      0                         0 
7                      1                         0 
8                      1                         0 
9                      1                         0 
10                     0                         1 
11                     0                         1 
12                     0                         1 
13                     0                         1 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[30, 0, 0], addx=True))</code></p><pre class="out">    pred     se   ci.lb  ci.ub   pi.lb  pi.ub X.intrcpt X.ablat 
 -0.5251 0.2923 -1.0980 0.0478 -1.4651 0.4149         1      30 
 X.factor(alloc)random X.factor(alloc)systematic 
                     0                         0 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[30, 1, 0], addx=True))</code></p><pre class="out">    pred     se   ci.lb   ci.ub   pi.lb  pi.ub X.intrcpt X.ablat 
 -0.7926 0.1941 -1.1729 -0.4122 -1.6293 0.0442         1      30 
 X.factor(alloc)random X.factor(alloc)systematic 
                     1                         0 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[30, 0, 1], addx=True))</code></p><pre class="out">    pred     se   ci.lb  ci.ub   pi.lb  pi.ub X.intrcpt X.ablat 
 -0.4666 0.2420 -0.9410 0.0078 -1.3501 0.4168         1      30 
 X.factor(alloc)random X.factor(alloc)systematic 
                     0                         1 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods={&quot;sys&quot;: 0, &quot;ran&quot;: 0, &quot;abl&quot;: 30}))</code></p><pre class="out">    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.5251 0.2923 -1.0980 0.0478 -1.4651 0.4149 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods={&quot;sys&quot;: 0, &quot;ran&quot;: 1, &quot;abl&quot;: 30}))</code></p><pre class="out">    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.7926 0.1941 -1.1729 -0.4122 -1.6293 0.0442 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods={&quot;sys&quot;: 1, &quot;ran&quot;: 0, &quot;abl&quot;: 30}))</code></p><pre class="out">    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.4666 0.2420 -0.9410 0.0078 -1.3501 0.4168 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/predict.rma.html#examples">the examples of the R help page <code>predict.rma</code></a>.</p>
```
