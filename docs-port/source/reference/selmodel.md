```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `selmodel`

```{raw} html
<p class="rd-title sig-summary">Selection Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.selmodel(</span><span class="sig-l">    x, type=None, alternative=&quot;greater&quot;, prec=None, subset=None, delta=None,</span><span class="sig-l">    steps=None, decreasing=False, verbose=False, digits=None, control=None,</span><span class="sig-l">    **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/_selmodel.py#L827-L837">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/selmodel.html"><code>selmodel</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/selection-models.html">selection models</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: selmodel() / selmodel.rma.uni().  ``type`` is matched as R does (grep against the type names).</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, the argument must be a boolean vector with one element per study used in the model fit (for example dat[&quot;Preregistered&quot;] == &quot;Not Pre-Registered&quot; when no studies were dropped for missing values).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>Also available are nlminb (a translation of R&#x27;s nlminb routine) and solnp (a translation of Rsolnp::solnp(); the default for type=&quot;stepcon&quot;).</li><li>The many other optimizers that R offers (the minqa, nloptr, alabama, dfoptim, ucminf, lbfgsb3c, subplex, BB, optimx and optimParallel packages, and nlm) are not available in Python yet.</li><li>The R options hesspack=&quot;pracma&quot; and hesspack=&quot;calculus&quot; are not available in Python yet.</li><li>The more detailed progress output of R (verbose=2, and verbose=3, which draws the selection function as the optimization proceeds) is not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class RmaUniSelmodel (a subclass of RmaUni). It contains the same components as a regular fitted model, but the parameter estimates are based on the selection model. Most importantly, the elements beta to se_tau2 below are modified based on the selection model, and the elements from delta onwards are added. With ptable=True, only the table of p-value counts is returned.</p></div>
```

## Description

```{raw} html
<p>Function to fit selection models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

selmodel(
    x, type=None, alternative="greater", prec=None, subset=None, delta=None,
    steps=None, decreasing=False, verbose=False, digits=None, control=None,
    **ddd
)
# S3 method for class 'rma.uni'
selmodel(
    x, type=None, alternative="greater", prec=None, subset=None, delta=None,
    steps=None, decreasing=False, verbose=False, digits=None, control=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model of class RmaUni (from rma() or rma_uni()).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>None</code></td><td>string to specify the type of selection model. Possible options are &quot;beta&quot;, &quot;halfnorm&quot;, &quot;negexp&quot;, &quot;logistic&quot;, &quot;power&quot;, &quot;negexppow&quot;, &quot;stepfun&quot;, &quot;trunc&quot;, and &quot;truncest&quot;. Can be abbreviated (matched as a pattern against the type names, as in R). Must be specified.<br><span class="small">Python: Type=&quot;stepcon&quot; is fitted with a translation of Rsolnp::solnp(); the main fit equals R to about 1e-8 in the log-likelihood and 1e-5 in the estimates (checked by an independent reviewer on fresh R cases); the LRT.tau2 refit of stepcon depends on the linear-algebra library and can differ from R (see the notes on accuracy).</span></td></tr><tr data-args="alternative" data-r="alternative"><td><code>alternative</code></td><td><code>alternative</code></td><td><code>&quot;greater&quot;</code></td><td>string to specify the sidedness of the hypothesis when testing the effect size estimates. Possible options are &quot;greater&quot; (the default), &quot;less&quot;, or &quot;two.sided&quot;. Can be abbreviated.</td></tr><tr data-args="prec" data-r="prec"><td><code>prec</code></td><td><code>prec</code></td><td><code>None</code></td><td>optional string to specify the measure of precision (only relevant for selection models that can incorporate this into the selection function). Possible options are &quot;sei&quot;, &quot;vi&quot;, &quot;ninv&quot;, or &quot;sqrtninv&quot;.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>optional boolean vector (list or numpy array of length k, the number of studies used in the model) to specify the subset of studies to which the selection function applies.<br><span class="small">Python: Numeric index vectors and expressions evaluated within the data of the original model fit (as in R) are not available in Python yet; build the boolean vector yourself.</span></td></tr><tr data-args="delta" data-r="delta"><td><code>delta</code></td><td><code>delta</code></td><td><code>None</code></td><td>optional numeric vector (of the same length as the number of selection model parameters) to fix the corresponding $\delta$ value(s). A $\delta$ value can be fixed by setting the corresponding element of this argument to the desired value. A $\delta$ value will be estimated if the corresponding element is set equal to numpy.nan.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>None</code></td><td>numeric vector of one or more values that can or must be specified for certain selection functions.</td></tr><tr data-args="decreasing" data-r="decreasing"><td><code>decreasing</code></td><td><code>decreasing</code></td><td><code>False</code></td><td>logical to specify whether the $\delta$ values in a step function selection model must be a monotonically decreasing function of the p-values (the default is False). Only relevant when type=&quot;stepfun&quot;.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the model fitting (the default is False). See Note.<br><span class="small">Python: Only a short start message is shown; the integer levels of R (more detail, and drawing the selection function while fitting) are not available in Python yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>optional dict of control values for the estimation algorithm. Names may use &#x27;.&#x27; or &#x27;_&#x27; (for example delta.max or delta_max). See Note.<br><span class="small">Python: The optim optimizer with method &quot;BFGS&quot; (default) or &quot;Nelder-Mead&quot;, nlminb, and solnp (the default for type=&quot;stepcon&quot;) are available in Python; nloptr (it stops with a not-implemented error), alabama, constrOptim.nl for stepcon, the other R optimizers and hesspack=&quot;calculus&quot; are not available yet.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: The recognised extra arguments are listed next; others give a warning.</span><br><span class="small">Python: also accepted here: <code>tau2</code> (Fix the value of $\tau^2$ in the selection model instead of estimating it.); <code>beta</code> (Fix the values of the model coefficients instead of estimating them.); <code>skiphes</code> (Skip computing the Hessian (no standard errors).); <code>skiphet</code> (Skip the likelihood ratio test for $\tau^2$.); <code>skipintcheck</code> (Skip the check that the integral of the weighted density can be computed.); <code>scaleprec</code> (Set to False to switch off the automatic rescaling of the chosen precision measure (R documents this in Note).); <code>defmap</code> (Use the default parameter mapping for the $\delta$ parameters.); <code>ptable</code> (If True, only return the table of p-value counts per interval defined by steps, without fitting the model.); <code>retopt</code> (Return the raw optimizer output.); <code>pval</code> (Supply the p-values used by the selection function directly.); <code>mapfun</code> (Custom function mapping the unconstrained parameters to the $\delta$ scale.); <code>mapinvfun</code> (Inverse of mapfun.); <code>time</code> (Accepted for compatibility with R.)</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Selection models are a general class of models that attempt to model the process by which the studies included in a meta-analysis may have been influenced by some form of publication bias. If a particular selection model is an adequate approximation for the underlying selection process, then the model provides estimates of the parameters of interest (e.g., the average true effect and the amount of heterogeneity in the true effects) that are &#x27;corrected&#x27; for this selection process (i.e., they are estimates of the parameters in the population of studies before any selection has taken place). The present function fits a variety of such selection models. To do so, one should pass an object fitted with the rma_uni() function to the first argument. The model that will then be fitted is of the same form as the original model combined with the specific selection model chosen (see below for possible options). For example, if the original model was a random-effects model, then a random-effects selection model will be fitted. Similarly, if the original model included moderators, then they will also be accounted for in the selection model fitted. Model fitting is done via maximum likelihood (ML) estimation over the fixed- and random-effects parameters (e.g., $\mu$ and $\tau^2$ in a random-effects model) and the selection model parameters.</p><p>Argument type determines the specific type of selection model that should be fitted. Many selection models are based on the idea that selection may have taken place based on the p-values of the studies. In particular, let $y_i$ and $v_i$ denote the effect size estimate and the corresponding sampling variance of the ith study. Then $z_i = y_i / \sqrt{v_i}$ is the (Wald-type) test statistic for testing the null hypothesis $H_0: \theta_i = 0$ and $p_i = 1 - \Phi(z_i)$ (if alternative=&quot;greater&quot;), $p_i = \Phi(z_i)$ (if alternative=&quot;less&quot;), or $p_i = 2(1 - \Phi(|z_i|))$ (if alternative=&quot;two.sided&quot;) the corresponding (one- or two-sided) p-value, where $\Phi()$ denotes the cumulative distribution function of a standard normal distribution. Finally, let $w(p_i)$ denote some function that specifies the relative likelihood of selection given the p-value of a study.</p><p>If $w(p_i) &gt; w(p_{i&#x27;})$ when $p_i &lt; p_{i&#x27;}$ (i.e., $w(p_i)$ is larger for smaller p-values), then alternative=&quot;greater&quot; implies selection in favor of increasingly significant positive effects, alternative=&quot;less&quot; implies selection in favor of increasingly significant negative effects, and alternative=&quot;two.sided&quot; implies selection in favor of increasingly significant effects regardless of their direction.</p><h3 class="rd-sub">Beta Selection Model</h3><p>When type=&quot;beta&quot;, the function can be used to fit the &#x27;beta selection model&#x27; by Citkowicz and Vevea (2017). For this model, the selection function is given by $w(p_i) = p_i^{\delta_1 - 1} \times (1 - p_i)^{\delta_2 - 1}$ where $\delta_1 &gt; 0$ and $\delta_2 &gt; 0$. The null hypothesis $H_0: \delta_1 = \delta_2 = 1$ represents the case where there is no selection according to the model. Note that the model allows for a non-monotonic selection function.</p><p>As suggested by Pustejovsky (2024), the model can be modified by truncating p-values smaller or larger than certain thresholds. The modified selection function is then given by $w(p_i) = \tilde{p}_i^{\delta_1 - 1} \times (1 - \tilde{p}_i)^{\delta_2 - 1}$ where $\tilde{p}_i = \min(\max(\alpha_1, p_i), \alpha_2)$. To fit such a selection model, one should specify the two $\alpha$ values (with $0 &lt; \alpha &lt; 1$) via the steps argument.</p><h3 class="rd-sub">Half-Normal, Negative-Exponential, Logistic, and Power Selection Models</h3><p>Preston et al. (2004) suggested the first three of the following selection functions: half-normal (type=&quot;halfnorm&quot;): $w(p_i) = \exp(-\delta \times p_i^2)$; negative-exponential (type=&quot;negexp&quot;): $w(p_i) = \exp(-\delta \times p_i)$; logistic (type=&quot;logistic&quot;): $w(p_i) = 2 \times \exp(-\delta \times p_i) / (1 + \exp(-\delta \times p_i))$; power (type=&quot;power&quot;): $w(p_i) = (1 - p_i)^\delta$.</p><p>The power selection model is added here as it has similar properties as the models suggested by Preston et al. (2004). For all models, assume $\delta \ge 0$, so that all functions imply a monotonically decreasing relationship between the p-value and the selection probability. For all functions, $H_0: \delta = 0$ implies no selection.</p><p>Here, these functions are extended to allow for the possibility that $w(p_i) = 1$ for p-values below a certain significance threshold denoted by $\alpha$ (e.g., to model the case that the relative likelihood of selection is equally high for all significant studies but decreases monotonically for p-values above the significance threshold). To fit such a selection model, one should specify the $\alpha$ value (with $0 &lt; \alpha &lt; 1$) via the steps argument. There should be at least one observed p-value below and one observed p-value above the chosen threshold to fit these models. The selection functions are then given by $\min(1, w(p_i) / w(\alpha))$.</p><p>Preston et al. (2004) also suggested selection functions where the relative likelihood of selection not only depends on the p-value, but also the precision (e.g., standard error) of the estimate (if two studies have similar p-values, it may be plausible to assume that the larger / more precise study has a higher probability of selection). These selection functions (plus the corresponding power function) are given by: half-normal: $w(p_i) = \exp(-\delta \times \mathrm{prec}_i \times p_i^2)$; negative-exponential: $w(p_i) = \exp(-\delta \times \mathrm{prec}_i \times p_i)$; logistic: $w(p_i) = 2 \times \exp(-\delta \times \mathrm{prec}_i \times p_i) / (1 + \exp(-\delta \times \mathrm{prec}_i \times p_i))$; power: $w(p_i) = (1 - p_i)^{\delta \times \mathrm{prec}_i}$,</p><p>where $\mathrm{prec}_i = \sqrt{v_i}$ (i.e., the standard error of the ith study) according to Preston et al. (2004). Here, this idea is generalized to allow the user to specify the specific measure of precision to use (via the prec argument). Possible options are prec=&quot;sei&quot; for the standard errors, prec=&quot;vi&quot; for the sampling variances, prec=&quot;ninv&quot; for the inverse of the sample sizes, and prec=&quot;sqrtninv&quot; for the inverse square root of the sample sizes.</p><p>Using some function of the sample sizes as a measure of precision is only possible when information about the sample sizes is actually stored within the object passed to the selmodel function. See Note.</p><p>Note that $\mathrm{prec}_i$ is really a measure of imprecision (with higher values corresponding to lower precision). Also, regardless of the specific measure chosen, the values are actually rescaled with $\mathrm{prec}_i = \mathrm{prec}_i / \max(\mathrm{prec}_i)$ inside of the function, such that $\mathrm{prec}_i = 1$ for the least precise study and $\mathrm{prec}_i &lt; 1$ for the remaining studies (the rescaling does not actually change the fit of the model, it only helps to improve the stability of the model fitting algorithm).</p><p>One can also use the steps argument as described above in combination with these selection functions (studies with p-values below the chosen threshold then have $w(p_i) = 1$ regardless of their exact p-value or precision).</p><h3 class="rd-sub">Negative Exponential Power Selection Model</h3><p>As an extension of the half-normal and negative-exponential models, one can also choose type=&quot;negexppow&quot; for a &#x27;negative exponential power selection model&#x27;. The selection function for this model is given by $w(p_i) = \exp(-\delta_1 \times p_i^{1/\delta_2})$ where $\delta_1 \ge 0$ and $\delta_2 \ge 0$ (see Begg &amp; Mazumdar, 1994, although here a different parameterization is used, such that increasing $\delta_2$ leads to more severe selection).</p><p>This model affords greater flexibility in the shape of the selection function, but requires the estimation of the additional power parameter (the half-normal and negative-exponential models are therefore special cases when fixing $\delta_2$ to 0.5 or 1, respectively). $H_0: \delta_1 = 0$ again implies no selection, but so does $H_0: \delta_2 = 0$.</p><p>One can again use the steps argument to specify a single significance threshold, $\alpha$, so that $w(p_i) = 1$ for p-values below this threshold and otherwise $w(p_i)$ follows the selection function as given above. One can also use the prec argument to specify a measure of precision in combination with this model, which leads to the selection function $w(p_i) = \exp(-\delta_1 \times \mathrm{prec}_i \times p_i^{1/\delta_2})$ and hence is the logical extension of the negative exponential power selection model that also incorporates some measure of precision into the selection process.</p><h3 class="rd-sub">Step Function Selection Models</h3><p>When type=&quot;stepfun&quot;, the function can be used to fit &#x27;step function models&#x27; as described by Iyengar and Greenhouse (1988), Hedges (1992), Vevea and Hedges (1995), Vevea and Woods (2005), and others. For these models, one must specify one or multiple values via the steps argument, which define intervals in which the relative likelihood of selection is constant. Let $\alpha_1 &lt; \alpha_2 &lt; \ldots &lt; \alpha_c$ denote these cutpoints sorted in increasing order, with the constraint that $\alpha_c = 1$ (if the highest value specified via steps is not 1, the function will automatically add this cutpoint), and define $\alpha_0 = 0$. The selection function is then given by $w(p_i) = \delta_j$ for $\alpha_{j-1} &lt; p_i \le \alpha_j$ where $\delta_j \ge 0$. To make the model identifiable, we set $\delta_1 = 1$. The $\delta_j$ values therefore denote the likelihood of selection in the various intervals relative to the interval for p-values between 0 and $\alpha_1$. Hence, the null hypothesis $H_0: \delta_j = 1$ for $j = 1, \ldots, c$ implies no selection.</p><p>For example, if steps=[0.05, 0.10, 0.50, 1], then $\delta_2$ is the likelihood of selection for p-values between 0.05 and 0.10, $\delta_3$ is the likelihood of selection for p-values between 0.10 and 0.50, and $\delta_4$ is the likelihood of selection for p-values between 0.50 and 1 relative to the likelihood of selection for p-values between 0 and 0.05.</p><p>There should be at least one observed p-value within each interval to fit this model. If there are no p-values between $\alpha_0 = 0$ and $\alpha_1$ (i.e., within the first interval for which $\delta_1 = 1$), then estimates of $\delta_2, \ldots, \delta_c$ will try to drift to infinity. If there are no p-values between $\alpha_{j-1}$ and $\alpha_j$ for $j = 2, \ldots, c$, then $\delta_j$ will try to drift to zero. In either case, results should be treated with great caution. A common practice is then to collapse and/or adjust the intervals until all intervals contain at least one study. By setting ptable=True, the function simply returns the p-value table and does not attempt any model fitting.</p><p>Note that when alternative=&quot;greater&quot; or alternative=&quot;less&quot; (i.e., when we assume that the relative likelihood of selection is not only related to the p-values of the studies, but also the directionality of the effects), then it would usually make sense to divide conventional levels of significance (e.g., 0.05) by 2 before passing these values to the steps argument. For example, if we think that studies were selected for positive effects that are significant at two-tailed $\alpha = 0.05$, then we should use alternative=&quot;greater&quot; in combination with steps=[0.025, 1].</p><p>When specifying a single cutpoint in the context of a random-effects model (typically steps=[0.025, 1] with either alternative=&quot;greater&quot; or alternative=&quot;less&quot;), this model is sometimes called the &#x27;three-parameter selection model&#x27; (3PSM), corresponding to the parameters $\mu$, $\tau^2$, and $\delta_2$ (e.g., Carter et al., 2019; McShane et al., 2016; Pustejovsky &amp; Rodgers, 2019). The same idea but in the context of an equal-effects model was also described by Iyengar and Greenhouse (1988).</p><p>Note that $\delta_j$ (for $j = 2, \ldots, c$) can be larger than 1 (implying a greater likelihood of selection for p-values in the corresponding interval relative to the first interval). With control={&quot;delta_max&quot;: 1}, one can enforce that the likelihood of selection for p-values above the first cutpoint can never be greater than the likelihood of selection for p-values below it. This constraint should be used with caution, as it may force $\delta_j$ estimates to fall on the boundary of the parameter space. Alternatively, one can set decreasing=True, in which case the $\delta_j$ values must be a monotonically decreasing function of the p-values (which also forces $\delta_j \le 1$). This feature should be considered experimental.</p><p>One of the challenges when fitting this model with many cutpoints is the large number of parameters that need to be estimated (which is especially problematic when the number of studies is small). An alternative approach suggested by Vevea and Woods (2005) is to fix the $\delta_j$ values to some a priori chosen values instead of estimating them. One can then conduct a sensitivity analysis by examining the results (e.g., the estimates of $\mu$ and $\tau^2$ in a random-effects model) for a variety of different sets of $\delta_j$ values (reflecting more or less severe forms of selection). This can be done by specifying the $\delta_j$ values via the delta argument. Table 1 in Vevea and Woods (2005) provides some illustrative examples of moderate and severe selection functions for one- and two-tailed selection. The code below creates a dict that contains these functions.</p><p>tab = {<br>
    &quot;steps&quot;:       [0.005, 0.01, 0.05, 0.10, 0.25, 0.35, 0.50, 0.65, 0.75, 0.90, 0.95, 0.99, 0.995, 1],<br>
    &quot;delta.mod.1&quot;: [1, 0.99, 0.95, 0.80, 0.75, 0.65, 0.60, 0.55, 0.50, 0.50, 0.50, 0.50, 0.50, 0.50],<br>
    &quot;delta.sev.1&quot;: [1, 0.99, 0.90, 0.75, 0.60, 0.50, 0.40, 0.35, 0.30, 0.25, 0.10, 0.10, 0.10, 0.10],<br>
    &quot;delta.mod.2&quot;: [1, 0.99, 0.95, 0.90, 0.80, 0.75, 0.60, 0.60, 0.75, 0.80, 0.90, 0.95, 0.99, 1.00],<br>
    &quot;delta.sev.2&quot;: [1, 0.99, 0.90, 0.75, 0.60, 0.50, 0.25, 0.25, 0.50, 0.60, 0.75, 0.90, 0.99, 1.00]}</p><p>These four functions are &quot;merely examples and should not be regarded as canonical&quot; (Vevea &amp; Woods, 2005).</p><h3 class="rd-sub">Truncated Distribution Selection Model</h3><p>When type=&quot;trunc&quot;, the model assumes that the relative likelihood of selection depends not on the p-value but on the value of the effect size estimate of a study. Let $y_c$ denote a single cutpoint (which can be specified via argument steps and which is assumed to be 0 when unspecified). Let $w(y_i) = 1$ if $y_i &gt; y_c$ and $w(y_i) = \delta_1$ if $y_i \le y_c$ denote the selection function when alternative=&quot;greater&quot; and $w(y_i) = 1$ if $y_i &lt; y_c$ and $w(y_i) = \delta_1$ if $y_i \ge y_c$ when alternative=&quot;less&quot; (note that alternative=&quot;two.sided&quot; is not an option for this type of selection model). Therefore, when alternative=&quot;greater&quot;, $\delta_1$ denotes the likelihood of selection for effect size estimates that fall below the chosen cutpoint relative to those that fall above it (and vice-versa when alternative=&quot;less&quot;). Hence, the null hypothesis $H_0: \delta_1 = 1$ implies no selection.</p><p>In principle, it is also possible to obtain a maximum likelihood estimate of the cutpoint. For this, one can set type=&quot;truncest&quot;, in which case the selection function is given by $w(y_i) = 1$ if $y_i &gt; \delta_2$ and $w(y_i) = \delta_1$ if $y_i \le \delta_2$ when alternative=&quot;greater&quot; and analogously when alternative=&quot;less&quot;. Therefore, instead of specifying the cutpoint via the steps argument, it is estimated via $\delta_2$. Note that estimating both $\delta_1$ and $\delta_2$ simultaneously is typically very difficult (the likelihood surface is often quite rugged with multiple local optima) and will require a large number of studies. The implementation of this selection function should be considered experimental.</p><p>Models similar to those described above were proposed by Rust et al. (1990) and Formann (2008), but made various simplifying assumptions (e.g., Formann assumed $\delta_1 = 0$) and did not account for the heteroscedastic nature of the sampling variances of the effect size estimates, nor did they allow for heterogeneity in the true effects or the influence of moderators.</p><h3 class="rd-sub">Subsets of Studies Affected and Unaffected by Publication Bias</h3><p>In some meta-analyses, some of the studies are known (or are assumed) to be free of publication bias (e.g., preregistered studies). In this case, the selection function should only apply to a subset of the studies (e.g., the non-registered studies). Using the subset argument, one can specify to which subset of studies the selection function should apply (note though that all studies are still included in the model fitting).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.uni&quot;,&quot;rma&quot;)</code>. The object is a list containing the same components as a regular <code>c(&quot;rma.uni&quot;,&quot;rma&quot;)</code> object, but the parameter estimates are based on the selection model. Most importantly, the following elements are modified based on the selection model:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>estimated coefficients of the model.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>standard errors of the coefficients.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>test statistics of the coefficients.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>vb</code></td><td><code>vb</code></td><td>variance-covariance matrix of the estimated coefficients.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>estimated amount of (residual) heterogeneity. Always 0 when method=&quot;EE&quot;.</td></tr><tr><td><code>se_tau2</code></td><td><code>se.tau2</code></td><td>standard error of the estimated amount of (residual) heterogeneity.</td></tr></tbody></table><p>In addition, the object contains the following additional elements:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>delta</code></td><td><code>delta</code></td><td>estimated selection model parameter(s).</td></tr><tr><td><code>se_delta</code></td><td><code>se.delta</code></td><td>corresponding standard error(s).</td></tr><tr><td><code>zval_delta</code></td><td><code>zval.delta</code></td><td>corresponding test statistic(s).</td></tr><tr><td><code>pval_delta</code></td><td><code>pval.delta</code></td><td>corresponding p-value(s).</td></tr><tr><td><code>ci_lb_delta</code></td><td><code>ci.lb.delta</code></td><td>lower bound of the confidence intervals for the parameter(s).</td></tr><tr><td><code>ci_ub_delta</code></td><td><code>ci.ub.delta</code></td><td>upper bound of the confidence intervals for the parameter(s).</td></tr><tr><td><code>LRT</code></td><td><code>LRT</code></td><td>test statistic of the likelihood ratio test for the selection model parameter(s).</td></tr><tr><td><code>LRTdf</code></td><td><code>LRTdf</code></td><td>degrees of freedom for the likelihood ratio test.</td></tr><tr><td><code>LRTp</code></td><td><code>LRTp</code></td><td>p-value for the likelihood ratio test.</td></tr><tr><td><code>LRT_tau2</code></td><td><code>LRT.tau2</code></td><td>test statistic of the likelihood ratio test for testing $H_0: \tau^2 = 0$ (nan when fitting an equal-effects model).</td></tr><tr><td><code>LRTp_tau2</code></td><td><code>LRTp.tau2</code></td><td>p-value for the likelihood ratio test.</td></tr><tr><td><code>ptable</code></td><td><code>ptable</code></td><td>frequency table for the observed p-values falling into the intervals defined by the steps argument (None when steps is not specified).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table>
```

## Methods

```{raw} html
<p>The results of the fitted model are printed with print() (or render_selmodel() for the text). The estimated selection function can be drawn with plot_selmodel(). The profile_selmodel() function can be used to obtain a plot of the log-likelihood as a function of $\tau^2$ and/or the selection model parameter(s) of the model. Corresponding confidence intervals can be obtained with confint_selmodel().</p>
```

## Note

```{raw} html
<p>Model fitting is done via numerical optimization over the model parameters. By default, a quasi-Newton (BFGS) optimizer that follows R&#x27;s optim() with method &quot;BFGS&quot; is used. One can also choose the Nelder-Mead method via the control argument (e.g., control={&quot;optimizer&quot;: &quot;Nelder-Mead&quot;}). Also available are nlminb and solnp (a translation of Rsolnp::solnp(); the default for type=&quot;stepcon&quot;).</p><p>Additional control parameters for the optimizer can be specified via the control argument (e.g., control={&quot;maxit&quot;: 1000, &quot;reltol&quot;: 1e-8}); the optim options maxit, reltol, abstol and ndeps are recognised.</p><p>All selection models (except for type=&quot;stepfun&quot;, type=&quot;trunc&quot;, and type=&quot;truncest&quot;) require repeated evaluations of an integral, which is done via adaptive quadrature (the same QUADPACK routine as R&#x27;s integrate() function). One can adjust the settings of the integration via control element intCtrl, which is a dict of named settings (e.g., control={&quot;intCtrl&quot;: {&quot;rel_tol&quot;: 1e-4, &quot;subdivisions&quot;: 100}}).</p><p>The starting values for the fixed effects, the $\tau^2$ value (only relevant in random/mixed-effects selection models), and the $\delta$ parameter(s) are chosen automatically by the function, but one can also set the starting values manually via the control argument by specifying a vector of the appropriate length for beta_init, a single value for tau2_init, and a vector of the appropriate length for delta_init (the R spellings beta.init, tau2.init and delta.init are also accepted).</p><p>By default, the $\delta$ parameter(s) are constrained to a certain range, which improves the stability of the optimization algorithm. For all models, the maximum is set to 100 and the minimum to 0 (except for type=&quot;beta&quot;, where the minimum for both parameters is 1e-5, and when type=&quot;stepfun&quot; with decreasing=True, in which case the maximum is set to 1). These defaults can be changed via the control argument by specifying a scalar or a vector of the appropriate length for delta_min and/or delta_max. For example, control={&quot;delta_max&quot;: float(&quot;inf&quot;)} lifts the upper bound. Note that when a parameter estimate drifts close to its imposed bound, a warning will be issued.</p><p>A difficulty with fitting the beta selection model (i.e., type=&quot;beta&quot;) is the behavior of $w(p_i)$ when $p_i = 0$ or $p_i = 1$. When $\delta_1 &lt; 1$ or $\delta_2 &lt; 1$, then this leads to selection weights equal to infinity, which causes problems when computing the likelihood function. Following Citkowicz and Vevea (2017), this problem can be avoided by censoring p-values too close to 0 or 1. The specific censoring point can be set via the pval_min element of the control argument. The default for this selection model is pval_min=1e-5. A similar issue arises for the power selection model (i.e., type=&quot;power&quot;) when $p_i = 1$. Again, pval_min=1e-5 is used to circumvent this issue. For all other selection models, the default is pval_min=0.</p><p>The variance-covariance matrix corresponding to the estimates of the fixed effects, the $\tau^2$ value (only relevant in random/mixed-effects selection models), and the $\delta$ parameter(s) is obtained by inverting the Hessian, which is numerically approximated with the Richardson extrapolation method of the numDeriv R package (reproduced natively). This may fail, leading to missing values for the standard errors and hence test statistics, p-values, and confidence interval bounds. One can set control argument hessianCtrl to named settings for the Hessian approximation (the default is r=6). When $\tau^2$ is estimated to be smaller than either $10^{-4}$ or $\min(v_1, \ldots, v_k)/10$ (where $v_i$ denotes the sampling variances of the ith study), then $\tau^2$ is effectively treated as zero for computing the standard errors (which helps to avoid numerical problems in approximating the Hessian). This cutoff can be adjusted via the tau2tol control argument (e.g., tau2tol=0 to switch off this behavior). Similarly, for type=&quot;beta&quot; and type=&quot;stepfun&quot;, $\delta$ estimates below $10^{-4}$ are treated as effectively zero for computing the standard errors. In this case, the corresponding standard errors are missing. This cutoff can be adjusted via the deltatol control argument (e.g., deltatol=0 to switch off this behavior).</p><p>Setting verbose=True prints a short message when fitting starts. The more detailed progress output of R (verbose=2, and verbose=3.</p><p>For selection functions where the prec argument is relevant, using a function of the sample sizes as the measure of precision (i.e., prec=&quot;ninv&quot; or prec=&quot;sqrtninv&quot;) is only possible when information about the sample sizes is actually stored within the object passed to the selmodel function. That should automatically be the case when the effect size estimates were computed with the escalc function or when the estimates were computed within the model fitting function. Otherwise, one can pass the sample sizes to rma_uni() via its ni argument.</p><p>Finally, the automatic rescaling of the chosen precision measure can be switched off by setting scaleprec=False.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Begg, C. B., &amp; Mazumdar, M. (1994). Operating characteristics of a rank correlation test for publication bias. Biometrics, 50(4), 1088-1101. <a href="https://doi.org/10.2307/2533446">https://doi.org/10.2307/2533446</a></li><li>Carter, E. C., Schönbrodt, F. D., Gervais, W. M., &amp; Hilgard, J. (2019). Correcting for bias in psychology: A comparison of meta-analytic methods. Advances in Methods and Practices in Psychological Science, 2(2), 115-144. <a href="https://doi.org/10.1177/2515245919847196">https://doi.org/10.1177/2515245919847196</a></li><li>Citkowicz, M., &amp; Vevea, J. L. (2017). A parsimonious weight function for modeling publication bias. Psychological Methods, 22(1), 28-41. <a href="https://doi.org/10.1037/met0000119">https://doi.org/10.1037/met0000119</a></li><li>Formann, A. K. (2008). Estimating the proportion of studies missing for meta-analysis due to publication bias. Contemporary Clinical Trials, 29(5), 732-739. <a href="https://doi.org/10.1016/j.cct.2008.05.004">https://doi.org/10.1016/j.cct.2008.05.004</a></li><li>Hedges, L. V. (1992). Modeling publication selection effects in meta-analysis. Statistical Science, 7(2), 246-255. <a href="https://doi.org/10.1214/ss/1177011364">https://doi.org/10.1214/ss/1177011364</a></li><li>Iyengar, S., &amp; Greenhouse, J. B. (1988). Selection models and the file drawer problem. Statistical Science, 3(1), 109-117. <a href="https://doi.org/10.1214/ss/1177013012">https://doi.org/10.1214/ss/1177013012</a></li><li>McShane, B. B., Bockenholt, U., &amp; Hansen, K. T. (2016). Adjusting for publication bias in meta-analysis: An evaluation of selection methods and some cautionary notes. Perspectives on Psychological Science, 11(5), 730-749. <a href="https://doi.org/10.1177/1745691616662243">https://doi.org/10.1177/1745691616662243</a></li><li>Preston, C., Ashby, D., &amp; Smyth, R. (2004). Adjusting for publication bias: Modelling the selection process. Journal of Evaluation in Clinical Practice, 10(2), 313-322. <a href="https://doi.org/10.1111/j.1365-2753.2003.00457.x">https://doi.org/10.1111/j.1365-2753.2003.00457.x</a></li><li>Pustejovsky, J. E., &amp; Rodgers, M. A. (2019). Testing for funnel plot asymmetry of standardized mean differences. Research Synthesis Methods, 10(1), 57-71. <a href="https://doi.org/10.1002/jrsm.1332">https://doi.org/10.1002/jrsm.1332</a></li><li>Pustejovsky, J. E. (2024). Beta-density selection models for meta-analysis. <a href="https://jepusto.com/posts/beta-density-selection-models/">https://jepusto.com/posts/beta-density-selection-models/</a></li><li>Rust, R. T., Lehmann, D. R. &amp; Farley, J. U. (1990). Estimating publication bias in meta-analysis. Journal of Marketing Research, 27(2), 220-226. <a href="https://doi.org/10.1177/002224379002700209">https://doi.org/10.1177/002224379002700209</a></li><li>Vevea, J. L., &amp; Hedges, L. V. (1995). A general linear model for estimating effect size in the presence of publication bias. Psychometrika, 60(3), 419-435. <a href="https://doi.org/10.1007/BF02294384">https://doi.org/10.1007/BF02294384</a></li><li>Vevea, J. L., &amp; Woods, C. M. (2005). Publication bias in research synthesis: Sensitivity analysis using a priori weight functions. Psychological Methods, 10(4), 428-443. <a href="https://doi.org/10.1037/1082-989X.10.4.428">https://doi.org/10.1037/1082-989X.10.4.428</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="plot_selmodel.html"><code>plot_selmodel</code></a>: plot the estimated selection function</li><li><a href="profile_selmodel.html"><code>profile_selmodel</code></a>: profile the log-likelihood over a selection model parameter</li><li><a href="confint_selmodel.html"><code>confint_selmodel</code></a>: confidence intervals for the parameters of a selection model</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/selmodel.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 7 parts that R wraps in <code>\dontrun{}</code> are marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, selmodel, plot
import numpy as np
from metafor import escalc, rma, rma_mh, predict, funnel, transf_ztor

### example from Citkowicz and Vevea (2017) for beta selection model
### copy data into 'dat' and examine data
dat = load_dataset("dat.baskerville2012")
print(dat)

### fit random-effects model
res = rma("smd", np.asarray(dat["se"], dtype=float) ** 2, data=dat, method="ML", digits=3)
print(res)

### funnel plot
funnel(res, ylim=[0, 0.6], xlab="Standardized Mean Difference")

### fit beta selection model
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel = selmodel(res, type="beta")
print(sel)

# plot the selection function
plot(sel, ylim=[0, 40])

# only apply the selection function to studies with a quality score below 10
sel = selmodel(res, type="beta", subset=np.asarray(dat["score"], dtype=float) < 10)
print(sel)

# use a truncated beta selection function (need to switch optimizers to get convergence)
sel = selmodel(res, type="beta", steps=[0.025, 0.975], control={"optimizer": "nlminb"})
print(sel)
# ---- end of the part not run by default ----
### fit mixed-effects meta-regression model with 'blind' dummy variable as moderator
res = rma("smd", np.asarray(dat["se"], dtype=float) ** 2, data=dat, mods="~ blind", method="ML", digits=3)
print(res)

### predicted average effect for studies that do not and that do use blinding
print(predict(res, newmods=[0, 1]))

### fit beta selection model
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel = selmodel(res, type="beta")
print(sel)
print(predict(sel, newmods=[0, 1]))
# ---- end of the part not run by default ----

############################################################################
### example from Preston et al. (2004)
### copy data into 'dat' and examine data
dat = load_dataset("dat.hahn2001")
print(dat)

### meta-analysis of (log) odds rations using the Mantel-Haenszel method
res = rma_mh(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat, digits=2, slab=dat["study"])
print(res)

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat, drop00=True)
print(dat)

### fit equal-effects model
res = rma("yi", "vi", data=dat, method="EE")

### predicted odds ratio (with 95% CI)
print(predict(res, transf=np.exp, digits=2))

### funnel plot
funnel(res, atransf=np.exp, at=np.log([0.01, 0.1, 1, 10, 100]), ylim=[0, 2])

### fit half-normal, negative-exponential, logistic, and power selection models
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel1 = selmodel(res, type="halfnorm", alternative="less")
sel2 = selmodel(res, type="negexp",   alternative="less")
sel3 = selmodel(res, type="logistic", alternative="less")
sel4 = selmodel(res, type="power",    alternative="less")

# plot the selection functions
plot(sel1)
plot(sel2, add=True, col="blue")
plot(sel3, add=True, col="red")
plot(sel4, add=True, col="green")

# add legend (R: legend("topright", ...); with matplotlib, label the lines and call legend() on the axes)

# show estimates of delta (and corresponding SEs)
labels = ["Half-normal", "Negative-exponential", "Logistic", "Power"]
sels = [sel1, sel2, sel3, sel4]
for lab, s in zip(labels, sels):
    print(f"{lab:22s} delta = {float(np.ravel(s.delta)[0]):.2f}  se = {float(np.ravel(s.se_delta)[0]):.2f}")

# predicted odds ratios (with 95% CI)
print(predict(res, transf=np.exp, digits=2))
for s in sels:
    print(predict(s, transf=np.exp, digits=2))
# ---- end of the part not run by default ----
### fit selection models including standard error as precision measure (note: using
### scaleprec=FALSE here since Preston et al. (2004) did not use the rescaling)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel1 = selmodel(res, type="halfnorm", prec="sei", alternative="less", scaleprec=False)
sel2 = selmodel(res, type="negexp",   prec="sei", alternative="less", scaleprec=False)
sel3 = selmodel(res, type="logistic", prec="sei", alternative="less", scaleprec=False)
sel4 = selmodel(res, type="power",    prec="sei", alternative="less", scaleprec=False)

# show estimates of delta (and corresponding SEs)
labels = ["Half-normal", "Negative-exponential", "Logistic", "Power"]
sels = [sel1, sel2, sel3, sel4]
for lab, s in zip(labels, sels):
    print(f"{lab:22s} delta = {float(np.ravel(s.delta)[0]):.2f}  se = {float(np.ravel(s.se_delta)[0]):.2f}")

# predicted odds ratio (with 95% CI)
print(predict(res, transf=np.exp, digits=2))
for s in sels:
    print(predict(s, transf=np.exp, digits=2))
# ---- end of the part not run by default ----

############################################################################
### meta-analysis on the effect of environmental tobacco smoke on lung cancer risk
### copy data into 'dat' and examine data
dat = load_dataset("dat.hackshaw1998")
print(dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML")
print(res)

### funnel plot
funnel(res, atransf=np.exp, at=np.log([0.25, 0.5, 1, 2, 4, 8]), ylim=[0, 0.8])

### step function selection model
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel = selmodel(res, type="stepfun", alternative="greater", steps=[0.025, 0.10, 0.50, 1])
print(sel)

# plot the selection function
plot(sel)

# truncated distribution selection model (with steps=0 by default)
sel = selmodel(res, type="trunc")
print(sel)
# ---- end of the part not run by default ----

############################################################################
### meta-analysis on the effect of the color red on attractiveness ratings
### copy data into 'dat', select only results for male raters, and examine data
dat = load_dataset("dat.lehmann2018")
m = np.asarray(dat["Gender"], dtype=object) == "Males"
dat = {k: np.asarray(v)[m] for k, v in dat.items()}
print(dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML")
print(res)

### step function selection model (3PSM)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sel = selmodel(res, type="stepfun", alternative="greater", steps=0.025)
print(sel)

# step function selection model that only applies to the non-preregistered studies
sel = selmodel(res, type="stepfun", alternative="greater", steps=0.025,
               subset=np.asarray(dat["Preregistered"], dtype=object) == "Not Pre-Registered")
print(sel)
# ---- end of the part not run by default ----

############################################################################
### validity of student ratings example from Vevea & Woods (2005)
### copy data into 'dat' and examine data
dat = load_dataset("dat.cohen1981")
cols = list(dat.keys())
dat = {cols[i]: dat[cols[i]] for i in (0, 3, 4)}       # R: dat[c(1,4,5)]
print(dat)

### calculate r-to-z transformed correlations and corresponding sampling variances
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=dat)
print(dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML", digits=3)
print(res)

### predicted average correlation (with 95% CI)
print(predict(res, transf=transf_ztor))

### funnel plot
funnel(res, ylim=[0, 0.4])

### selection functions from Vevea & Woods (2005)
### apply step function model with a priori chosen selection weights
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# tab: the selection weights defined just before this part of R's example
tab = {
    "steps": [0.005, 0.01, 0.05, 0.10, 0.25, 0.35, 0.50, 0.65, 0.75, 0.90, 0.95, 0.99, 0.995, 1],
    "delta.mod.1": [1, 0.99, 0.95, 0.80, 0.75, 0.65, 0.60, 0.55, 0.50, 0.50, 0.50, 0.50, 0.50, 0.50],
    "delta.sev.1": [1, 0.99, 0.90, 0.75, 0.60, 0.50, 0.40, 0.35, 0.30, 0.25, 0.10, 0.10, 0.10, 0.10],
    "delta.mod.2": [1, 0.99, 0.95, 0.90, 0.80, 0.75, 0.60, 0.60, 0.75, 0.80, 0.90, 0.95, 0.99, 1.00],
    "delta.sev.2": [1, 0.99, 0.90, 0.75, 0.60, 0.50, 0.25, 0.25, 0.50, 0.60, 0.75, 0.90, 0.99, 1.00]}
sel = {k: selmodel(res, type="stepfun", steps=tab["steps"], delta=v) for k, v in tab.items() if k != "steps"}

# estimates (transformed correlation) and tau^2 values
for k, s in [("res", res)] + list(sel.items()):
    print(f"{k:12s} estimate = {float(np.ravel(s.beta)[0]):.2f}  varcomp = {float(s.tau2):.3f}")
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim

              author  year  score design  ...  hours  tailor   smd    se
0      Kottke et al.  1992      6    cct  ...   1.00       1  1.01  0.52
1     McBride et al.  2000      6    rct  ...   1.00       1  0.82  0.46
2      Stange et al.  2000      6    rct  ...   1.50       1  0.59  0.23
3        Lobo et al.  2004      6    rct  ...   1.00       1  0.44  0.18
4   Roetzhiem et al.  2005      6   crct  ...   1.00       0  0.84  0.29
5        Hogg et al.  2008      6    cct  ...   1.50       1  0.73  0.29
6        Aspy et al.  2008      6    cct  ...   6.00       1  1.12  0.36
7        Jaen et al.  2010      6    rct  ...   6.00       1  0.04  0.37
8    Cockburn et al.  1992      7    rct  ...   0.25       0  0.24  0.15
9      Modell et al.  1998      7    rct  ...   1.00       0  0.32  0.40
10     Engels et al.  2006      7    rct  ...   1.00       1  1.04  0.32
11       Aspy et al.  2008      7    rct  ...   6.00       1  1.31  0.57
12   Deitrich et al.  1992      8    rct  ...   1.00       1  0.59  0.29
13       Lobo et al.  2002      8    rct  ...   1.00       1  0.66  0.19
14      Bryce et al.  1995      9    rct  ...  15.00       0  0.62  0.31
15  Kinsinger et al.  1998      9    rct  ...   0.75       1  0.47  0.27
16    Solberg et al.  1998      9    rct  ...   3.00       1  1.08  0.32
17    Lemelin et al.  2001      9    rct  ...   1.75       1  0.98  0.32
18   Frijling et al.  2002      9   crct  ...   1.00       0  0.26  0.18
19   Frijling et al.  2003      9   crct  ...   1.00       1  0.39  0.18
20   Margolis et al.  2004     10    rct  ...   1.00       1  0.60  0.31
21       Mold et al.  2008     10    rct  ...   4.00       1  0.94  0.53
22       Hogg et al.  2008     12    rct  ...   0.75       1  0.11  0.27

[23 rows x 18 columns]

Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.016 (SE = 0.024)
tau (square root of estimated tau^2 value):      0.127
I^2 (total heterogeneity / total variability):   18.64%
H^2 (total variability / sampling variability):  1.23

Test for Heterogeneity:
Q(df = 22) = 27.552, p-val = 0.191

Model Results:

estimate     se   zval   pval  ci.lb  ci.ub      
   0.555  0.063  8.775  <.001  0.431  0.679  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0000
tau (square root of estimated tau^2 value):      0.0016

Test for Heterogeneity:
LRT(df = 1) = 0.0088, p-val = 0.9252

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.1148  0.1664  0.6896  0.4905  -0.2114  0.4409    

Test for Selection Model Parameters:
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/selmodel.html#examples">the examples of the R help page <code>selmodel</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;selmodel (7 types, alternatives, step functions, fixed delta, prec, control, errors; 4 data sets)&quot;, matched: 97 of 106 recorded R cases and the record lists gaps (see the gap line); for the group &quot;print of selmodel fits&quot;, matched: 10 of 11 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)&quot;, matched: 10 of 11 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>selmodel (7 types, alternatives, step functions, fixed delta, prec, control, errors; 4 data sets)</dd>
<dt>R reference cases</dt><dd>106</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>97 of the 106 R cases matched, 9 did not; 17 of the 106 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 3.8e-07 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>9 case(s) did not match: 9 with numeric difference beyond the tolerance; largest relative gap listed among them 3.0e-02; first ids sel/bcg/negexp/plain, sel/bcg/logistic/plain, sel/bcg/logistic/alternative=two.sided</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>print of selmodel fits</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 11 R cases matched, 1 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match: 1 with printed text differs; first ids selprint/bcg/negexp</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 11 R cases matched, 1 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 4.7e-09 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match: 1 with numeric difference beyond the tolerance; largest relative gap listed among them 1.5e-02; first ids selconfint/bcg-delta1</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_selmodel">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.selmodel(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/selmodel.html"><code>selmodel</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/selmodel.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/selmodel.html"><code>selmodel</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> selmodel() heterogeneity LRT uses a non-converged H0 fit without a warning</p><p class="note-on-r"><strong>Note on R:</strong> selmodel(subset=) means different things for ML and non-ML input</p><p class="note-on-r"><strong>Note on R:</strong> selmodel(type=&quot;stepcon&quot;) LRT refit, estmeansd quirks, L-BFGS-B</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/selmodel.html"><code>selmodel</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/selmodel.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>selmodel</code>, <code>selmodel.rma.uni</code>.</p>
<p>R help page: <a href="topics/selmodel.html"><code>selmodel</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
