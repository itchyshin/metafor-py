```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `selmodel`

```{raw} html
<p class="rd-title sig-summary">Selection Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.selmodel(</span><span class="sig-l">    x, type=None, alternative=&quot;greater&quot;, prec=None, subset=None, delta=None,</span><span class="sig-l">    steps=None, decreasing=False, verbose=False, digits=None, control=None,</span><span class="sig-l">    **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/_selmodel.py#L881-L891">Source on GitHub</a></p></div>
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
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (1017 lines, click to show)</summary><pre class="out">              author  year  score design  ...  hours  tailor   smd    se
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
   0.555  0.063  8.775  &lt;.001  0.431  0.679  *** 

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
LRT(df = 2) = 7.8469, p-val = 0.0198

Selection Model Results:

         estimate      se     zval    pval   ci.lb   ci.ub    
delta.1    0.4731  0.2352  -2.2397  0.0251  0.0120  0.9342  * 
delta.2    4.4614  2.1843   1.5847  0.1130  0.1803  8.7424    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0000
tau (square root of estimated tau^2 value):      0.0017

Test for Heterogeneity:
LRT(df = 1) = 0.0000, p-val = 1.0000

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.2478  0.1349  1.8368  0.0662  -0.0166  0.5123  . 

Test for Selection Model Parameters:
LRT(df = 2) = 7.1723, p-val = 0.0277

Selection Model Results (k_subset = 20):

         estimate      se     zval    pval   ci.lb   ci.ub    
delta.1    0.6299  0.2266  -1.6334  0.1024  0.1858  1.0740    
delta.2    4.7259  2.5148   1.4816  0.1384  0.0000  9.6547    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0574 (SE = 0.1278)
tau (square root of estimated tau^2 value):      0.2395

Test for Heterogeneity:
LRT(df = 1) = 0.8804, p-val = 0.3481

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.1884  0.5050  0.3731  0.7091  -0.8014  1.1781    

Test for Selection Model Parameters:
LRT(df = 2) = 9.5406, p-val = 0.0085

Selection Model Results:

         estimate      se     zval    pval   ci.lb   ci.ub    
delta.1    0.0000  0.5331  -1.8758  0.0607  0.0000  1.0448  . 
delta.2    1.7412  2.1753   0.3408  0.7333  0.0000  6.0047    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.016 (SE = 0.024)
tau (square root of estimated tau^2 value):             0.128
I^2 (residual heterogeneity / unaccounted variability): 18.26%
H^2 (unaccounted variability / sampling variability):   1.22
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 21) = 27.503, p-val = 0.155

Test of Moderators (coefficient 2):
QM(df = 1) = 0.069, p-val = 0.792

Model Results:

         estimate     se    zval   pval   ci.lb  ci.ub      
intrcpt     0.573  0.093   6.192  &lt;.001   0.392  0.754  *** 
blind      -0.033  0.127  -0.263  0.792  -0.282  0.215      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred    se ci.lb ci.ub pi.lb pi.ub 
1 0.573 0.093 0.392 0.754 0.264 0.882 
2 0.540 0.087 0.370 0.710 0.237 0.842 


Mixed-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity): 0.0000
tau (square root of estimated tau^2 value):         0.0014

Test for Residual Heterogeneity:
LRT(df = 1) = 0.0000, p-val = 1.0000

Test of Moderators (coefficient 2):
QM(df = 1) = 1.2007, p-val = 0.2732

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt    0.1343  0.1707   0.7866  0.4315  -0.2003  0.4689    
blind     -0.1364  0.1244  -1.0958  0.2732  -0.3803  0.1075    

Test for Selection Model Parameters:
LRT(df = 2) = 9.0443, p-val = 0.0109

Selection Model Results:

         estimate      se     zval    pval   ci.lb   ci.ub    
delta.1    0.4201  0.2391  -2.4251  0.0153  0.0000  0.8888  * 
delta.2    5.0960  2.4109   1.6990  0.0893  0.3707  9.8212  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


     pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
1  0.1343 0.1707 -0.2003 0.4689 -0.2003 0.4689 
2 -0.0021 0.1991 -0.3922 0.3881 -0.3922 0.3881 

               study  ai  n1i  ci  n2i
0   Banhladesh 1995a   4   19   5   19
1   Banhladesh 1996a   0   18   0   18
2        CHOICE 2001  34  341  50  334
3      Colombia 2000   7   71  16   69
4        Egypt 1886a   6   45   5   44
5        Egypt 1996b   1   94   8   96
6        India 1984a   0   22   0   22
7        India 2000b  11   88  12   82
8       Mexico 1990a   2   82   7   84
9        Panama 1982   0   33   0   30
10          USA 1982   0   15   1   20
11          WHO 1995  33  221  43  218

Equal-Effects Model (k = 12)

I^2 (total heterogeneity / total variability):  0.00%
H^2 (total variability / sampling variability): 0.82

Test for Heterogeneity: 
Q(df = 8) = 6.53, p-val = 0.59

Model Results (log scale):

estimate    se   zval  pval  ci.lb  ci.ub 
   -0.49  0.14  -3.51  &lt;.01  -0.77  -0.22 

Model Results (OR scale):

estimate  ci.lb  ci.ub 
    0.61   0.46   0.80 

Cochran-Mantel-Haenszel Test:    CMH = 12.00, df = 1, p-val &lt; 0.01
Tarone&#x27;s Test for Heterogeneity: X^2 =  7.58, df = 8, p-val = 0.48


              study ai n1i ci n2i      yi     vi 
1  Banhladesh 1995a  4  19  5  19 -0.2921 0.5881 
2  Banhladesh 1996a  0  18  0  18      NA     NA 
3       CHOICE 2001 34 341 50 334 -0.4635 0.0562 
4     Colombia 2000  7  71 16  69 -1.0153 0.2399 
5       Egypt 1886a  6  45  5  44  0.1823 0.4179 
6       Egypt 1996b  1  94  8  96 -2.1347 1.1471 
7       India 1984a  0  22  0  22      NA     NA 
8       India 2000b 11  88 12  82 -0.1823 0.2015 
9      Mexico 1990a  2  82  7  84 -1.2910 0.6683 
10      Panama 1982  0  33  0  30      NA     NA 
11         USA 1982  0  15  1  20 -0.8690 2.7825 
12         WHO 1995 33 221 43 218 -0.3363 0.0646 


   pred  ci.lb  ci.ub 
 0.6298 0.4763 0.8328 

Half-normal            delta = 3.16  se = 2.99
Negative-exponential   delta = 2.66  se = 2.35
Logistic               delta = 3.34  se = 2.39
Power                  delta = 1.46  se = 1.39

   pred  ci.lb  ci.ub 
 0.6298 0.4763 0.8328 


   pred  ci.lb  ci.ub 
 0.7134 0.4878 1.0434 


   pred  ci.lb  ci.ub 
 0.7573 0.4793 1.1965 


   pred  ci.lb  ci.ub 
 0.7415 0.4856 1.1324 


   pred  ci.lb  ci.ub 
 0.7382 0.4878 1.1169 

Half-normal            delta = 3.51  se = 3.39
Negative-exponential   delta = 2.28  se = 2.13
Logistic               delta = 3.02  se = 2.32
Power                  delta = 1.44  se = 1.38

   pred  ci.lb  ci.ub 
 0.6298 0.4763 0.8328 


   pred  ci.lb  ci.ub 
 0.6847 0.4949 0.9473 


   pred  ci.lb  ci.ub 
 0.6871 0.4950 0.9537 


   pred  ci.lb  ci.ub 
 0.6798 0.4960 0.9316 


   pred  ci.lb  ci.ub 
 0.6907 0.4965 0.9610 

    study        author  year    country  ...  or.lb  or.ub        yi        vi
0       1     Garfinkel  1981        USA  ...   0.90   1.54  0.165514  0.018777
1       2      Hirayama  1984      Japan  ...   1.02   2.08  0.371564  0.033044
2       3        Butler  1988        USA  ...   0.48   8.56  0.703098  0.540196
3       4      Cardenas  1997        USA  ...   0.80   1.60  0.182322  0.031268
4       5          Chan  1982  Hong Kong  ...   0.43   1.30 -0.287682  0.079656
5       6        Correa  1983        USA  ...   0.81   5.25  0.727549  0.227321
6       7  Trichopolous  1983     Greece  ...   1.19   3.83  0.756122  0.088922
7       8       Buffler  1984        USA  ...   0.34   1.90 -0.223144  0.192680
8       9         Kabat  1984        USA  ...   0.25   2.45 -0.235722  0.339016
9      10           Lam  1985  Hong Kong  ...   1.09   3.72  0.698135  0.098066
10     11     Garfinkel  1985        USA  ...   0.81   1.87  0.207014  0.045556
11     12            Wu  1985        USA  ...   0.50   3.30  0.182322  0.231750
12     13         Akiba  1986      Japan  ...   0.87   2.63  0.418710  0.079643
13     14           Lee  1986         UK  ...   0.41   2.55  0.029559  0.217395
14     15           Koo  1987  Hong Kong  ...   0.90   2.67  0.438255  0.076958
15     16     Pershagen  1987     Sweden  ...   0.61   1.74  0.029559  0.071502
16     17        Humble  1987        USA  ...   0.81   6.75  0.850151  0.292566
17     18           Lam  1987  Hong Kong  ...   1.16   2.35  0.500775  0.032438
18     19           Gao  1987      China  ...   0.82   1.73  0.173953  0.036273
19     20      Brownson  1987        USA  ...   0.39   5.96  0.418710  0.483851
20     21          Geng  1988      China  ...   1.08   4.29  0.770108  0.123816
21     22       Shimizu  1988      Japan  ...   0.64   1.82  0.076961  0.071085
22     23         Inoue  1988      Japan  ...   0.74   8.78  0.936093  0.398195
23     24     Kalandidi  1990     Greece  ...   0.90   2.91  0.482426  0.089623
24     25         Sobue  1990      Japan  ...   0.74   1.52  0.058269  0.033720
25     26   Wu-Williams  1990      China  ...   0.62   1.02 -0.235722  0.016129
26     27           Liu  1991      China  ...   0.32   1.69 -0.301105  0.180233
27     28        Jockel  1991    Germany  ...   0.75   6.82  0.819780  0.317148
28     29      Brownson  1992        USA  ...   0.78   1.21 -0.030459  0.012547
29     30     Stockwell  1992        USA  ...   0.80   3.00  0.470004  0.113696
30     31            Du  1993      China  ...   0.66   2.13  0.173953  0.089337
31     32           Liu  1993      China  ...   0.73   3.78  0.506818  0.175986
32     33       Fontham  1994        USA  ...   1.04   1.54  0.231112  0.010029
33     34         Kabat  1995        USA  ...   0.62   1.96  0.095310  0.086214
34     35       Zaridze  1995     Russia  ...   1.12   2.45  0.506818  0.039875
35     36           Sun  1996      China  ...   0.80   1.69  0.148420  0.036400
36     37          Wang  1996      China  ...   0.67   1.84  0.104360  0.066420

[37 rows x 11 columns]

Random-Effects Model (k = 37; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0204 (SE = 0.0165)
tau (square root of estimated tau^2 value):      0.1427
I^2 (total heterogeneity / total variability):   27.62%
H^2 (total variability / sampling variability):  1.38

Test for Heterogeneity:
Q(df = 36) = 47.4979, p-val = 0.0952

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2171  0.0486  4.4712  &lt;.0001  0.1219  0.3123  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 37; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0096 (SE = 0.0128)
tau (square root of estimated tau^2 value):      0.0981

Test for Heterogeneity:
LRT(df = 1) = 1.1374, p-val = 0.2862

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.0020  0.0889  0.0225  0.9821  -0.1723  0.1763    

Test for Selection Model Parameters:
LRT(df = 3) = 6.4020, p-val = 0.0936

Selection Model Results:

                     k  estimate      se      zval    pval   ci.lb   ci.ub      
0     &lt; p &lt;= 0.025   7    1.0000     ---       ---     ---     ---     ---      
0.025 &lt; p &lt;= 0.1     8    0.4946  0.3152   -1.6032  0.1089  0.0000  1.1125      
0.1   &lt; p &lt;= 0.5    16    0.2136  0.1687   -4.6612  &lt;.0001  0.0000  0.5443  *** 
0.5   &lt; p &lt;= 1       6    0.0618  0.0689  -13.6171  &lt;.0001  0.0000  0.1969  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 37; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0268 (SE = 0.0206)
tau (square root of estimated tau^2 value):      0.1636

Test for Heterogeneity:
LRT(df = 1) = 4.8734, p-val = 0.0273

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.1427  0.0741  1.9267  0.0540  -0.0025  0.2879  . 

Test for Selection Model Parameters:
LRT(df = 1) = 3.0545, p-val = 0.0805

Selection Model Results:

estimate      se     zval    pval   ci.lb   ci.ub     
  0.3818  0.2236  -2.7652  0.0057  0.0000  0.8200  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

{&#x27;Short_Title&#x27;: array([&#x27;Roberts et al., 2010 - Exp 2&#x27;,
       &#x27;Gilston &amp; Privitera, 2016 - Exp 1 - Healthy&#x27;,
       &#x27;Roberts et al., 2010 - Exp 1&#x27;, &#x27;Roberts et al., 2010 - Exp 3&#x27;,
       &#x27;Young, 2015 - Exp 1 - More Attractive&#x27;,
       &#x27;Young, 2015 - Exp 2 - More Attractive&#x27;,
       &#x27;Pazda et al., 2017 - Exp 1&#x27;, &#x27;Pazda et al., 2017 - Exp 2&#x27;,
       &#x27;Seibt &amp; Klement, 2015 - Exp 1&#x27;, &#x27;Costello et al., 2017 - Exp 1&#x27;,
       &quot;O&#x27;Mara et al., 2016 - Exp 2 - Long Shirt&quot;, &#x27;Lin, 2014 - Exp 1&#x27;,
       &quot;O&#x27;Mara et al., 2016 - Exp 2 - Tank Top&quot;, &#x27;Seibt, 2015 - Exp 1&#x27;,
       &#x27;Pazda et al., 2012 - Exp 2&#x27;, &#x27;Gueguen, 2012 - Exp 1&#x27;,
       &quot;O&#x27;Mara et al., 2016 - Exp 1 - Long Shirt&quot;,
       &quot;O&#x27;Mara et al., 2016 - Exp 1 - Tank Top&quot;,
       &#x27;Pazda et al., 2014 - Exp 1&#x27;, &#x27;Sullivan et al., 2016 - Exp 1&#x27;,
       &#x27;Lehmann &amp; Calin-Jageman, 2015 - Class Exp&#x27;,
       &#x27;Elliot &amp; Niesta, 2008 - Exp 4&#x27;, &#x27;Elliot &amp; Niesta, 2008 - Exp 3&#x27;,
       &#x27;Elliot &amp; Niesta, 2008 - Exp 5&#x27;, &#x27;Elliot &amp; Niesta, 2008 - Exp 2&#x27;,
       &#x27;Schwarz &amp; Singer, 2013 - Exp 1 - Adults Rate Young&#x27;,
       &#x27;Williams &amp; Neelon, 2013 - Exp 1 - All&#x27;,
       &#x27;Sullivan et al., 2016 - Exp 2&#x27;,
       &#x27;Purdy, 2009 - Exp 1 - High Arousal&#x27;,
       &#x27;Elliot &amp; Niesta, 2008 - Exp 1&#x27;, &#x27;Bigelow et al., 2013 - Exp 1&#x27;,
       &#x27;Purdy, 2009 - Exp 1 - Low Arousal&#x27;,
       &#x27;Stefan &amp; Gueguen, 2013 - Exp 1&#x27;,
       &#x27;Lehmann &amp; Calin-Jageman, 2017 - Exp 2&#x27;,
       &#x27;Peperkoorn et al., 2016 - Exp 1 - Short Term&#x27;,
       &#x27;Peperkoorn et al., 2016 - Exp 2 - Short Term&#x27;,
       &#x27;Schwarz &amp; Singer, 2013 - Exp 1 - UGrads Rate Young&#x27;,
       &#x27;Kirsch, 2015 - Exp 1 - Heterosexual&#x27;, &#x27;Kirsch, 2015 - Exp 2&#x27;,
       &#x27;Lehmann &amp; Calin-Jageman, 2017 - Exp 1&#x27;,
       &#x27;Williams &amp; Neelon, 2013 - Exp 2 - Positive and Neutral&#x27;,
       &quot;O&#x27;Mara et al., 2016 - Exp 3 - Tank Top&quot;,
       &quot;O&#x27;Mara et al., 2016 - Exp 3 - Long Shirt&quot;,
       &#x27;Elliot et al., 2013 - Exp 1&#x27;,
       &#x27;Wen et al., 2014 - Exp 1 - Feminine Females&#x27;], dtype=object), &#x27;Full_Citation&#x27;: array([&#x27;Roberts, S. C., Owen, R. C., &amp; Havlicek, J. (2010). Distinguishing between Perceiver and Wearer Effects in Clothing Color-Associated Attributions. Evolutionary Psychology, 8(3), 350-364. http://doi.org/10.1177/147470491000800304&#x27;,
       &quot;Gilston, A., &amp; Privitera, G. J. (2015). A &#x27;Healthy&#x27; Color: Information About Healthy Eating Attenuates the &#x27;Red Effect.&#x27; Global Journal of Health Science, 8(1), 56-61. https://doi.org/10.5539/gjhs.v8n1p56&quot;,
       &#x27;Roberts, S. C., Owen, R. C., &amp; Havlicek, J. (2010). Distinguishing between Perceiver and Wearer Effects in Clothing Color-Associated Attributions. Evolutionary Psychology, 8(3), 350-364. http://doi.org/10.1177/147470491000800304&#x27;,
       &#x27;Roberts, S. C., Owen, R. C., &amp; Havlicek, J. (2010). Distinguishing between Perceiver and Wearer Effects in Clothing Color-Associated Attributions. Evolutionary Psychology, 8(3), 350-364. http://doi.org/10.1177/147470491000800304&#x27;,
       &#x27;Young, S. G. (2015). The effect of red on male perceptions of female attractiveness: Moderation by baseline attractiveness of female faces. European Journal of Social Psychology, 45(2), 146-151. http://doi.org/10.1002/ejsp.2098&#x27;,
       &#x27;Young, S. G. (2015). The effect of red on male perceptions of female attractiveness: Moderation by baseline attractiveness of female faces. European Journal of Social Psychology, 45(2), 146-151. http://doi.org/10.1002/ejsp.2098&#x27;,
       &#x27;Pazda, A., Thorstenson &amp; Elliot, A. (2017).  Unpublished data.&#x27;,
       &#x27;Pazda, A., Thorstenson &amp; Elliot, A. (2017).  Unpublished data.&#x27;,
       &#x27;Seibt, T., &amp; Klement, V. (2015). The Impact of the Colour Red on Attractiveness Perception. In 4th Advanced Research in Scientific Areas (pp. 20-24). http://doi.org/10.18638/arsa.2015.4.1.799&#x27;,
       &#x27;Costello J., Groeneboom L. &amp; Pollet T. (2017).  Romantic red: Do red products enhance the attractiveness of the consumer?  Unpublished masters degree manuscript, University of Leiden&#x27;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &#x27;Lin, H. (2014). Red-colored products enhance the attractiveness of women. Displays, 35(4), 202-205. http://doi.org/10.1016/j.displa.2014.05.009&#x27;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &#x27;Seibt, T. (2015). Romantic Red Effect in the Attractiveness Perception. In Hassacc (pp. 31-34). http://doi.org/10.18638/hassacc.2015.3.1.186&#x27;,
       &#x27;Pazda, A. D., Elliot, A. J., &amp; Greitemeyer, T. (2012). Sexy red: Perceived sexual receptivity mediates the red-attraction relation in men viewing woman. Journal of Experimental Social Psychology, 48(3), 787-790. http://doi.org/10.1016/j.jesp.2011.12.009&#x27;,
       &#x27;Gueguen, N. (2012). Color and Women Attractiveness: When Red Clothed Women Are Perceived to Have More Intense Sexual Intent. The Journal of Social Psychology, 152(3), 261-265. http://doi.org/10.1080/00224545.2011.605398&#x27;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &#x27;Pazda, A. D., Elliot, A. J., &amp; Greitemeyer, T. (2014). Perceived sexual receptivity and fashionableness: Separate paths linking red and black to perceived attractiveness. Color Research &amp; Application, 39(2), 208-212. http://doi.org/10.1002/col.21804&#x27;,
       &#x27;Sullivan, J., Amaral Lavoie, E., Bays, R. B., Fontana, S., Goodkind, R., Johnson, R., ... Lavoie, M. (2016, April 4). Replication of Elliot et al., 2010: Red, Rank, and Romance. Retrieved from osf.io/pm7fx &#x27;,
       &#x27;Lehmann &amp; Calin-Jageman (2017)  Is red really romantic? Direct replications suggest little to no effect of the color red on perceived attractiveness for men and women.  Social Psychology.&#x27;,
       &quot;Elliot, A. J., &amp; Niesta, D. (2008). Romantic red: red enhances men&#x27;s attraction to women. Journal of Personality and Social Psychology, 95(5), 1150-1164. http://doi.org/10.1037/0022-3514.95.5.1150&quot;,
       &quot;Elliot, A. J., &amp; Niesta, D. (2008). Romantic red: red enhances men&#x27;s attraction to women. Journal of Personality and Social Psychology, 95(5), 1150-1164. http://doi.org/10.1037/0022-3514.95.5.1150&quot;,
       &quot;Elliot, A. J., &amp; Niesta, D. (2008). Romantic red: red enhances men&#x27;s attraction to women. Journal of Personality and Social Psychology, 95(5), 1150-1164. http://doi.org/10.1037/0022-3514.95.5.1150&quot;,
       &quot;Elliot, A. J., &amp; Niesta, D. (2008). Romantic red: red enhances men&#x27;s attraction to women. Journal of Personality and Social Psychology, 95(5), 1150-1164. http://doi.org/10.1037/0022-3514.95.5.1150&quot;,
       &quot;Schwarz, S., &amp; Singer, M. (2013). Romantic red revisited: Red enhances men&#x27;s attraction to young, but not menopausal women. Journal of Experimental Social Psychology, 49(1), 161-164. http://doi.org/10.1016/j.jesp.2012.08.004&quot;,
       &#x27;Williams, C. L. &amp; Neelon, M. (2013).  Conditional beauty: The impact of emotionally linked images on the red effect in sexual attraction.  Psi Chi Journal of Psychological Research, 18(1), 10-19.&#x27;,
       &#x27;Sullivan, J., Amaral Lavoie, E., Bays, R. B., Fontana, S., Goodkind, R., Johnson, R., ... Lavoie, M. (2016, April 4). Replication of Elliot et al., 2010: Red, Rank, and Romance. Retrieved from osf.io/pm7fx &#x27;,
       &#x27;Purdy, M. A. (2009). The influence of the amygdala and color on judgments of attractiveness. UNC Asheville Journal, Undergraduate Research Program, Asheville, NC&#x27;,
       &quot;Elliot, A. J., &amp; Niesta, D. (2008). Romantic red: red enhances men&#x27;s attraction to women. Journal of Personality and Social Psychology, 95(5), 1150-1164. http://doi.org/10.1037/0022-3514.95.5.1150&quot;,
       &#x27;Bigelow, M.G., Taylor, G. &amp; Underwood, M. (2013). Context-moderated effect of color on physiological and self-report measures of emotional response. UNC Asheville Journal, Undergraduate Research Program, Asheville, NC&#x27;,
       &#x27;Purdy, M. A. (2009). The influence of the amygdala and color on judgments of attractiveness. UNC Asheville Journal, Undergraduate Research Program, Asheville, NC&#x27;,
       &#x27;Stefan J. &amp; Gueguen, N. (2013). Unpublished data.&#x27;,
       &#x27;Lehmann &amp; Calin-Jageman (2017)  Is red really romantic? Direct replications suggest little to no effect of the color red on perceived attractiveness for men and women.  Social Psychology.&#x27;,
       &#x27;Peperkoorn, L. S., Roberts, S. C., &amp; Pollet, T. V. (2016). Revisiting the Red Effect on Attractiveness and Sexual Receptivity: No Effect of the Color Red on Human Mate Preferences. Evolutionary Psychology, 14(4). http://doi.org/10.1177/1474704916673841&#x27;,
       &#x27;Peperkoorn, L. S., Roberts, S. C., &amp; Pollet, T. V. (2016). Revisiting the Red Effect on Attractiveness and Sexual Receptivity: No Effect of the Color Red on Human Mate Preferences. Evolutionary Psychology, 14(4). http://doi.org/10.1177/1474704916673841&#x27;,
       &quot;Schwarz, S., &amp; Singer, M. (2013). Romantic red revisited: Red enhances men&#x27;s attraction to young, but not menopausal women. Journal of Experimental Social Psychology, 49(1), 161-164. http://doi.org/10.1016/j.jesp.2012.08.004&quot;,
       &#x27;Kirsch, F. (2015). Wahrgenommene Attraktivitaet und sexuelle Orientierung: Die Wirkung von Rot und Farbpraeferenzen (Perceived attractiveness and sexual orientation: The effects of red and color preferences). Wiesbaden: Springer. doi: 10.1007/978-3-658-08405-9&#x27;,
       &#x27;Kirsch, F. (2015). Wahrgenommene Attraktivitaet und sexuelle Orientierung: Die Wirkung von Rot und Farbpraeferenzen (Perceived attractiveness and sexual orientation: The effects of red and color preferences). Wiesbaden: Springer. doi: 10.1007/978-3-658-08405-9&#x27;,
       &#x27;Lehmann &amp; Calin-Jageman (2017)  Is red really romantic? Direct replications suggest little to no effect of the color red on perceived attractiveness for men and women.  Social Psychology.&#x27;,
       &#x27;Williams, C. L. &amp; Neelon, M. (2013).  Conditional beauty: The impact of emotionally linked images on the red effect in sexual attraction.  Psi Chi Journal of Psychological Research, 18(1), 10-19.&#x27;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &quot;O&#x27;Mara, E. M., Kershaw, C., Receveur, A., Hunt, C., Askar, S., Ballas, T., Farmer, C., O&#x27;Koon, B., Stitzel, C., Vavro, C., &amp; Wilhoit, S. (2016), unpublished data. &quot;,
       &quot;Elliot, A. J., Tracy, J. L., Pazda, A. D., &amp; Beall, A. T. (2013). Red enhances women&#x27;s attractiveness to men: First evidence suggesting universality. Journal of Experimental Social Psychology, 49(1), 165-168. http://doi.org/10.1016/j.jesp.2012.07.017&quot;,
       &#x27;Wen, F., Zuo, B., Wu, Y., Sun, S., &amp; Liu, K. (2014). Red is Romantic, but Only for Feminine Females: Sexual Dimorphism Moderates Red Effect on Sexual Attraction. Evolutionary Psychology, 12(4), 719-735. http://doi.org/10.1177/147470491401200404&#x27;],
      dtype=object), &#x27;Year&#x27;: array([2010.1, 2016. , 2010.1, 2010.1, 2015. , 2015. , 2017. , 2017. ,
       2015. , 2017. , 2015. , 2014. , 2015. , 2015. , 2012. , 2012. ,
       2015. , 2015. , 2014. , 2015. , 2015. , 2008. , 2008. , 2008. ,
       2008. , 2013. , 2013. , 2016. , 2009. , 2008. , 2013. , 2009. ,
       2013. , 2017. , 2016. , 2016. , 2013. , 2015. , 2015. , 2017. ,
       2013. , 2016. , 2016. , 2013. , 2014. ]), &#x27;PRPublication&#x27;: array([&#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;,
       &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;], dtype=object), &#x27;Source_Type&#x27;: array([&#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;,
       &#x27;Unpublished/Online&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Conference Proceedings&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Unpublished/Online&#x27;, &#x27;Journal&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Conference Proceedings&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;,
       &#x27;Unpublished/Online&#x27;, &#x27;Unpublished/Online&#x27;, &#x27;Journal&#x27;,
       &#x27;Unpublished/Online&#x27;, &#x27;Unpublished/Online&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;,
       &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Monograph&#x27;,
       &#x27;Monograph&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;, &#x27;Unpublished/Online&#x27;,
       &#x27;Unpublished/Online&#x27;, &#x27;Journal&#x27;, &#x27;Journal&#x27;], dtype=object), &#x27;Preregistered&#x27;: array([&#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;,
       &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;, &#x27;Not Pre-Registered&#x27;],
      dtype=object), &#x27;Moderator_Group&#x27;: array([&#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;], dtype=object), &#x27;Context&#x27;: array([&#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;,
       &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;, &#x27;Romantic&#x27;],
      dtype=object), &#x27;Gender&#x27;: array([&#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;,
       &#x27;Males&#x27;, &#x27;Males&#x27;, &#x27;Males&#x27;], dtype=object), &#x27;Color_Contrast&#x27;: array([&#x27;Blue/Green/White&#x27;, &#x27;White&#x27;, &#x27;Blue/Green/White&#x27;, &#x27;White&#x27;, &#x27;Gray&#x27;,
       &#x27;Blue/Gray&#x27;, &#x27;Green&#x27;, &#x27;Green&#x27;, &#x27;Green&#x27;, &#x27;Blue&#x27;, &#x27;Blue&#x27;, &#x27;Blue&#x27;,
       &#x27;Blue&#x27;, &#x27;Green&#x27;, &#x27;Green&#x27;, &#x27;Blue/Green/White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;Gray&#x27;, &#x27;White&#x27;, &#x27;Green&#x27;, &#x27;Gray&#x27;, &#x27;Blue&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;Blue&#x27;, &#x27;Gray&#x27;, &#x27;Gray&#x27;, &#x27;White&#x27;, &#x27;Blue&#x27;, &#x27;Gray&#x27;, &#x27;White&#x27;,
       &#x27;Gray&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;Blue&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Blue&#x27;, &#x27;Blue/White&#x27;], dtype=object), &#x27;Color_Form&#x27;: array([&#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;,
       &#x27;Background&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;, &#x27;Item&#x27;,
       &#x27;Clothing&#x27;, &#x27;Item&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;, &#x27;Clothing&#x27;,
       &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;,
       &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;,
       &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Background&#x27;,
       &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;,
       &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;,
       &#x27;Background&#x27;, &#x27;Background&#x27;, &#x27;Clothing&#x27;, &#x27;Clothing&#x27;, &#x27;Background&#x27;,
       &#x27;Clothing&#x27;], dtype=object), &#x27;Photo_Type&#x27;: array([&#x27;Bust&#x27;, &#x27;Head Shot&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Head Shot&#x27;, &#x27;Head Shot&#x27;,
       &#x27;Full Body&#x27;, &#x27;Full Body&#x27;, nan, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, nan,
       &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Full Body&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;,
       &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;,
       &#x27;Bust&#x27;, &#x27;Head Shot&#x27;, &#x27;Bust&#x27;, &#x27;Full Body&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;,
       &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;, &#x27;Bust&#x27;,
       &#x27;Head Shot&#x27;, &#x27;Bust&#x27;], dtype=object), &#x27;Photo_Similarity&#x27;: array([&#x27;Different between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Different between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Different between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Different between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Different between conditions&#x27;, &#x27;Different between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;, &#x27;Different between conditions&#x27;,
       &#x27;Different between conditions&#x27;, &#x27;Same between conditions&#x27;,
       &#x27;Same between conditions&#x27;], dtype=object), &#x27;DV_Type&#x27;: array([&#x27;Single item rating of attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Single item rating of attractiveness&#x27;,
       &#x27;Single item rating of attractiveness&#x27;, &#x27;Single item&#x27;,
       &#x27;Single item&#x27;, &#x27;Single Item&#x27;, &#x27;Single Item&#x27;,
       &#x27;Perceived Attractiveness, subscale of Haselton und Gangestad (2006)&#x27;,
       &#x27;Single item perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Single item perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived Attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Single item&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Single item&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;, &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness&#x27;,
       &#x27;Perceived attractiveness, extracted factor&#x27;], dtype=object), &#x27;DV_Items&#x27;: array([ 1.,  1.,  1.,  1.,  1.,  1.,  1.,  1., nan,  1.,  2.,  1.,  2.,
       nan,  2.,  1.,  2.,  2.,  2.,  3.,  2.,  2.,  2.,  2.,  2.,  1.,
        2.,  3.,  3.,  2.,  1.,  3.,  1.,  2.,  2.,  2.,  1.,  2.,  2.,
        2.,  2.,  2.,  2.,  3.,  3.]), &#x27;DV_Scale&#x27;: array([&#x27;1-10&#x27;, &#x27;1-7&#x27;, &#x27;1-10&#x27;, &#x27;1-10&#x27;, &#x27;1-7&#x27;, &#x27;1-7&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;,
       &#x27;1-5&#x27;, &#x27;1-9&#x27;, &#x27;1-5&#x27;, &#x27;1-9&#x27;, &#x27;1-5&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;,
       &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;,
       &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-100&#x27;, &#x27;1-9&#x27;, &#x27;1-11&#x27;, &#x27;1-11&#x27;,
       &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-9&#x27;, &#x27;1-5&#x27;, &#x27;1-7&#x27;],
      dtype=object), &#x27;DV_ScaleBottom&#x27;: array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
       1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1,
       1]), &#x27;DV_ScaleTop&#x27;: array([ 10,   7,  10,  10,   7,   7,   9,   9,   9,   5,   9,   5,   9,
         5,   9,   9,   9,   9,   9,   9,   9,   9,   9,   9,   9,   9,
         9,   9,   9,   9,   9,   9, 100,   9,  22,  22,   9,   9,   9,
         9,   9,   9,   9,   5,   7]), &#x27;Location&#x27;: array([&#x27;England&#x27;, &#x27;USA&#x27;, &#x27;England&#x27;, &#x27;England&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;,
       &#x27;Germany&#x27;, &#x27;Netherlands&#x27;, &#x27;USA&#x27;, &#x27;Taiwan&#x27;, &#x27;USA&#x27;, &#x27;Germany&#x27;,
       &#x27;Austria&#x27;, &#x27;France&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;Not specified&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;,
       &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;Germany&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;,
       &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;France&#x27;, &#x27;USA&#x27;, &#x27;Netherlands&#x27;, &#x27;USA&#x27;, &#x27;Germany&#x27;,
       &#x27;Germany&#x27;, &#x27;Germany&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;USA&#x27;, &#x27;Burkina Faso&#x27;,
       &#x27;China&#x27;], dtype=object), &#x27;Continent&#x27;: array([&#x27;Europe&#x27;, &#x27;North America&#x27;, &#x27;Europe&#x27;, &#x27;Europe&#x27;, &#x27;North America&#x27;,
       &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;Europe&#x27;,
       &#x27;Europe&#x27;, &#x27;North America&#x27;, &#x27;Asia&#x27;, &#x27;North America&#x27;, &#x27;Europe&#x27;,
       &#x27;Europe&#x27;, &#x27;Europe&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;Unknown&#x27;,
       &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;,
       &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;Europe&#x27;, &#x27;North America&#x27;,
       &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;,
       &#x27;North America&#x27;, &#x27;Europe&#x27;, &#x27;North America&#x27;, &#x27;Europe&#x27;,
       &#x27;North America&#x27;, &#x27;Europe&#x27;, &#x27;Europe&#x27;, &#x27;Europe&#x27;, &#x27;North America&#x27;,
       &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;North America&#x27;, &#x27;Africa&#x27;,
       &#x27;Asia&#x27;], dtype=object), &#x27;Participants&#x27;: array([&#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;,
       &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Online&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;,
       &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;,
       &#x27;Students&#x27;, &#x27;Online&#x27;, &#x27;Online&#x27;, &#x27;Online&#x27;, &#x27;Students&#x27;, &#x27;Online&#x27;,
       &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Adults&#x27;,
       &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;,
       &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Online&#x27;, &#x27;Students&#x27;, &#x27;Online&#x27;, &#x27;Students&#x27;,
       &#x27;Online&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;, &#x27;Students&#x27;,
       &#x27;Students&#x27;, &#x27;Adults&#x27;, &#x27;Students&#x27;], dtype=object), &#x27;Participant_Notes&#x27;: array([&#x27;Undergrads&#x27;, &#x27;Undergrad&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, &#x27;Lab study&#x27;, &#x27;Mturk&#x27;,
       &#x27;Undergrads and Grads&#x27;, &#x27;Undergrad&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads and Grads&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Mturk&#x27;, &#x27;Mturk&#x27;, &#x27;Mturk&#x27;, &#x27;Undergrads&#x27;, &#x27;Mturk&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, nan, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads and Grads&#x27;, &#x27;Mturk&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Mturk&#x27;, &#x27;Undergrads&#x27;, nan, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;,
       &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, &#x27;Undergrads&#x27;, nan, &#x27;Undergrads&#x27;],
      dtype=object), &#x27;Design&#x27;: array([&#x27;Within Subjects&#x27;, &#x27;Within Subjects&#x27;, &#x27;Within Subjects&#x27;,
       &#x27;Within Subjects&#x27;, &#x27;Within Subjects&#x27;, &#x27;Within Subjects&#x27;,
       &#x27;Within Subjects&#x27;, &#x27;Within Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;,
       &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;, &#x27;Between Subjects&#x27;],
      dtype=object), &#x27;Eth_Majority&#x27;: array([&#x27;White&#x27;, nan, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Mixed&#x27;, &#x27;Mixed&#x27;, nan, &#x27;White&#x27;,
       nan, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Asian&#x27;, &#x27;White&#x27;, nan, &#x27;White&#x27;, nan,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;White&#x27;, nan, &#x27;White&#x27;, &#x27;White&#x27;, nan, &#x27;White&#x27;, nan, nan,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, nan, nan, nan, &#x27;Mixed&#x27;,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Black&#x27;, &#x27;Asian&#x27;], dtype=object), &#x27;Eth_Majority_Detail&#x27;: array([&#x27;Noted in manuscript all caucasian&#x27;, nan,
       &#x27;Noted in manuscript all caucasian&#x27;,
       &#x27;Noted in manuscript all caucasian&#x27;, &#x27;Mixed&#x27;, &#x27;Mixed&#x27;, nan, nan,
       nan, &#x27;White&#x27;, &#x27;White&#x27;, nan, &#x27;White&#x27;, nan, &#x27;White&#x27;, nan, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;White (170 white, 142 Asian)&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, nan, &#x27;White (noted by authors)&#x27;,
       &#x27;White&#x27;, nan, &#x27;White&#x27;, nan, nan, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, nan, nan, nan, &#x27;Mixed&#x27;, &#x27;White (noted by authors)&#x27;,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Black&#x27;, &#x27;Asian&#x27;], dtype=object), &#x27;Eth_Stim&#x27;: array([&#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, nan, &#x27;Asian&#x27;, &#x27;White&#x27;, &#x27;Asian&#x27;, &#x27;White&#x27;, nan, &#x27;White&#x27;,
       nan, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, nan,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, nan,
       &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;White&#x27;, &#x27;Black&#x27;, &#x27;Asian&#x27;], dtype=object), &#x27;Eth_Match&#x27;: array([&#x27;Matched&#x27;, nan, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Mis-match&#x27;, &#x27;Mis-match&#x27;,
       nan, &#x27;Matched&#x27;, nan, &#x27;Mis-match&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;,
       nan, &#x27;Matched&#x27;, nan, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;,
       &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, nan,
       &#x27;Matched&#x27;, &#x27;Matched&#x27;, nan, &#x27;Matched&#x27;, nan, nan, &#x27;Matched&#x27;,
       &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, nan, nan, nan, &#x27;Mis-match&#x27;,
       &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;, &#x27;Matched&#x27;],
      dtype=object), &#x27;Red_Age&#x27;: array([  nan, 19.85,   nan,   nan, 19.9 , 21.1 , 19.76, 37.43, 26.7 ,
       22.6 , 19.26,   nan, 19.26, 25.5 , 23.5 , 19.2 , 34.56, 34.56,
       24.5 , 19.62, 33.15, 19.97, 20.  , 19.77, 19.27, 53.47, 22.5 ,
         nan, 21.  , 20.52,   nan, 21.  , 22.11, 35.78, 23.67, 30.13,
       24.67, 22.45,   nan, 20.81, 21.5 , 19.54, 19.54, 26.8 , 20.95]), &#x27;Control_Age&#x27;: array([  nan, 19.85,   nan,   nan, 19.9 , 21.1 ,   nan,   nan, 26.7 ,
         nan, 19.26,   nan, 19.26, 25.5 , 23.5 , 19.2 , 34.56, 34.56,
       24.5 , 19.75, 33.88, 19.97, 20.  , 19.77, 19.27, 53.47, 22.5 ,
         nan, 21.  , 20.52,   nan, 21.  , 22.11, 35.85, 23.67, 30.13,
       24.67, 22.45,   nan, 20.45, 21.5 , 19.54, 19.54, 26.8 , 20.95]), &#x27;Color_Red&#x27;: array([&#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;,
       &#x27;LCh(62.7, 84.6, 34.1)&#x27;, &#x27;LCh(62.7, 84.6, 34.1)&#x27;,
       &#x27;red LCh(42.00, 57.92, 348.89), green LCh(41.50, 56.71, 92.17)&#x27;,
       &#x27;red LCh(42.00, 57.92, 348.89), green LCh(41.50, 56.71, 92.17)&#x27;,
       &#x27;RGB(255.0.0)&#x27;, nan, nan, &#x27;No Data&#x27;, nan, &#x27;No Data&#x27;,
       &#x27;LCh(40.6, 40.4, 20.1)&#x27;, &#x27;No Data&#x27;, nan, nan, &#x27;No Data&#x27;, &#x27;No Data&#x27;,
       &#x27;No Data&#x27;, &#x27;LCh(46.1, 51.2, 29.3)&#x27;, &#x27;LCh(50.0, 58.7, 30.3)&#x27;,
       &#x27;LCh(45.9, 54.8, 32.5)&#x27;, &#x27;LCh(55.5, 78.0, 28.0)&#x27;,
       &#x27;Lum: 35.2, Chroma: 39.3, Hue no specified&#x27;, &#x27;RGB(183,70,60)&#x27;,
       &#x27;No Data&#x27;, &#x27;RGB(185, 26, 23)&#x27;, &#x27;LCh(50.3, 58.8, 29.9)&#x27;,
       &#x27;Lab(37.43/59.24/47.63)&#x27;, &#x27;RGB(185, 26, 23)&#x27;, nan, &#x27;No Data&#x27;, nan,
       nan, &#x27;Lum: 35.2, Chroma: 39.3, Hue no specified&#x27;, &#x27;No Data&#x27;,
       &#x27;No Data&#x27;, &#x27;LCh(51.3, 58.2, 29.5)&#x27;, &#x27;RGB(183,70,60)&#x27;, nan, nan,
       &#x27;LCh(42.7, 51.5, 20.4)&#x27;, &#x27;LCh(51.1, 57.7, 27.8)&#x27;], dtype=object), &#x27;Color_Control&#x27;: array([&#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;LCh(62.6, -, 265.5)&#x27;,
       &#x27;LCh(62.7, 84.6, 34.1)&#x27;, nan, nan, &#x27;RGB(0.139.0)&#x27;, nan, nan,
       &#x27;No Data&#x27;, nan, &#x27;No Data&#x27;, &#x27;LCh(40.3, 41.2, 146.8)&#x27;, &#x27;No Data&#x27;,
       nan, nan, &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;,
       &#x27;LCh(46.1, 51.0, 147.6)&#x27;, &#x27;LCh(50.0, -, 52.6)&#x27;,
       &#x27;LCh(46.0, 54.9, 283.0)&#x27;, &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;RGB(76,105,200)&#x27;,
       &#x27;No Data&#x27;, &#x27;RGB(216,216,216)&#x27;, &#x27;No Data&#x27;, &#x27;Lab(36.68/34.86/87.99)&#x27;,
       &#x27;RGB(216,216,216)&#x27;, nan, &#x27;No Data&#x27;, nan, nan, &#x27;No Data&#x27;, &#x27;No Data&#x27;,
       &#x27;No Data&#x27;, &#x27;No Data&#x27;, &#x27;RGB(76,105,200)&#x27;, nan, nan,
       &#x27;LCh(43.4, 51.5, 269.8)&#x27;, &#x27;LCh(51.6, 57.6, 278.3)&#x27;], dtype=object), &#x27;Red_Original&#x27;: array([&#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;Yes&#x27;], dtype=object), &#x27;Color_Match&#x27;: array([&#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;], dtype=object), &#x27;Presentation_Control&#x27;: array([&#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;,
       &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;Yes&#x27;, &#x27;No&#x27;, &#x27;No&#x27;,
       &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;, &#x27;Yes&#x27;], dtype=object), &#x27;Stimuli_Presentation&#x27;: array([&#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;,
       &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;,
       &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;,
       &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;,
       &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;,
       &#x27;Paper&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Screen&#x27;, nan, &#x27;Paper&#x27;, &#x27;Screen&#x27;,
       &#x27;Screen&#x27;, &#x27;Screen&#x27;, &#x27;Paper&#x27;, &#x27;Paper&#x27;], dtype=object), &#x27;Red_N&#x27;: array([ 15,  54,  30,  25,  19,  46, 115, 228,  12,  65,  20,  20,  17,
        46,  27,  30,  28,  34, 109,  45,  56,  16,  20,  12,  16,  30,
        16,  21,  13,  15,   4,  13,  18, 104,  34,  33,  30,  57,  28,
        21,  26,  51,  63,  21,  22]), &#x27;Red_M&#x27;: array([ 3.6533    ,  5.65      ,  4.59655172,  4.816     ,  4.29      ,
        4.301     ,  7.81      ,  8.0811    ,  3.4       ,  2.25      ,
        4.425     ,  3.5       ,  3.911     ,  2.8       ,  6.07      ,
        5.95      ,  6.07      ,  5.529     ,  6.03      ,  6.20740741,
        5.24      ,  6.29      ,  6.65      ,  7.208     ,  7.07      ,
        6.53      ,  6.8125    ,  6.23809524,  7.26196474,  7.333     ,
        4.65      ,  6.36775819, 81.33      ,  6.51      , 14.26      ,
       15.06      ,  6.2       ,  6.851     ,  6.554     ,  6.52      ,
        6.4038    ,  6.696     ,  6.968     ,  4.62      ,  0.2395    ]), &#x27;Red_SD&#x27;: array([ 0.4486    ,  1.51      ,  1.09544512,  0.9008    ,  0.86      ,
        1.106     ,  1.21      ,  1.28293   ,  0.43      ,  1.03892   ,
        1.369     ,  0.69      ,  1.09      ,  0.49      ,  1.17      ,
        1.24      ,  2.14      ,  1.957     ,  1.78      ,  1.38222644,
        1.59      ,  0.891     ,  1.098     ,  1.049     ,  0.776     ,
        1.96      ,  1.0289    ,  1.29160906,  3.26951753,  0.9       ,
        2.048     ,  3.3149275 , 16.3       ,  1.32      ,  3.306     ,
        4.14      ,  1.42      ,  1.442     ,  1.173     ,  1.16      ,
        1.2787    ,  1.136     ,  1.269     ,  0.59      ,  0.9298    ]), &#x27;Control_N&#x27;: array([ 15,  54,  30,  25,  19,  46, 115, 228,  14,  64,  12,  20,  12,
        41,  22,  90,  35,  35, 125,  48,  46,  15,  17,  11,  16,  30,
        15,  14,  13,  12,   4,  13,  16, 106,  34,  36,  30,  48,  28,
        11,  26,  55,  57,  21,  44]), &#x27;Control_M&#x27;: array([ 3.45556667,  3.09      ,  4.4045977 ,  4.884     ,  4.17      ,
        4.19      ,  7.58      ,  7.9474    ,  3.3       ,  2.375     ,
        3.79      ,  2.55      ,  4.33      ,  2.7       ,  5.        ,
        5.04      ,  5.12      ,  5.3285    ,  5.46      ,  5.57638889,
        5.59      ,  5.66      ,  5.9118    ,  6.0909    ,  6.13      ,
        6.13      ,  6.15      ,  6.21428571,  6.2418136 ,  6.25      ,
        6.28      ,  6.32997481, 67.5       ,  6.38      , 15.47      ,
       15.47      ,  6.4       ,  6.417     ,  6.518     ,  6.52      ,
        6.5577    ,  6.827     ,  7.122     ,  4.14      ,  0.10257909]), &#x27;Control_SD&#x27;: array([ 0.48208958,  1.09      ,  0.9151259 ,  0.8494    ,  0.81      ,
        1.068     ,  1.41      ,  1.39381   ,  0.54      ,  0.95119   ,
        1.405     ,  0.51      ,  1.512     ,  0.52      ,  2.13      ,
        1.21920739,  1.89      ,  2.11      ,  1.77      ,  1.55701658,
        1.34      ,  1.088     ,  1.071     ,  1.489     ,  1.533     ,
        2.17      ,  1.1965    ,  1.45359644,  3.26951753,  1.055     ,
        1.81      ,  3.26951753, 26.87      ,  1.32      ,  2.178     ,
        3.61      ,  1.18      ,  1.222     ,  1.357     ,  1.56      ,
        1.0385    ,  1.005     ,  0.93      ,  0.85      ,  0.81119782]), &#x27;SD_diff&#x27;: array([    nan,     nan,     nan, 0.3614 , 0.22637, 0.24711,     nan,
           nan,     nan,     nan,     nan,     nan,     nan,     nan,
           nan,     nan,     nan,     nan,     nan,     nan,     nan,
           nan,     nan,     nan,     nan,     nan,     nan,     nan,
           nan,     nan,     nan,     nan,     nan,     nan,     nan,
           nan,     nan,     nan,     nan,     nan,     nan,     nan,
           nan,     nan,     nan]), &#x27;RM_r&#x27;: array([0.92 , 0.893, 0.92 , 0.92 , 0.965, 0.975, 0.84 , 0.803,   nan,
         nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,
         nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,
         nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,
         nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan,   nan]), &#x27;Control_Attractiveness&#x27;: array([0.27284074, 0.34833333, 0.37828863, 0.43155556, 0.52833333,
       0.53166667, 0.8225    , 0.868425  , 0.2875    , 0.34375   ,
       0.34875   , 0.3875    , 0.41625   , 0.425     , 0.5       ,
       0.505     , 0.515     , 0.5410625 , 0.5575    , 0.57204861,
       0.57375   , 0.5825    , 0.613975  , 0.6363625 , 0.64125   ,
       0.64125   , 0.64375   , 0.65178571, 0.6552267 , 0.65625   ,
       0.66      , 0.66624685, 0.67171717, 0.6725    , 0.6735    ,
       0.6735    , 0.675     , 0.677125  , 0.68975   , 0.69      ,
       0.6947125 , 0.728375  , 0.76525   , 0.785     ,        nan]), &#x27;Notes&#x27;: array([&#x27;Age range includes both male and female participants.&#x27;, nan,
       &#x27;Age range includes both male and female participants.&#x27;,
       &#x27;Age range includes both male and female participants.&#x27;, nan,
       &#x27;Blue and Gray ratings averaged, then compared to red; original data provided&#x27;,
       nan, nan, nan, nan, nan,
       &#x27;Control condition is blue; silver condition is dropped as it is not an original control color&#x27;,
       nan, nan, nan, &#x27;Control is average of  blue, white, and green&#x27;,
       nan, nan, nan, nan, nan, nan, nan, nan,
       &#x27;Age includes both male and female participants.&#x27;, nan,
       &#x27;Data provided by Elliot&#x27;,
       &#x27;Age recorded as dichotomy (younger then 20, older than 20) so not included&#x27;,
       nan, nan, nan, nan, &#x27;Data provided by Elliot&#x27;, nan, nan, nan, nan,
       &#x27;Cross-gender rating (males rating females). Age includes participants in all conditions.&#x27;,
       &#x27;Means are only for cross-gender rating (males rating females)&#x27;,
       nan, &#x27;Data provided by Elliot&#x27;, nan, nan, nan,
       &#x27;Control is average of blue and white conditions; only normalized scores provided. Age range includes participants in all conditions.&#x27;],
      dtype=object), &#x27;Total.SampleSize&#x27;: array([ 15,  54,  30,  25,  19,  46, 115, 228,  26, 129,  32,  40,  29,
        87,  49, 120,  63,  69, 234,  93, 102,  31,  37,  23,  32,  60,
        31,  35,  26,  27,   8,  26,  34, 210,  68,  69,  60, 105,  56,
        32,  52, 106, 120,  42,  66]), &#x27;pooled&#x27;: array([0.46564596, 1.31685231, 1.00932042, 0.8754773 , 0.83537417,
       1.08716604, 1.31381125, 1.33951777,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan,
              nan,        nan,        nan,        nan,        nan]), &#x27;yi&#x27;: array([ 0.40140989,  1.91636755,  0.18521296, -0.07521478,  0.13756419,
        0.10038754,  0.17390851,  0.09948184,  0.19656583, -0.12471327,
        0.44777911,  1.53467244, -0.31843818,  0.1965234 ,  0.63094089,
        0.73851566,  0.46807729,  0.09736644,  0.32014826,  0.42424573,
       -0.23427621,  0.61911019,  0.66521276,  0.84272904,  0.75415459,
        0.19094046,  0.57970525,  0.01713415,  0.30214822,  1.08120844,
       -0.73259462,  0.01111323,  0.61658647,  0.09812924, -0.42730137,
       -0.10469267, -0.15120389,  0.32006349,  0.02798718,  0.        ,
       -0.13013126, -0.12154628, -0.13650517,  0.64366707,  0.15882531]), &#x27;vi&#x27;: array([0.01603766, 0.03796726, 0.00590506, 0.00651315, 0.00418221,
       0.0011965 , 0.00291411, 0.00174977, 0.15550495, 0.0310699 ,
       0.13646624, 0.12944024, 0.14390519, 0.04635134, 0.08655369,
       0.04671697, 0.06602457, 0.05805189, 0.01739332, 0.04402321,
       0.03986532, 0.13534888, 0.11480337, 0.18968139, 0.13388671,
       0.06697049, 0.13458696, 0.11905181, 0.1556018 , 0.17164836,
       0.53354343, 0.15384853, 0.12364642, 0.01907227, 0.06016608,
       0.05816023, 0.06685719, 0.03886501, 0.07143557, 0.13852814,
       0.07708591, 0.03785935, 0.03349452, 0.10017032, 0.06837292])}

Random-Effects Model (k = 45; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.1334 (SE = 0.0405)
tau (square root of estimated tau^2 value):      0.3652
I^2 (total heterogeneity / total variability):   88.58%
H^2 (total variability / sampling variability):  8.76

Test for Heterogeneity:
Q(df = 44) = 172.4651, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2604  0.0665  3.9139  &lt;.0001  0.1300  0.3908  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 45; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.1235 (SE = 0.0417)
tau (square root of estimated tau^2 value):      0.3515

Test for Heterogeneity:
LRT(df = 1) = 45.8737, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.2074  0.1001  2.0724  0.0382  0.0113  0.4036  * 

Test for Selection Model Parameters:
LRT(df = 1) = 0.4455, p-val = 0.5045

Selection Model Results:

                     k  estimate      se     zval    pval   ci.lb   ci.ub    
0     &lt; p &lt;= 0.025  16    1.0000     ---      ---     ---     ---     ---    
0.025 &lt; p &lt;= 1      29    0.6974  0.3764  -0.8039  0.4214  0.0000  1.4352    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 45; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.1212 (SE = 0.0409)
tau (square root of estimated tau^2 value):      0.3481

Test for Heterogeneity:
LRT(df = 1) = 45.2965, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.1992  0.0941  2.1162  0.0343  0.0147  0.3837  * 

Test for Selection Model Parameters:
LRT(df = 1) = 0.7203, p-val = 0.3960

Selection Model Results (k_subset = 42):

                     k  estimate      se     zval    pval   ci.lb   ci.ub    
0     &lt; p &lt;= 0.025  15    1.0000     ---      ---     ---     ---     ---    
0.025 &lt; p &lt;= 1      27    0.6371  0.3381  -1.0735  0.2830  0.0000  1.2997    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

{&#x27;study&#x27;: 0         Bolton et al. 1979
1                Bryson 1974
2                Centra 1977
3                Centra 1977
4        Crooks &amp; Smock 1974
5      Doyle &amp; Crichton 1978
6       Doyle &amp; Whitely 1974
7               Elliott 1950
8       Ellis &amp; Rickard 1977
9           Frey et al. 1975
10     Greenwood et al. 1976
11              Hoffman 1978
12     McKeachie et al. 1971
13         Morsh et al. 1956
14       Remmers et al. 1949
15    Sullivan &amp; Skanes 1974
16    Sullivan &amp; Skanes 1974
17    Sullivan &amp; Skanes 1974
18    Sullivan &amp; Skanes 1974
19               Wherry 1952
Name: study, dtype: str, &#x27;ni&#x27;: 0      10
1      20
2      13
3      22
4      28
5      12
6      12
7      36
8      19
9      12
10     36
11     75
12     33
13    121
14     37
15     14
16     40
17     16
18     14
19     20
Name: ni, dtype: int64, &#x27;ri&#x27;: 0     0.68
1     0.56
2     0.23
3     0.64
4     0.49
5    -0.04
6     0.49
7     0.33
8     0.58
9     0.18
10   -0.11
11    0.27
12    0.26
13    0.40
14    0.49
15    0.51
16    0.40
17    0.34
18    0.42
19    0.16
Name: ri, dtype: float64}

                    study  ni    ri      yi     vi 
1      Bolton et al. 1979  10  0.68  0.8291 0.1429 
2             Bryson 1974  20  0.56  0.6328 0.0588 
3             Centra 1977  13  0.23  0.2342 0.1000 
4             Centra 1977  22  0.64  0.7582 0.0526 
5     Crooks &amp; Smock 1974  28  0.49  0.5361 0.0400 
6   Doyle &amp; Crichton 1978  12 -0.04 -0.0400 0.1111 
7    Doyle &amp; Whitely 1974  12  0.49  0.5361 0.1111 
8            Elliott 1950  36  0.33  0.3428 0.0303 
9    Ellis &amp; Rickard 1977  19  0.58  0.6625 0.0625 
10       Frey et al. 1975  12  0.18  0.1820 0.1111 
11  Greenwood et al. 1976  36 -0.11 -0.1104 0.0303 
12           Hoffman 1978  75  0.27  0.2769 0.0139 
13  McKeachie et al. 1971  33  0.26  0.2661 0.0333 
14      Morsh et al. 1956 121  0.40  0.4236 0.0085 
15    Remmers et al. 1949  37  0.49  0.5361 0.0294 
16 Sullivan &amp; Skanes 1974  14  0.51  0.5627 0.0909 
17 Sullivan &amp; Skanes 1974  40  0.40  0.4236 0.0270 
18 Sullivan &amp; Skanes 1974  16  0.34  0.3541 0.0769 
19 Sullivan &amp; Skanes 1974  14  0.42  0.4477 0.0909 
20            Wherry 1952  20  0.16  0.1614 0.0588 


Random-Effects Model (k = 20; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.001 (SE = 0.009)
tau (square root of estimated tau^2 value):      0.034
I^2 (total heterogeneity / total variability):   2.86%
H^2 (total variability / sampling variability):  1.03

Test for Heterogeneity:
Q(df = 19) = 20.974, p-val = 0.338

Model Results:

estimate     se   zval   pval  ci.lb  ci.ub      
   0.380  0.045  8.505  &lt;.001  0.292  0.468  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


  pred ci.lb ci.ub pi.lb pi.ub 
 0.363 0.284 0.436 0.263 0.455 

res          estimate = 0.38  varcomp = 0.001
delta.mod.1  estimate = 0.35  varcomp = 0.005
delta.sev.1  estimate = 0.32  varcomp = 0.010
delta.mod.2  estimate = 0.36  varcomp = 0.003
delta.sev.2  estimate = 0.33  varcomp = 0.006</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>selmodel (7 types, alternatives, step functions, fixed delta, prec, control, errors; 4 data sets)</dd>
<dt>R reference cases</dt><dd>106</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>106 of the 106 R cases matched, 0 did not; 17 of the 106 are R errors, which Python also raised with the same text in 17 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>print of selmodel fits</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of the 11 R cases matched, 0 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>selmodel (one non-default value for each of the 12 formal arguments of R&#x27;s selmodel.rma.uni; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 of the 12 argument rows matched, 0 did not; previous run 11 of 12 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 12 matched rows of this name, 12 return a result: R&#x27;s own result changes with the argument in 9, it does not in 2 (the row shows only that Python accepts the argument), and in 1 this is not measured. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (fits_selmodel, fits_sel_print, argsweep_selmodel_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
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
