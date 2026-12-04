```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_glmm`

```{raw} html
<p class="rd-title sig-summary">Meta-Analysis via Generalized Linear (Mixed-Effects) Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rma_glmm(</span><span class="sig-l">    ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,</span><span class="sig-l">    t1i=None, t2i=None, xi=None, mi=None, ti=None, ni=None, mods=None,</span><span class="sig-l">    measure=None, data=None, slab=None, subset=None, add=0.5, to=&quot;only0&quot;,</span><span class="sig-l">    drop00=True, intercept=True, model=None, method=&quot;ML&quot;, coding=0.5,</span><span class="sig-l">    cor=False, test=&quot;z&quot;, level=95, btt=None, nAGQ=7, verbose=False,</span><span class="sig-l">    digits=None, control=None, na_action=None, **kwargs</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/rma_glmm.py#L174-L671">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/rma.glmm.html"><code>rma.glmm</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/proportions-glmm.html">proportions with a GLMM</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: rma.glmm().  Returns an :class:`RmaGlmm`.

``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
(``subset=[-1]``), or a boolean mask of length k.</pre></details><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python, these R routines are replaced by a native likelihood engine (binomial-logit and Poisson-log mixed models with adaptive Gauss-Hermite quadrature or the Laplace approximation); the control names and their meaning are kept.</li><li>One can also set control={&quot;hesspack&quot;: &quot;pracma&quot;} in which case the pracma hessian function is used instead for approximating the Hessian (control={&quot;hesspack&quot;: &quot;calculus&quot;} is not available in Python yet).</li><li>In Python, the optimizers from dfoptim, lbfgsb3c, BB, optimx and optimParallel are not available yet.</li><li>In Python, package=&quot;glmmTMB&quot; (Laplace approximation) is available; package=&quot;GLMMadaptive&quot; is not available yet.</li><li>These measures and the link argument are not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class RmaGlmm (R class c(&quot;rma.glmm&quot;,&quot;rma&quot;)). Components are attributes; R&#x27;s dotted names use underscores (also reachable as res[&quot;ci.lb&quot;]).</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Function to fit meta-analytic equal-, fixed-, and random-effects models and (mixed-effects) meta-regression models using a generalized linear (mixed-effects) model framework. See below and the introduction to the package for more details on these models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

rma_glmm(
    ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,
    t1i=None, t2i=None, xi=None, mi=None, ti=None, ni=None, mods=None,
    measure=None, data=None, slab=None, subset=None, add=0.5, to="only0",
    drop00=True, intercept=True, model=None, method="ML", coding=0.5,
    cor=False, test="z", level=95, btt=None, nAGQ=7, verbose=False,
    digits=None, control=None, na_action=None, **kwargs
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="ai" data-r="ai"><td><code>ai</code></td><td><code>ai</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="bi" data-r="bi"><td><code>bi</code></td><td><code>bi</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="ci" data-r="ci"><td><code>ci</code></td><td><code>ci</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="di" data-r="di"><td><code>di</code></td><td><code>di</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="x1i" data-r="x1i"><td><code>x1i</code></td><td><code>x1i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="x2i" data-r="x2i"><td><code>x2i</code></td><td><code>x2i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="t1i" data-r="t1i"><td><code>t1i</code></td><td><code>t1i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="t2i" data-r="t2i"><td><code>t2i</code></td><td><code>t2i</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="xi" data-r="xi"><td><code>xi</code></td><td><code>xi</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="mi" data-r="mi"><td><code>mi</code></td><td><code>mi</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="ti" data-r="ti"><td><code>ti</code></td><td><code>ti</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>Vector (list or numpy array) of counts, or the name of a column of data given as a string; see below and the documentation of the escalc function for more details.</td></tr><tr data-args="mods" data-r="mods"><td><code>mods</code></td><td><code>mods</code></td><td><code>None</code></td><td>optional argument to include one or more moderators in the model. A single moderator can be given as a vector of length k specifying the values of the moderator. Multiple moderators are specified by giving a matrix with k rows and as many columns as there are moderator variables. Alternatively, a model formula can be used to specify the model. See Details.<br><span class="small">Python: A formula is given as a string such as &quot;~ mod1 + mod2&quot; (evaluated in data); a dict of columns or a 2-D array is also accepted.</span></td></tr><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>None</code></td><td>character string to specify the effect size measure to use for the meta-analysis. Possible options are &quot;OR&quot; for the (log transformed) odds ratio, &quot;IRR&quot; for the (log transformed) incidence rate ratio, &quot;PLO&quot; for the (logit transformed) proportion, or &quot;IRLN&quot; for the (log transformed) incidence rate.<br><span class="small">Python: Required. The experimental measures &quot;RR&quot;, &quot;RD&quot;, &quot;PLN&quot; and &quot;PR&quot; (see Note) are recognised but give an error, as their log and identity link models are not available in Python yet.</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the data supplied to the function.<br><span class="small">Python: A pandas DataFrame or a dict of columns.</span></td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>optional vector with labels for the k studies.</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>optional (logical or numeric) vector to specify the subset of studies that should be used for the analysis.<br><span class="small">Python: A boolean mask or a 0-based integer index.</span></td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>0.5</code></td><td>non-negative number to specify the amount to add to zero cells, counts, or frequencies when calculating the effect size estimates of the individual studies. See below and the documentation of the escalc function for more details.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>&quot;only0&quot;</code></td><td>character string to specify when the values under add should be added (either &quot;only0&quot;, &quot;all&quot;, &quot;if0all&quot;, or &quot;none&quot;). See below and the documentation of the escalc function for more details.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>True</code></td><td>logical to specify whether studies with no cases/events (or only cases) in both groups should be dropped. See the documentation of the escalc function for more details.</td></tr><tr data-args="intercept" data-r="intercept"><td><code>intercept</code></td><td><code>intercept</code></td><td><code>True</code></td><td>logical to specify whether an intercept should be added to the model (the default is True).</td></tr><tr data-args="model" data-r="model"><td><code>model</code></td><td><code>model</code></td><td><code>None</code></td><td>character string to specify the general model type for the analysis. Either &quot;UM.FS&quot; (the default), &quot;UM.RS&quot;, &quot;CM.EL&quot;, or &quot;CM.AL&quot;. See Details.<br><span class="small">Python: None means &quot;UM.FS&quot;; the value is only used to warn when model is given for a one-group measure, as in R.</span></td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;ML&quot;</code></td><td>character string to specify whether an equal- or a random-effects model should be fitted. An equal-effects model is fitted when using method=&quot;EE&quot;. A random-effects model is fitted by setting method=&quot;ML&quot; (the default). See Details.</td></tr><tr data-args="coding" data-r="coding"><td><code>coding</code></td><td><code>coding</code></td><td><code>0.5</code></td><td>numeric scalar to specify how the group variable should be coded in the random effects structure for random/mixed-effects models (the default is 1/2). See Note.</td></tr><tr data-args="cor" data-r="cor"><td><code>cor</code></td><td><code>cor</code></td><td><code>False</code></td><td>logical to specify whether the random study effects should be allowed to be correlated with the random group effects for random/mixed-effects models when model=&quot;UM.RS&quot; (the default is False). See Note.</td></tr><tr data-args="test" data-r="test"><td><code>test</code></td><td><code>test</code></td><td><code>&quot;z&quot;</code></td><td>character string to specify how test statistics and confidence intervals for the fixed effects should be computed. By default (test=&quot;z&quot;), Wald-type tests and CIs are obtained, which are based on a standard normal distribution. When test=&quot;t&quot;, a t-distribution is used instead. See Details.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>numeric value between 0 and 100 to specify the confidence interval level (the default is 95).</td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>optional vector of indices to specify which coefficients to include in the omnibus test of moderators. Can also be a string to grep for. See Details.</td></tr><tr data-args="nAGQ" data-r="nAGQ"><td><code>nAGQ</code></td><td><code>nAGQ</code></td><td><code>7</code></td><td>positive integer to specify the number of points per axis for evaluating the adaptive Gauss-Hermite approximation to the log-likelihood. The default is 7. Setting this to 1 corresponds to the Laplacian approximation. See Note.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the model fitting (the default is False). Can also be an integer. Values &gt; 1 generate more verbose output. See Note.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is 4.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>optional list of control values for the estimation algorithms. If unspecified, default values are defined inside the function. See Note.<br><span class="small">Python: A dict with the names used in R (optimizer, optmethod, optCtrl, glmCtrl, glmerCtrl, intCtrl, hessianCtrl, hesspack, tau2tol, scaleX, evtol, dnchgcalc, dnchgprec, package). package may be &quot;lme4&quot; (default) or &quot;glmmTMB&quot;; &quot;GLMMadaptive&quot;, ncpus &gt; 1 (optimParallel), the optimizers from dfoptim, lbfgsb3c, BB and optimx, and hesspack=&quot;calculus&quot; are not available in Python yet.</span></td></tr><tr data-args="kwargs" data-r="..."><td><code>**kwargs</code></td><td><code>...</code></td><td><code>n/a</code></td><td>additional arguments.<br><span class="small">Python: Recognised names: vtype, tdist, outlist, onlyo1, addyi, addvi, time, skiphet, i2def; other names give the warning that an extra argument was disregarded. link, family, retfit and retdat raise an error, as they are not available in Python yet.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Not a working argument: a value given here is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot;, as in R, where na.action given to a model-fitting function falls into ... and is disregarded. How studies with missing values are handled is a module option, the counterpart of R&#x27;s options(na.action = ...): set it before fitting with metafor.set_na_action(&quot;na.omit&quot;), &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (the default is &quot;na.omit&quot;) and read it with metafor.get_na_action(). The value in force at fit time is stored on the fit as na_action and is the default of the methods that take an na_action keyword.</td></tr></tbody></table>
```

## Details

```{raw} html
<h3 class="rd-sub">Specifying the Data</h3><p>The function can be used in combination with the following effect size measures: measure=&quot;OR&quot; for (log transformed) odds ratios, measure=&quot;IRR&quot; for (log transformed) incidence rate ratios, measure=&quot;PLO&quot; for (logit transformed) proportions (i.e., log odds), measure=&quot;IRLN&quot; for (log transformed) incidence rates.</p><p>The escalc function describes the data/arguments that should be specified/used for these measures.</p><h3 class="rd-sub">Specifying the Model</h3><p>A variety of model types are available when analyzing 2x2 table data (i.e., when measure=&quot;OR&quot;) or two-group event count data (i.e., when measure=&quot;IRR&quot;): model=&quot;UM.FS&quot; for an unconditional generalized linear mixed-effects model with fixed study effects, model=&quot;UM.RS&quot; for an unconditional generalized linear mixed-effects model with random study effects, model=&quot;CM.AL&quot; for a conditional generalized linear mixed-effects model (approximate likelihood), model=&quot;CM.EL&quot; for a conditional generalized linear mixed-effects model (exact likelihood).</p><p>For measure=&quot;OR&quot;, models &quot;UM.FS&quot; and &quot;UM.RS&quot; are essentially (mixed-effects) logistic regression models, while for measure=&quot;IRR&quot;, these models are (mixed-effects) Poisson regression models. The difference between &quot;UM.FS&quot; and &quot;UM.RS&quot; is how study level variability is modeled. One can choose between using fixed study effects (which means that k dummy variables are added to the model) or random study effects (which means that random effects corresponding to the levels of the study factor are added to the model).</p><p>The conditional model (model=&quot;CM.EL&quot;) avoids having to model study level variability by conditioning on the total numbers of cases/events in each study. For measure=&quot;OR&quot;, this leads to a non-central hypergeometric distribution for the data within each study and the corresponding model is then a (mixed-effects) conditional logistic model. Fitting this model can be difficult and computationally expensive. When the number of cases in each study is small relative to the group sizes, one can approximate the exact likelihood by a binomial distribution, which leads to a regular (mixed-effects) logistic regression model (model=&quot;CM.AL&quot;). For measure=&quot;IRR&quot;, the conditional model leads directly to a binomial distribution for the data within each study and the resulting model is again a (mixed-effects) logistic regression model (no approximate likelihood model is needed here).</p><p>When analyzing proportions (i.e., measure=&quot;PLO&quot;) or incidence rates (i.e., measure=&quot;IRLN&quot;) of individual groups, the model type is always a (mixed-effects) logistic or Poisson regression model, respectively (i.e., the model argument is not relevant here).</p><p>Aside from choosing the general model type, one has to decide whether to fit an equal- or a random-effects model to the data. An equal-effects model is fitted by setting method=&quot;EE&quot;. A random-effects model is fitted by setting method=&quot;ML&quot; (the default). Note that random-effects models with dichotomous data are often referred to as &#x27;binomial-normal&#x27; models in the meta-analytic literature. Analogously, for event count data, such models could be referred to as &#x27;Poisson-normal&#x27; models.</p><p>One or more moderators can be included in a model via the mods argument. A single moderator can be given as a (row or column) vector of length k specifying the values of the moderator. Multiple moderators are specified by giving an appropriate model matrix (i.e., X) with k rows and as many columns as there are moderator variables (e.g., mods=np.column_stack([mod1, mod2, mod3]), where mod1, mod2, and mod3 correspond to the names of the variables for three moderator variables). The intercept is added to the model matrix by default unless intercept=False.</p><p>Alternatively, one can use standard formula syntax to specify the model. In this case, the mods argument should be set equal to a one-sided formula of the form mods = &quot;~ model&quot; (e.g., mods = &quot;~ mod1 + mod2 + mod3&quot;), given as a string. Interactions, polynomial terms, and factors can be easily added to the model in this manner. When specifying a model formula via the mods argument, the intercept argument is ignored. Instead, the inclusion/exclusion of the intercept is controlled by the specified formula (e.g., mods = &quot;~ 0 + mod1 + mod2 + mod3&quot; or mods = &quot;~ mod1 + mod2 + mod3 - 1&quot; would lead to the removal of the intercept).</p><h3 class="rd-sub">Equal-, Saturated-, and Random/Mixed-Effects Models</h3><p>When fitting a particular model, actually up to three different models are fitted within the function: the equal-effects model (i.e., where τ² is set to 0), the saturated model (i.e., the model with a deviance of 0), and the random/mixed-effects model (i.e., where τ² is estimated) (only if method=&quot;ML&quot;).</p><p>The saturated model is obtained by adding as many dummy variables to the model as needed so that the model deviance is equal to zero. Even when method=&quot;ML&quot;, the equal- and saturated models are also fitted, as they are used to compute the test statistics for the Wald-type and likelihood ratio tests for (residual) heterogeneity (see below).</p><h3 class="rd-sub">Omnibus Test of Moderators</h3><p>For models including moderators, an omnibus test of all model coefficients is conducted that excludes the intercept (the first coefficient) if it is included in the model. If no intercept is included in the model, then the omnibus test includes all coefficients in the model including the first. Alternatively, one can manually specify the indices of the coefficients to test via the btt (&#x27;betas to test&#x27;) argument (i.e., to test $H_0: \beta_{j \in \text{btt}} = 0$, where $\beta_{j \in \text{btt}}$ is the set of coefficients to be tested). For example, with btt=[3,4], only the third and fourth coefficients from the model are included in the test (if an intercept is included in the model, then it corresponds to the first coefficient in the model). Instead of specifying the coefficient numbers, one can specify a string for btt. In that case, a regular expression search is used to find all coefficient names that match the string. The omnibus test is called the $Q_M$-test and follows asymptotically a chi-square distribution with m degrees of freedom (with m denoting the number of coefficients tested) under the null hypothesis (that the true value of all coefficients tested is equal to 0).</p><h3 class="rd-sub">Categorical Moderators</h3><p>Categorical moderator variables can be included in the model via the mods argument in the same way that appropriately (dummy) coded categorical variables can be included in linear models. One can either do the dummy coding manually or use a model formula together with the factor function to automate the coding (note that string/character variables in a model formula are automatically converted to factors).</p><h3 class="rd-sub">Tests and Confidence Intervals</h3><p>By default, tests of individual coefficients in the model (and the corresponding confidence intervals) are based on a standard normal distribution, while the omnibus test is based on a chi-square distribution (see above). As an alternative, one can set test=&quot;t&quot;, in which case tests of individual coefficients and confidence intervals are based on a t-distribution with k-p degrees of freedom, while the omnibus test then uses an F-distribution with m and k-p degrees of freedom (with k denoting the total number of estimates included in the analysis and p the total number of model coefficients including the intercept if it is present). Note that test=&quot;t&quot; is not the same as test=&quot;knha&quot; in rma_uni, as no adjustment to the standard errors of the estimated coefficients is made.</p><h3 class="rd-sub">Tests for (Residual) Heterogeneity</h3><p>Two different tests for (residual) heterogeneity are automatically carried out by the function. The first is a Wald-type test, which tests the coefficients corresponding to the dummy variables added in the saturated model for significance. The second is a likelihood ratio test, which tests the same set of coefficients, but does so by computing -2 times the difference in the log-likelihoods of the equal-effects and the saturated models. These two tests are not identical for the types of models fitted by the rma_glmm function and may even lead to conflicting conclusions.</p><h3 class="rd-sub">Calculating Effect Size Estimates of the Individual Studies</h3><p>The various models do not require the calculation of the effect size estimates of the individual studies (e.g., the observed log odds ratios of the k studies) and directly make use of the cell/event counts. Zero cells/events are not a problem (except in extreme cases, such as when one of the two outcomes never occurs or when there are no events in any of the studies). Therefore, it is unnecessary to add some constant to the cell/event counts when there are zero cells/events.</p><p>However, for plotting and various other functions, it is necessary to calculate the effect size estimates for the k studies. Here, zero cells/events can be problematic, so adding a constant value to the cell/event counts ensures that all k values can be calculated. The add and to arguments are used to specify what value should be added to the cell/event counts and under what circumstances when calculating the estimates. The documentation of the escalc function explains how the add and to arguments work. Note that drop00 is set to True by default, since studies where ai=ci=0 or bi=di=0 or studies where x1i=x2i=0 are uninformative about the size of the effect.</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.glmm&quot;,&quot;rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>estimated coefficients of the model.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>standard errors of the coefficients.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>test statistics of the coefficients.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>vb</code></td><td><code>vb</code></td><td>variance-covariance matrix of the estimated coefficients.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>estimated amount of (residual) heterogeneity. Always 0 when method=&quot;EE&quot;.</td></tr><tr><td><code>sigma2</code></td><td><code>sigma2</code></td><td>estimated amount of study level variability (only for model=&quot;UM.RS&quot;).</td></tr><tr><td><code>k</code></td><td><code>k</code></td><td>number of studies included in the analysis.</td></tr><tr><td><code>p</code></td><td><code>p</code></td><td>number of coefficients in the model (including the intercept).</td></tr><tr><td><code>m</code></td><td><code>m</code></td><td>number of coefficients included in the omnibus test of moderators.</td></tr><tr><td><code>QE_Wld</code></td><td><code>QE.Wld</code></td><td>Wald-type test statistic of the test for (residual) heterogeneity.</td></tr><tr><td><code>QEp_Wld</code></td><td><code>QEp.Wld</code></td><td>corresponding p-value.</td></tr><tr><td><code>QE_LRT</code></td><td><code>QE.LRT</code></td><td>likelihood ratio test statistic of the test for (residual) heterogeneity.</td></tr><tr><td><code>QEp_LRT</code></td><td><code>QEp.LRT</code></td><td>corresponding p-value.</td></tr><tr><td><code>QM</code></td><td><code>QM</code></td><td>test statistic of the omnibus test of moderators.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>corresponding p-value.</td></tr><tr><td><code>I2</code></td><td><code>I2</code></td><td>value of I².</td></tr><tr><td><code>H2</code></td><td><code>H2</code></td><td>value of H².</td></tr><tr><td><code>int_only</code></td><td><code>int.only</code></td><td>logical that indicates whether the model is an intercept-only model.</td></tr><tr><td><code>yi, vi, X</code></td><td><code>yi, vi, X</code></td><td>the vector of estimates, the corresponding sampling variances, and the model matrix.</td></tr><tr><td><code>fit_stats</code></td><td><code>fit.stats</code></td><td>a list with the log-likelihood, deviance, AIC, BIC, and AICc values.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table>
```

## Methods

```{raw} html
<p>The results of the fitted model are formatted and printed with the print_rma_glmm function. If fit statistics should also be given, use summary (or use the fitstats function to extract them).</p>
```

## Note

```{raw} html
<p>When measure=&quot;OR&quot; or measure=&quot;IRR&quot;, model=&quot;UM.FS&quot; or model=&quot;UM.RS&quot;, and method=&quot;ML&quot;, one has to choose a coding scheme for the group variable in the random effects structure. When coding=1/2 (the default), the two groups are coded with +1/2 and -1/2 (i.e., contrast coding), which is invariant under group label switching.</p><p>When coding=1, the first group is coded with 1 and the second group with 0. Finally, when coding=0, the first group is coded with 0 and the second group with 1. Note that these coding schemes are not invariant under group label switching.</p><p>When model=&quot;UM.RS&quot; and method=&quot;ML&quot;, one has to decide whether the random study effects are allowed to be correlated with the random group effects. By default (i.e., when cor=False), no such correlation is allowed (which is typically an appropriate assumption when coding=1/2). When using a different coding scheme for the group variable (i.e., coding=1 or coding=0), allowing the random study and group effects to be correlated (i.e., using cor=True) is usually recommended.</p><p>Fitting the various types of models requires several different iterative algorithms. In R: for model=&quot;UM.FS&quot; and model=&quot;CM.AL&quot;, iteratively reweighted least squares (IWLS) as implemented in the glm function is used for fitting the equal-effects and the saturated models; for method=&quot;ML&quot;, adaptive Gauss-Hermite quadrature as implemented in the glmer function (lme4 package) is used. The same applies when model=&quot;CM.EL&quot; is used in combination with measure=&quot;IRR&quot; or when measure=&quot;PLO&quot; or measure=&quot;IRLN&quot; (regardless of the model type). For model=&quot;UM.RS&quot;, adaptive Gauss-Hermite quadrature as implemented in glmer is used to fit all of the models.</p><p>For model=&quot;CM.EL&quot; and measure=&quot;OR&quot;, the quasi-Newton method optimizer as implemented in the nlminb function is used by default for fitting the equal-effects and the saturated models. For method=&quot;ML&quot;, the same algorithm is used, together with adaptive quadrature as implemented in the integrate function (for the integration over the density of the non-central hypergeometric distribution). Standard errors of the parameter estimates are obtained by inverting the Hessian, which is numerically approximated using the hessian function from the numDeriv package. One can also set control={&quot;hesspack&quot;: &quot;pracma&quot;} in which case the pracma hessian function is used instead for approximating the Hessian. When τ² is estimated to be smaller than 10^(-4), then τ² is effectively treated as zero for computing the standard errors (which helps to avoid numerical problems in approximating the Hessian). This cutoff can be adjusted via the tau2tol control argument (e.g., control={&quot;tau2tol&quot;: 0} to switch off this behavior).</p><p>One can also choose a different optimizer from optim via the control argument (e.g., control={&quot;optimizer&quot;: &quot;BFGS&quot;} or control={&quot;optimizer&quot;: &quot;Nelder-Mead&quot;}). Besides nlminb and one of the methods from optim, R also offers the optimizers from the minqa package (uobyqa, newuoa, or bobyqa), the (derivative-free) algorithms from the nloptr package, the Newton-type algorithm implemented in nlm, the various algorithms implemented in the dfoptim package (hjk for the Hooke-Jeeves, nmk for the Nelder-Mead, and mads for the Mesh Adaptive Direct Searches algorithm), the quasi-Newton type optimizers ucminf and lbfgsb3c and the subspace-searching simplex algorithm subplex from the packages of the same name, the Barzilai-Borwein gradient decent method implemented in BBoptim, the Rcgmin and Rvmmin optimizers, or the parallelized version of the L-BFGS-B algorithm implemented in optimParallel.</p><p>The optimizer name must be given as a character string (i.e., in quotes). Additional control parameters can be specified via the optCtrl elements of the control argument (e.g., control={&quot;optCtrl&quot;: {&quot;iter.max&quot;: 1000, &quot;rel.tol&quot;: 1e-8}}). For nloptr, the default is to use the BOBYQA implementation from that package with a relative convergence criterion of 1e-8 on the function value (i.e., log-likelihood), but this can be changed via the algorithm and ftol_rel arguments. For optimParallel, the control argument ncpus can be used to specify the number of cores to use for the parallelization.</p><p>When model=&quot;CM.EL&quot; and measure=&quot;OR&quot;, actually model=&quot;CM.AL&quot; is used first to obtain starting values for the optimizer, so either 4 (if method=&quot;EE&quot;) or 6 (if method=&quot;ML&quot;) models need to be fitted in total.</p><p>Various additional control parameters can be adjusted via the control argument: glmCtrl is a list of named arguments to be passed on to the control argument of the glm function, glmerCtrl is a list of named arguments to be passed on to the control argument of the glmer function, intCtrl is a list of named arguments (i.e., rel.tol and subdivisions) to be passed on to the integrate function, and hessianCtrl is a list of named arguments to be passed on to the method.args argument of the hessian function. Most important is the r argument, which is set to 16 by default (i.e., control={&quot;hessianCtrl&quot;: {&quot;r&quot;: 16}}). If the Hessian cannot be inverted, it may be necessary to adjust the r argument to a different number (e.g., try r=4, r=6, or r=8).</p><p>Also, for glmer, the nAGQ argument is used to specify the number of quadrature points. The default value is 7, which should provide sufficient accuracy in the evaluation of the log-likelihood in most cases, but at the expense of speed. Setting this to 1 corresponds to the Laplacian approximation (which is faster, but less accurate). Note that glmer does not allow values of nAGQ &gt; 1 when model=&quot;UM.RS&quot; and method=&quot;ML&quot;, so this value is automatically set to 1 for this model.</p><p>Instead of glmer, R can also use mixed_model from the GLMMadaptive package or glmmTMB from the glmmTMB package for the model fitting, by setting control={&quot;package&quot;: &quot;GLMMadaptive&quot;} or control={&quot;package&quot;: &quot;glmmTMB&quot;}, respectively.</p><p>Information on the progress of the various algorithms can be obtained by setting verbose=True. Since fitting the various models can be computationally expensive, this option is useful to determine how the model fitting is progressing. One can also set verbose to an integer (verbose=2 yields even more information).</p><p>For model=&quot;CM.EL&quot; and measure=&quot;OR&quot;, optimization involves repeated calculation of the density of the non-central hypergeometric distribution. When method=&quot;ML&quot;, this also requires integration over the same density. This is currently implemented in a rather brute-force manner and may not be numerically stable, especially when models with moderators are fitted. Stability can be improved by scaling the moderators in a similar manner (i.e., don&#x27;t use a moderator that is coded 0 and 1, while another uses values in the 1000s). For models with an intercept and moderators, the function actually rescales (non-dummy) variables to z-scores during the model fitting (results are given after back-scaling, so this should be transparent to the user). For models without an intercept, this is not done, so sensitivity analyses are highly recommended here (to ensure that the results do not depend on the scaling of the moderators). Also, if a warning is issued that the standard errors of the fixed effects are unusually small, one should try sensitivity analyses with different optimizers and/or adjusted settings for the hessianCtrl and tau2tol control arguments.</p><p>Finally, R also has (experimental!) support for the measures &quot;RR&quot; (log transformed risk ratios), &quot;RD&quot; (raw risk differences), &quot;PLN&quot; (log transformed proportions) and &quot;PR&quot; (raw proportions) (the first two only for models &quot;UM.FS&quot; and &quot;UM.RS&quot;) by using log and identity links for the binomial models, and an (undocumented) link argument to adjust the link function directly.</p><p>Code for computing the density of the non-central hypergeometric distribution in R comes from the MCMCpack package, which in turn is based on Liao and Rosen (2001).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p>Code for computing the density of the non-central hypergeometric distribution comes from the MCMCpack (<a href="https://cran.r-project.org/package=MCMCpack">https://cran.r-project.org/package=MCMCpack</a>) package, which in turn is based on Liao and Rosen (2001).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Agresti, A. (2002). Categorical data analysis (2nd. ed). Hoboken, NJ: Wiley.</li><li>Bagos, P. G., &amp; Nikolopoulos, G. K. (2009). Mixed-effects Poisson regression models for meta-analysis of follow-up studies with constant or varying durations. The International Journal of Biostatistics, 5(1). <a href="https://doi.org/10.2202/1557-4679.1168">https://doi.org/10.2202/1557-4679.1168</a></li><li>Jackson, D., Law, M., Stijnen, T., Viechtbauer, W., &amp; White, I. R. (2018). A comparison of seven random-effects models for meta-analyses that estimate the summary odds ratio. Statistics in Medicine, 37(7), 1059--1085. <a href="https://doi.org/10.1002/sim.7588">https://doi.org/10.1002/sim.7588</a></li><li>Liao, J. G., &amp; Rosen, O. (2001). Fast and stable algorithms for computing and sampling from the noncentral hypergeometric distribution. American Statistician, 55(4), 366--369. <a href="https://doi.org/10.1198/000313001753272547">https://doi.org/10.1198/000313001753272547</a></li><li>Simmonds, M. C., &amp; Higgins, J. P. T. (2016). A general framework for the use of logistic regression models in meta-analysis. Statistical Methods in Medical Research, 25(6), 2858--2877. <a href="https://doi.org/10.1177/0962280214534409">https://doi.org/10.1177/0962280214534409</a></li><li>Stijnen, T., Hamza, T. H., &amp; Ozdemir, P. (2010). Random effects meta-analysis of event outcome in the framework of the generalized linear mixed model with applications in sparse data. Statistics in Medicine, 29(29), 3046--3067. <a href="https://doi.org/10.1002/sim.4040">https://doi.org/10.1002/sim.4040</a></li><li>Turner, R. M., Omar, R. Z., Yang, M., Goldstein, H., &amp; Thompson, S. G. (2000). A multilevel model framework for meta-analysis of clinical trials with binary outcomes. Statistics in Medicine, 19(24), 3417--3432. <a href="https://doi.org/10.1002/1097-0258(20001230)19:24&lt;3417::aid-sim614&gt;3.0.co;2-l">https://doi.org/10.1002/1097-0258(20001230)19:24&lt;3417::aid-sim614&gt;3.0.co;2-l</a></li><li>van Houwelingen, H. C., Zwinderman, K. H., &amp; Stijnen, T. (1993). A bivariate approach to meta-analysis. Statistics in Medicine, 12(24), 2273--2284. <a href="https://doi.org/10.1002/sim.4780122405">https://doi.org/10.1002/sim.4780122405</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><code>print_rma_glmm</code>: print a model fitted with rma_glmm</li><li><a href="fitstats.html"><code>fitstats</code></a>: log-likelihood, deviance, AIC, BIC and AICc</li><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/rma.glmm.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 3 parts that R wraps in <code>\dontrun{}</code> are marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, transf_ilogit, predict, rma_glmm
import numpy as np
from metafor import rma

dat_bcg = load_dataset("dat.bcg")
### random-effects model using rma.uni() (standard RE model analysis)
print(rma(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, method="ML"))

### random-effects models using rma.glmm() (requires 'lme4' package)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### unconditional model with fixed study effects (the default)
print(rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, model="UM.FS"))

### unconditional model with random study effects
print(rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, model="UM.RS"))

### conditional model with approximate likelihood
print(rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, model="CM.AL"))

### conditional model with exact likelihood
### note: fitting this model may take a bit of time, so be patient
print(rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, model="CM.EL"))
# ---- end of the part not run by default ----
### try some alternative measures
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# Not available in metafor for Python yet: print(rma_glmm(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
# Not available in metafor for Python yet: print(rma_glmm(measure="RD", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
# ---- end of the part not run by default ----
### meta-analysis of proportions
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
dat = load_dataset("dat.debruin2009")

### binomial-normal model (with logit link) = mixed-effects logistic model
res = rma_glmm(measure="PLO", xi="xi", ni="ni", data=dat)
print(predict(res, transf=transf_ilogit))

### binomial-normal model with measure="PLN" (uses a log link)
# Not available in metafor for Python yet: res = rma_glmm(measure="PLN", xi="xi", ni="ni", data=dat)
# Not available in metafor for Python yet: print(predict(res, transf=np.exp))

### binomial-normal model with measure="PR" (uses an identity link)
# Not available in metafor for Python yet: res = rma_glmm(measure="PR", xi="xi", ni="ni", data=dat)
# Not available in metafor for Python yet: print(predict(res))

### binomial-normal model (with probit link) = mixed-effects probit model
# (the link argument: only the logit link is available so far)
# Not available in metafor for Python yet: res = rma_glmm(measure="PLO", xi="xi", ni="ni", data=dat, link="probit")
# Not available in metafor for Python yet: print(predict(res, transf=norm.cdf))

### further link functions that one could consider here
# Not available in metafor for Python yet: res = rma_glmm(measure="PLO", xi="xi", ni="ni", data=dat, link="cauchit")
# Not available in metafor for Python yet: print(predict(res, transf=cauchy.cdf))
# Not available in metafor for Python yet: res = rma_glmm(measure="PLO", xi="xi", ni="ni", data=dat, link="cloglog")
# Not available in metafor for Python yet: print(predict(res, transf=lambda x: 1 - np.exp(-np.exp(x))))
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Random-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.3025 (SE = 0.1549)
tau (square root of estimated tau^2 value):      0.5500
I^2 (total heterogeneity / total variability):   91.23%
H^2 (total variability / sampling variability):  11.40

Test for Heterogeneity:
Q(df = 12) = 163.1649, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7420  0.1780  -4.1694  <.0001  -1.0907  -0.3932  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Unconditional Model with Fixed Study Effects

tau^2 (estimated amount of total heterogeneity): 0.2949
tau (square root of estimated tau^2 value):      0.5430
I^2 (total heterogeneity / total variability):   91.02%
H^2 (total variability / sampling variability):  11.14

Tests for Heterogeneity:
Wld(df = 12) = 163.1649, p-val < .0001
LRT(df = 12) = 176.9544, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7450  0.1756  -4.2436  <.0001  -1.0891  -0.4009  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Unconditional Model with Random Study Effects

tau^2 (estimated amount of total heterogeneity): 0.3198
tau (square root of estimated tau^2 value):      0.5655
I^2 (total heterogeneity / total variability):   91.67%
H^2 (total variability / sampling variability):  12.00

sigma^2 (estimated amount of study level variability): 1.8616
sigma (square root of estimated sigma^2 value):        1.3644

Tests for Heterogeneity:
Wld(df = 12) = 161.1955, p-val < .0001
LRT(df = 12) = 174.1317, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7616  0.1815  -4.1969  <.0001  -1.1172  -0.4059  *** 
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/rma.glmm.html#examples">the examples of the R help page <code>rma.glmm</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Only 38 of the 57 scored cases (67%) are within relative 1e-6, absolute 1e-8 of R; the other 19 are recorded gaps, some very large (see the gap line below). Do not read this as a general match with R. Why the label is not Measured: for the group &quot;rma_glmm fits (UM.FS, UM.RS, CM.AL, CM.EL by OR, IRR, PLO and IRLN; options; errors)&quot;, matched: 38 of 57 recorded R cases and the record lists gaps (see the gap line); for the group &quot;print of rma_glmm fits&quot;, matched: 5 of 8 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_glmm fits&quot;, matched: 16 of 16 recorded R cases; for the group &quot;rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)&quot;, matched: 135 of 136 recorded R cases and the record lists gaps (see the gap line); for the group &quot;print and summary text of rma_glmm fits&quot;, matched: 9 of 12 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma_glmm fits (UM.FS, UM.RS, CM.AL, CM.EL by OR, IRR, PLO and IRLN; options; errors)</dd>
<dt>R reference cases</dt><dd>57</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>38 of the 57 R cases matched, 19 did not; 13 of the 57 are R errors, which Python also raised with the same text in 13; largest relative gap among passing value cases 6.2e-07 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>19 case(s) did not match: 18 with numeric difference beyond the tolerance; 1 with Python stopped where R did not; largest relative gap listed among them 9.6e-04; first ids glmm/OR/UM.FS/ML, glmm/OR/UM.FS/level90, glmm/OR/UM.RS/mod</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>print of rma_glmm fits</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 of the 8 R cases matched, 3 did not; 1 of the 8 are R errors, which Python also raised with the same text in 1 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>3 case(s) did not match: 3 with printed text differs; first ids glmmprint/UM.RS, glmmprint/UM.RS-nomod, glmmprint/CM.EL-nomod</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_glmm fits</dd>
<dt>R reference cases</dt><dd>16</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>16 of the 16 R cases matched, 0 did not; 13 of the 16 are R errors, which Python also raised with the same text in 13 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">13 of the 16 cases are R errors, so 3 compare computed values. Most of these cases are R errors (R itself stops), so few cases compare computed values: do not read the count as method coverage of CM.EL. </p>
<dl class="ev">
<dt>Group</dt><dd>rma_glmm fits and methods (UM.FS, CM.AL, CM.EL)</dd>
<dt>R reference cases</dt><dd>136</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>135 of the 136 R cases matched, 1 did not; 39 of the 136 are R errors, which Python also raised with the same text in 39; largest relative gap among passing value cases 5.5e-05 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>CM.EL: se.tau2 0.16118929765921935 where R gives 0.161211675714032 (1 case).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Not covered: UM.RS, CM with moderators, control options. Names are compared only where the Python result carries names; 30 of the 136 cases are not checked for names. </p>
<dl class="ev">
<dt>Group</dt><dd>print and summary text of rma_glmm fits</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>9 of the 12 R cases matched, 3 did not; 0 of the 12 are R errors, which Python also raised with the same text in 0 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>CM.EL: the Wald-type heterogeneity statistic prints as 163.0895 where R prints 268.4537 by default. The R value is a fault of R&#x27;s numerical Hessian (numDeriv with the setting r=16 that rma.glmm uses takes a step of about 5e-8 for coefficients near zero, and the value changes with the order of the studies, from 177.6 to 275.0); the exact value is 163.0895, and R with hessianCtrl=list(r=4) gives 163.0902. The case is still counted as a difference here because this record compares with R&#x27;s default output; UM.FS summary differs in the last digit (3 cases in all).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_glmm">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.rma_glmm(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/rma.glmm.html"><code>rma.glmm</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/rma.glmm.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rma_glmm.html"><code>rma_glmm</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> rma.glmm(): experimental measures and the glmer() search</p><p class="note-on-r"><strong>Note on R:</strong> rma.glmm(): what the lme4 results depend on</p><p class="note-on-r"><strong>Note on R:</strong> rma.glmm(model=&quot;CM.EL&quot;): standard errors, se.tau2 and QE.Wld are not reproducible in R itself</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/rma.glmm.html"><code>rma.glmm</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/rma.glmm.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>rma.glmm</code>.</p>
<p>R help page: <a href="topics/rma.glmm.html"><code>rma.glmm</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
