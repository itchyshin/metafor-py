```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `confint`

```{raw} html
<p class="rd-title sig-summary">Confidence Intervals for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.confint(</span><span class="sig-l">    x, level=None, fixed=False, random=True, type=None, transf=None,</span><span class="sig-l">    targs=None, control=None, alpha=None, parm=None, digits=None,</span><span class="sig-l">    verbose=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/uni_methods.py#L1390-L1437">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/confint.rma.html"><code>confint.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../examples/rma-reml-confint-predict-bcg.html">REML fit with confidence and prediction intervals</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><div class="note"><p><strong>In plain words.</strong> <code>confint</code> works on a fitted model. For the usual random-effects model it gives confidence intervals for the between-study variance tau^2 and for tau, I^2 and H^2. Worked example: <a href="../examples/rma-reml-confint-predict-bcg.html">random-effects model</a>.</p></div><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: confint.rma.uni(), confint.rma.ls(), confint.rma.mh(), confint.rma.peto(), confint.rma.mv(),
confint.rma.uni.selmodel() and confint.matreg(); confint.rma.glmm() refuses, as in R.

For rma.mv and selection models the variance components are named by keyword (``sigma2=``, ``tau2=``,
``rho=``, ``gamma2=``, ``phi=``, ``delta=``).</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>The methods used to find confidence intervals for these parameters are iterative and require a root-finding algorithm (a translation of R&#x27;s uniroot function).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of type &quot;confint.rma&quot; (a ListRma). It holds either one or two tables (named fixed and random), each with the columns estimate, ci.lb and ci.ub. When obtaining confidence intervals for multiple components, the result is of type &quot;list.confint.rma&quot;, whose parts attribute holds one &quot;confint.rma&quot; result per component. Printing the object shows the formatted results; as_data_frame_confint (and as_data_frame_list_confint) turn the results into a data frame.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p><details class="py-method"><summary><h4 class="py-notes-h rd-method">Arguments of <code>confint.rma.mv</code> (used when x is an rma_mv fit; passed through <code>confint</code>)</h4></summary><pre class="py-sig">confint(object, parm=None, level=None, fixed=False, sigma2=None, tau2=None, rho=None, gamma2=None, phi=None, digits=None, transf=None, targs=None, verbose=False, control=None, **ddd)</pre><table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model: an RmaUni, RmaMh, RmaPeto or RmaLs object for confint, an RmaMv object for confint_rma_mv, or an RmaUniSelmodel object for confint_selmodel. The method is not (yet) implemented for RmaGlmm objects.</td></tr><tr data-args="parm" data-r="parm"><td><code>parm</code></td><td><code>parm</code></td><td><code>None</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored (a warning is issued when it is set).</td></tr><tr data-args="fixed" data-r="fixed"><td><code>fixed</code></td><td><code>fixed</code></td><td><code>False</code></td><td>logical to specify whether confidence intervals for the model coefficients should be returned.</td></tr><tr data-args="" data-r="random"><td><em>not an argument of confint</em></td><td><code>random</code></td><td><code>n/a</code></td><td>logical to specify whether a confidence interval for the amount of (residual) heterogeneity should be returned (rma_uni fits).</td></tr><tr data-args="" data-r="type"><td><em>not an argument of confint</em></td><td><code>type</code></td><td><code>n/a</code></td><td>optional character string to specify the method for computing the confidence interval for the amount of (residual) heterogeneity (either &quot;QP&quot;, &quot;GENQ&quot;, &quot;PL&quot;, or &quot;HT&quot;; lower case also works). The values &quot;wald&quot;, &quot;wald.log&quot; and &quot;wald.sqrt&quot; are also accepted.</td></tr><tr data-args="sigma2" data-r="sigma2"><td><code>sigma2</code></td><td><code>sigma2</code></td><td><code>None</code></td><td>integer to specify for which $\sigma^2$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="tau2" data-r="tau2"><td><code>tau2</code></td><td><code>tau2</code></td><td><code>None</code></td><td>integer to specify for which $\tau^2$ parameter a confidence interval should be obtained (confint_rma_mv); for confint_selmodel, True requests the interval for $\tau^2$ only.</td></tr><tr data-args="rho" data-r="rho"><td><code>rho</code></td><td><code>rho</code></td><td><code>None</code></td><td>integer to specify for which $\rho$ parameter the confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="gamma2" data-r="gamma2"><td><code>gamma2</code></td><td><code>gamma2</code></td><td><code>None</code></td><td>integer to specify for which $\gamma^2$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="phi" data-r="phi"><td><code>phi</code></td><td><code>phi</code></td><td><code>None</code></td><td>integer to specify for which $\phi$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="" data-r="delta"><td><em>not an argument of confint</em></td><td><code>delta</code></td><td><code>n/a</code></td><td>integer to specify for which $\delta$ parameter a confidence interval should be obtained (confint_selmodel).<br><span class="small">Python: taken by <a href="confint_selmodel.html"><code>confint_selmodel</code></a> (<code>delta</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="alpha"><td><em>not an argument of confint</em></td><td><code>alpha</code></td><td><code>n/a</code></td><td>integer to specify for which $\alpha$ parameter a confidence interval should be obtained (location-scale fits, through confint).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the model coefficients and interval bounds (e.g., transf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the iterative algorithms used to obtain the confidence intervals. See Details.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>control values for the iterative algorithms (a dict). If unspecified, default values are used. See Note.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For confint_rma_mv these may be xlim (search interval for the bounds), extint and time; for confint_selmodel and location-scale fits xlim and extint; for rma_uni fits xlim (search interval for $\tau^2$).</td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of confint</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="confint_selmodel.html"><code>confint_selmodel</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table></details><details class="py-method"><summary><h4 class="py-notes-h rd-method">Arguments of <code>confint.rma.uni.selmodel</code> (used when x is a selection model; passed through <code>confint</code>)</h4></summary><pre class="py-sig">confint(x, parm=None, level=None, fixed=False, tau2=None, delta=None, digits=None, transf=None, targs=None, verbose=False, control=None, **ddd)</pre><table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model: an RmaUni, RmaMh, RmaPeto or RmaLs object for confint, an RmaMv object for confint_rma_mv, or an RmaUniSelmodel object for confint_selmodel. The method is not (yet) implemented for RmaGlmm objects.</td></tr><tr data-args="parm" data-r="parm"><td><code>parm</code></td><td><code>parm</code></td><td><code>None</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored (a warning is issued when it is set).</td></tr><tr data-args="fixed" data-r="fixed"><td><code>fixed</code></td><td><code>fixed</code></td><td><code>False</code></td><td>logical to specify whether confidence intervals for the model coefficients should be returned.</td></tr><tr data-args="" data-r="random"><td><em>not an argument of confint</em></td><td><code>random</code></td><td><code>n/a</code></td><td>logical to specify whether a confidence interval for the amount of (residual) heterogeneity should be returned (rma_uni fits).</td></tr><tr data-args="" data-r="type"><td><em>not an argument of confint</em></td><td><code>type</code></td><td><code>n/a</code></td><td>optional character string to specify the method for computing the confidence interval for the amount of (residual) heterogeneity (either &quot;QP&quot;, &quot;GENQ&quot;, &quot;PL&quot;, or &quot;HT&quot;; lower case also works). The values &quot;wald&quot;, &quot;wald.log&quot; and &quot;wald.sqrt&quot; are also accepted.</td></tr><tr data-args="" data-r="sigma2"><td><em>not an argument of confint</em></td><td><code>sigma2</code></td><td><code>n/a</code></td><td>integer to specify for which $\sigma^2$ parameter a confidence interval should be obtained (confint_rma_mv).<br><span class="small">Python: taken by <a href="confint_rma_mv.html"><code>confint_rma_mv</code></a> (<code>sigma2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="tau2" data-r="tau2"><td><code>tau2</code></td><td><code>tau2</code></td><td><code>None</code></td><td>integer to specify for which $\tau^2$ parameter a confidence interval should be obtained (confint_rma_mv); for confint_selmodel, True requests the interval for $\tau^2$ only.</td></tr><tr data-args="" data-r="rho"><td><em>not an argument of confint</em></td><td><code>rho</code></td><td><code>n/a</code></td><td>integer to specify for which $\rho$ parameter the confidence interval should be obtained (confint_rma_mv).<br><span class="small">Python: taken by <a href="confint_rma_mv.html"><code>confint_rma_mv</code></a> (<code>rho</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="gamma2"><td><em>not an argument of confint</em></td><td><code>gamma2</code></td><td><code>n/a</code></td><td>integer to specify for which $\gamma^2$ parameter a confidence interval should be obtained (confint_rma_mv).<br><span class="small">Python: taken by <a href="confint_rma_mv.html"><code>confint_rma_mv</code></a> (<code>gamma2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="phi"><td><em>not an argument of confint</em></td><td><code>phi</code></td><td><code>n/a</code></td><td>integer to specify for which $\phi$ parameter a confidence interval should be obtained (confint_rma_mv).<br><span class="small">Python: taken by <a href="confint_rma_mv.html"><code>confint_rma_mv</code></a> (<code>phi</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="delta" data-r="delta"><td><code>delta</code></td><td><code>delta</code></td><td><code>None</code></td><td>integer to specify for which $\delta$ parameter a confidence interval should be obtained (confint_selmodel).</td></tr><tr data-args="" data-r="alpha"><td><em>not an argument of confint</em></td><td><code>alpha</code></td><td><code>n/a</code></td><td>integer to specify for which $\alpha$ parameter a confidence interval should be obtained (location-scale fits, through confint).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the model coefficients and interval bounds (e.g., transf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the iterative algorithms used to obtain the confidence intervals. See Details.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>control values for the iterative algorithms (a dict). If unspecified, default values are used. See Note.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For confint_rma_mv these may be xlim (search interval for the bounds), extint and time; for confint_selmodel and location-scale fits xlim and extint; for rma_uni fits xlim (search interval for $\tau^2$).</td></tr></tbody></table></details></div>
```

## Description

```{raw} html
<p>Functions to compute confidence intervals for the model coefficients, variance components, and other parameters in meta-analytic models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
confint(
    x, level=None, fixed=False, random=True, type=None, transf=None,
    targs=None, control=None, alpha=None, parm=None, digits=None,
    verbose=False, **ddd
)
# S3 method for class 'rma.mh'
confint(
    x, level=None, fixed=False, random=True, type=None, transf=None,
    targs=None, control=None, alpha=None, parm=None, digits=None,
    verbose=False, **ddd
)
# S3 method for class 'rma.peto'
confint(
    x, level=None, fixed=False, random=True, type=None, transf=None,
    targs=None, control=None, alpha=None, parm=None, digits=None,
    verbose=False, **ddd
)
# S3 method for class 'rma.glmm'
confint(
    x, level=None, fixed=False, random=True, type=None, transf=None,
    targs=None, control=None, alpha=None, parm=None, digits=None,
    verbose=False, **ddd
)
# S3 method for class 'rma.mv'
confint(
    object, parm=None, level=None, fixed=False, sigma2=None, tau2=None,
    rho=None, gamma2=None, phi=None, digits=None, transf=None, targs=None,
    verbose=False, control=None, **ddd
)
# S3 method for class 'rma.uni.selmodel'
confint(
    x, parm=None, level=None, fixed=False, tau2=None, delta=None, digits=None,
    transf=None, targs=None, verbose=False, control=None, **ddd
)
# S3 method for class 'rma.ls'
confint(
    x, level=None, fixed=False, random=True, type=None, transf=None,
    targs=None, control=None, alpha=None, parm=None, digits=None,
    verbose=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>confint.rma.uni.selmodel: required</code></td><td><strong>Only for <code>confint.rma.uni.selmodel</code>.</strong> a fitted model: an RmaUni, RmaMh, RmaPeto or RmaLs object for confint, an RmaMv object for confint_rma_mv, or an RmaUniSelmodel object for confint_selmodel. The method is not (yet) implemented for RmaGlmm objects.</td></tr><tr data-args="parm" data-r="parm"><td><code>parm</code></td><td><code>parm</code></td><td><code>None</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored (a warning is issued when it is set).</td></tr><tr data-args="fixed" data-r="fixed"><td><code>fixed</code></td><td><code>fixed</code></td><td><code>False</code></td><td>logical to specify whether confidence intervals for the model coefficients should be returned.</td></tr><tr data-args="random" data-r="random"><td><code>random</code></td><td><code>random</code></td><td><code>True</code></td><td>logical to specify whether a confidence interval for the amount of (residual) heterogeneity should be returned (rma_uni fits).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>None</code></td><td>optional character string to specify the method for computing the confidence interval for the amount of (residual) heterogeneity (either &quot;QP&quot;, &quot;GENQ&quot;, &quot;PL&quot;, or &quot;HT&quot;; lower case also works). The values &quot;wald&quot;, &quot;wald.log&quot; and &quot;wald.sqrt&quot; are also accepted.</td></tr><tr data-args="sigma2" data-r="sigma2"><td><code>sigma2</code></td><td><code>sigma2</code></td><td><code>confint.rma.mv: None</code></td><td><strong>Only for <code>confint.rma.mv</code>.</strong> integer to specify for which $\sigma^2$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="tau2" data-r="tau2"><td><code>tau2</code></td><td><code>tau2</code></td><td><code>None</code></td><td>integer to specify for which $\tau^2$ parameter a confidence interval should be obtained (confint_rma_mv); for confint_selmodel, True requests the interval for $\tau^2$ only.</td></tr><tr data-args="rho" data-r="rho"><td><code>rho</code></td><td><code>rho</code></td><td><code>confint.rma.mv: None</code></td><td><strong>Only for <code>confint.rma.mv</code>.</strong> integer to specify for which $\rho$ parameter the confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="gamma2" data-r="gamma2"><td><code>gamma2</code></td><td><code>gamma2</code></td><td><code>confint.rma.mv: None</code></td><td><strong>Only for <code>confint.rma.mv</code>.</strong> integer to specify for which $\gamma^2$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="phi" data-r="phi"><td><code>phi</code></td><td><code>phi</code></td><td><code>confint.rma.mv: None</code></td><td><strong>Only for <code>confint.rma.mv</code>.</strong> integer to specify for which $\phi$ parameter a confidence interval should be obtained (confint_rma_mv).</td></tr><tr data-args="delta" data-r="delta"><td><code>delta</code></td><td><code>delta</code></td><td><code>confint.rma.uni.selmodel: None</code></td><td><strong>Only for <code>confint.rma.uni.selmodel</code>.</strong> integer to specify for which $\delta$ parameter a confidence interval should be obtained (confint_selmodel).</td></tr><tr data-args="alpha" data-r="alpha"><td><code>alpha</code></td><td><code>alpha</code></td><td><code>None</code></td><td>integer to specify for which $\alpha$ parameter a confidence interval should be obtained (location-scale fits, through confint).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the model coefficients and interval bounds (e.g., transf=np.exp). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified under transf.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the iterative algorithms used to obtain the confidence intervals. See Details.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>control values for the iterative algorithms (a dict). If unspecified, default values are used. See Note.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For confint_rma_mv these may be xlim (search interval for the bounds), extint and time; for confint_selmodel and location-scale fits xlim and extint; for rma_uni fits xlim (search interval for $\tau^2$).</td></tr><tr data-args="object" data-r=""><td><code>object</code></td><td><em>not in R</em></td><td><code>confint.rma.mv: required</code></td><td><strong>Python only.</strong> <strong>Only for <code>confint.rma.mv</code>.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>Confidence intervals for the model coefficients can be obtained by setting fixed=True and are simply the usual Wald-type intervals (which are also shown when printing the fitted object).</p><p>For models fitted with rma_uni, a confidence interval for the amount of (residual) heterogeneity (i.e., $\tau^2$) can be obtained by setting random=True (which is the default). The interval is obtained iteratively either via the Q-profile method or via the generalized Q-statistic method (Hartung and Knapp, 2005; Viechtbauer, 2007; Jackson, 2013; Jackson et al., 2014). The latter is automatically used when the model was fitted with method=&quot;GENQ&quot; or method=&quot;GENQM&quot;, the former is used in all other cases. Either method provides an exact confidence interval for $\tau^2$ in random- and mixed-effects models. The square root of the interval bounds is also returned for easier interpretation. Confidence intervals for $I^2$ and $H^2$ are also provided (Higgins &amp; Thompson, 2002). Since $I^2$ and $H^2$ are monotonic transformations of $\tau^2$, the confidence intervals for $I^2$ and $H^2$ are also exact. One can also set type=&quot;PL&quot; to obtain a profile likelihood confidence interval for $\tau^2$ (and corresponding CIs for $I^2$ and $H^2$), which would be more consistent with the use of ML/REML estimation, but is not exact (see Note). For models without moderators (i.e., random-effects models), one can also set type=&quot;HT&quot;, in which case the &#x27;test-based method&#x27; (method III in Higgins &amp; Thompson, 2002) is used to construct confidence intervals for $\tau^2$, $I^2$, and $H^2$ (see also Borenstein et al., 2009, chapter 16). However, note that this method tends to yield confidence intervals that are too narrow when the amount of heterogeneity is large.</p><p>For models fitted with rma_mv (use confint_rma_mv), confidence intervals are obtained by default for all variance and correlation components of the model. Alternatively, one can use the sigma2, tau2, rho, gamma2, or phi arguments to specify for which variance/correlation parameter a confidence interval should be obtained. Only one of these arguments can be used at a time. A single integer is used to specify the number of the parameter. The function provides profile likelihood confidence intervals for these parameters. It is a good idea to examine the corresponding profile likelihood plots (via the profile function) to make sure that the bounds obtained are sensible.</p><p>For selection models obtained with the selmodel function (use confint_selmodel), confidence intervals are obtained by default for $\tau^2$ (for models where this is an estimated parameter) and all selection model parameters. Alternatively, one can choose to obtain a confidence interval only for $\tau^2$ by setting tau2=True or for one of the selection model parameters by specifying its number via the delta argument. The function provides profile likelihood confidence intervals for these parameters. It is a good idea to examine the corresponding profile likelihood plots (via the profile function) to make sure that the bounds obtained are sensible.</p><p>For location-scale models obtained with the rma_uni function, confidence intervals are obtained by default for all scale parameters. Alternatively, one can choose to obtain a confidence interval for one of the scale parameters by specifying its number via the alpha argument. The function provides profile likelihood confidence intervals for these parameters. It is a good idea to examine the corresponding profile likelihood plots (via the profile function) to make sure that the bounds obtained are sensible.</p><p>The methods used to find confidence intervals for these parameters are iterative and require a root-finding algorithm. By default, the desired accuracy (tol) is set equal to the machine epsilon raised to the power 0.25 and the maximum number of iterations (maxiter) to 1000. These values can be adjusted with control={&quot;tol&quot;: value, &quot;maxiter&quot;: value}, but the defaults should be adequate for most purposes. If verbose=True, output is generated on the progress of the iterative algorithms. This is especially useful when model fitting is slow, in which case finding the confidence interval bounds can also take considerable amounts of time.</p><p>When using the root-finding algorithm, one must also set appropriate end points of the interval to be searched for the confidence interval bounds. The function sets some sensible defaults for the end points, but it may happen that the function is only able to determine that a bound is below/above a certain limit (this is indicated in the output accordingly with &lt; or &gt; signs). It can also happen that the model cannot be fitted or does not converge especially at the extremes of the interval to be searched. This will result in missing (NaN) bounds and corresponding warnings. It may then be necessary to adjust the end points manually (see Note).</p><p>Finally, it is also possible that the lower and upper confidence interval bounds for a variance component both fall below zero. Since both bounds then fall outside of the parameter space, the confidence interval then consists of the null/empty set. Alternatively, one could interpret this as a confidence interval with bounds [0,0] or as indicating &#x27;highly/overly homogeneous&#x27; data.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;confint.rma&quot;</code>. The object is a list with either one or two elements (named <code>fixed</code> and <code>random</code>) with the following elements:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>estimate</code></td><td><code>estimate</code></td><td>estimate of the model coefficient, variance/correlation component, or selection model parameter.</td></tr><tr><td><code>ci.lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence interval.</td></tr><tr><td><code>ci.ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence interval.</td></tr></tbody></table><p>When obtaining confidence intervals for multiple components, the object is a list of class <code>&quot;list.confint.rma&quot;</code>, where each element is a <code>&quot;confint.rma&quot;</code> object as described above.</p><p>The results are formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>When computing a CI for $\tau^2$ for rma_uni fits, the estimate of $\tau^2$ will usually fall within the CI bounds provided by the Q-profile method. However, this is not guaranteed. Depending on the method used to estimate $\tau^2$ and the width of the CI, it can happen that the CI does not actually contain the estimate. Using the empirical Bayes or Paule-Mandel estimator of $\tau^2$ when fitting the model (i.e., using method=&quot;EB&quot; or method=&quot;PM&quot;) usually ensures that the estimate of $\tau^2$ falls within the CI (for method=&quot;PMM&quot;, this is guaranteed). When method=&quot;GENQ&quot; was used to fit the model, the corresponding CI obtained via the generalized Q-statistic method also usually contains the estimate of $\tau^2$ (for method=&quot;GENQM&quot;, this is guaranteed). When using ML/REML estimation, the profile likelihood CI (obtained when setting type=&quot;PL&quot;) is guaranteed to contain the estimate of $\tau^2$.</p><p>When computing a CI for $\tau^2$ for rma_uni fits, the end points of the interval to be searched for the CI bounds are [0,100] (or, for the upper bound, ten times the estimate of $\tau^2$, whichever is greater). The upper bound should be large enough for most cases, but can be adjusted with control={&quot;tau2.max&quot;: value} and control={&quot;tau2.min&quot;: value} (the latter adjusts the lower end point). You should only play around with this value if you know what you are doing.</p><p>For rma_mv fits, the function provides profile likelihood CIs for the variance/correlation parameters in the model. For variance components, the lower end point of the interval to be searched is set to 0 and the upper end point to the larger of 10 and 100 times the value of the component. For correlations, the function sets the lower end point to a sensible default depending on the type of variance structure chosen, while the upper end point is set to 1. One can adjust the lower and/or upper end points with control={&quot;vc.min&quot;: value, &quot;vc.max&quot;: value}. Also, the function adjusts the lower/upper end points when the model does not converge at these extremes (the end points are then moved closer to the estimated value of the component). The total number of tries for setting/adjusting the end points in this manner is determined via control={&quot;eptries&quot;: value}, with the default being 10 tries.</p><p>For selection models or location-scale models, the function also sets some sensible defaults for the end points of the interval to be searched for the CI bounds (of the $\tau^2$, $\delta$, and $\alpha$ parameter(s)). One can again adjust the end points and the number of retries (as described above) with control={&quot;vc.min&quot;: value, &quot;vc.max&quot;: value, &quot;eptries&quot;: value}.</p><p>The Q-profile and generalized Q-statistic methods are both exact under the assumptions of the random- and mixed-effects models (i.e., normally distributed observed and true effects and known sampling variances). In practice, these assumptions are usually only approximately true, turning CIs for $\tau^2$ also into approximations. Profile likelihood CIs are not exact by construction and rely on the asymptotic behavior of the likelihood ratio statistic, so they may be inaccurate in small samples, but they are inherently consistent with the use of ML/REML estimation.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Borenstein, M., Hedges, L. V., Higgins, J. P. T., &amp; Rothstein, H. (2009). Introduction to meta-analysis. Chichester, UK: Wiley.</li><li>Hardy, R. J., &amp; Thompson, S. G. (1996). A likelihood approach to meta-analysis with random effects. Statistics in Medicine, 15(6), 619–629. <a href="https://doi.org/10.1002/(sici)1097-0258(19960330)15:6%3C619::aid-sim188%3E3.0.co;2-a">https://doi.org/10.1002/(sici)1097-0258(19960330)15:6%3C619::aid-sim188%3E3.0.co;2-a</a></li><li>Hartung, J., &amp; Knapp, G. (2005). On confidence intervals for the among-group variance in the one-way random effects model with unequal error variances. Journal of Statistical Planning and Inference, 127(1-2), 157–177. <a href="https://doi.org/10.1016/j.jspi.2003.09.032">https://doi.org/10.1016/j.jspi.2003.09.032</a></li><li>Higgins, J. P. T., &amp; Thompson, S. G. (2002). Quantifying heterogeneity in a meta-analysis. Statistics in Medicine, 21(11), 1539–1558. <a href="https://doi.org/10.1002/sim.1186">https://doi.org/10.1002/sim.1186</a></li><li>Jackson, D. (2013). Confidence intervals for the between-study variance in random effects meta-analysis using generalised Cochran heterogeneity statistics. Research Synthesis Methods, 4(3), 220–229. <a href="https://doi.org/10.1186/s12874-016-0219-y">https://doi.org/10.1186/s12874-016-0219-y</a></li><li>Jackson, D., Turner, R., Rhodes, K., &amp; Viechtbauer, W. (2014). Methods for calculating confidence and credible intervals for the residual between-study variance in random effects meta-regression models. BMC Medical Research Methodology, 14, 103. <a href="https://doi.org/10.1186/1471-2288-14-103">https://doi.org/10.1186/1471-2288-14-103</a></li><li>Viechtbauer, W. (2007). Confidence intervals for the amount of heterogeneity in meta-analysis. Statistics in Medicine, 26(1), 37–52. <a href="https://doi.org/10.1002/sim.2514">https://doi.org/10.1002/sim.2514</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697–715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li><li><a href="profile.html"><code>profile</code></a>: profile the (restricted) log-likelihood over a variance or correlation parameter</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/confint.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 2 parts that R wraps in <code>\dontrun{}</code> are marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, profile
import numpy as np
from metafor import escalc, rma, rma_mv, confint

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat, method="REML")

### confidence interval for the total amount of heterogeneity
print(confint(res))

### mixed-effects model with absolute latitude in the model
res = rma("yi", "vi", mods="~ ablat", data=dat)

### confidence interval for the residual amount of heterogeneity
print(confint(res))

### multilevel random-effects model
dk = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk)

### profile plots and confidence intervals for the variance components
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# R: par(mfrow=c(2,1)) (two panels)
profile(res, sigma2=1, steps=40, cline=True)
sav = confint(res, sigma2=1)
print(sav)
# R: abline(v=sav$random[1,2:3], lty="dotted") marks the interval on the profile plot
profile(res, sigma2=2, steps=40, cline=True)
sav = confint(res, sigma2=2)
print(sav)
# ---- end of the part not run by default ----

### multivariate parameterization of the model
res = rma_mv("yi", "vi", random="~ school | district", data=dk)

### profile plots and confidence intervals for the variance component and correlation
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# R: par(mfrow=c(2,1)) (two panels)
profile(res, tau2=1, steps=40, cline=True)
sav = confint(res, tau2=1)
print(sav)
# R: abline(v=sav$random[1,2:3], lty="dotted") marks the interval on the profile plot
profile(res, rho=1, steps=40, cline=True)
sav = confint(res, rho=1)
print(sav)
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 


       estimate   ci.lb   ci.ub 
tau^2    0.0764  0.0167  0.7849 
tau      0.2763  0.1292  0.8859 
I^2(%)  68.3931 32.1080 95.6976 
H^2      3.1639  1.4729 23.2428 


          estimate  ci.lb  ci.ub 
sigma^2.1   0.0651 0.0222 0.2072 
sigma.1     0.2551 0.1491 0.4552 


          estimate  ci.lb  ci.ub 
sigma^2.2   0.0327 0.0163 0.0628 
sigma.2     0.1809 0.1276 0.2507 


      estimate  ci.lb  ci.ub 
tau^2   0.0978 0.0528 0.2398 
tau     0.3127 0.2298 0.4897 


    estimate  ci.lb  ci.ub 
rho   0.6653 0.3282 0.8855
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/confint.rma.html#examples">the examples of the R help page <code>confint.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;confint for variance components (rma_uni, rma_mv, rma_ls, selmodel)&quot;, matched: 87 of 90 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_ls fits (predict, anova, confint, vcov, residuals, rstandard, blup, profile)&quot;, matched: 10 of 15 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)&quot;, matched: 10 of 11 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)</dd>
<dt>R reference cases</dt><dd>1144</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1103 of the 1144 R cases matched, 41 did not; 32 of the 1144 are R errors, which Python also raised with the same text in 32; largest relative gap among passing value cases 3.3e-08 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>sigma() is missing for rma_uni and rma_ls (32 cases). Location-scale fits: se.alpha differs by 8e-7 relative (ML) and 2.5e-5 (REML) (4 cases). vcov(type obs or resid) under na.exclude returns fewer rows than R (2 cases). The na.action argument is accepted although R disregards it (3 cases, a implementation extension).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Names are compared only where the Python result carries names; 363 of the 1144 cases are not checked for names. </p>
<dl class="ev">
<dt>Group</dt><dd>confint for variance components (rma_uni, rma_mv, rma_ls, selmodel)</dd>
<dt>R reference cases</dt><dd>90</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>87 of the 90 R cases matched, 3 did not; 5 of the 90 are R errors, which Python also raised with the same text in 5; largest relative gap among passing value cases 3.1e-11 (closed-form cases) (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>rma_mv UN model, profile-likelihood bounds: 8.0e-6 and 4.2e-5 relative (2 cases). One value case labelled as an error case in the harness (2.0e-9 relative, 1 case).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">confint for rma_glmm, rma_mh and rma_peto, and with transf or targs, is not covered. </p>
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
<dl class="ev">
<dt>Group</dt><dd>result methods of selmodel fits (predict, anova, confint, vcov, residuals, profile)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 11 R cases matched, 1 did not; 0 of the 11 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 4.7e-09 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match: 1 with numeric difference beyond the tolerance; largest relative gap listed among them 1.5e-02; first ids selconfint/bcg-delta1</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.confint(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/confint.rma.html"><code>confint.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/confint.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/confint.html"><code>confint</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/confint.rma.html"><code>confint.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/confint.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>confint.matreg</code>, <code>confint.rma.glmm</code>, <code>confint.rma.ls</code>, <code>confint.rma.mh</code>, <code>confint.rma.mv</code>, <code>confint.rma.peto</code>, <code>confint.rma.uni</code>, <code>confint.rma.uni.selmodel</code>.</p>
<p>R help page: <a href="topics/confint.rma.html"><code>confint.rma</code></a> (translated for Python on this page). Also documented on: <a href="topics/methods.matreg.html"><code>methods.matreg</code></a>.</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
