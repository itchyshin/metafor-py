```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_uni`

```{raw} html
<p class="rd-title sig-summary">Meta-Analysis via Linear (Mixed-Effects) Models</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.rma_uni(</span><span class="sig-l">    yi=None, vi=None, sei=None, weights=None, mods=None, scale=None,</span><span class="sig-l">    measure=&quot;GEN&quot;, data=None, slab=None, subset=None, add=None, to=&quot;only0&quot;,</span><span class="sig-l">    drop00=False, intercept=True, method=&quot;REML&quot;, weighted=True, test=&quot;z&quot;,</span><span class="sig-l">    level=95, btt=None, att=None, tau2=None, verbose=False, digits=None,</span><span class="sig-l">    control=None, na_action=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/rma_uni.py#L1601-L1624">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/rma.uni.html"><code>rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/p1-bcg-metaregression.html">BCG meta-regression</a>, <a href="../examples/rma-reml-confint-predict-bcg.html">REML fit with confidence and prediction intervals</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><div class="note"><p><strong>In plain words.</strong> <code>rma_uni</code> fits a random-effects (or fixed-effect) meta-analysis, or a meta-regression when you give it moderators. You give it effect sizes (<code>yi</code>) and their sampling variances (<code>vi</code>); it returns the pooled effect, its confidence interval and the between-study variance tau^2. Arguments have the same names as in R, with dots changed to underscores (R's <code>var.names</code> is <code>var_names</code> here). Worked examples: <a href="../examples/rma-reml-confint-predict-bcg.html">random-effects model</a> and <a href="../examples/rma-moderators-bcg.html">meta-regression</a>.</p><p>The arguments most people use:</p><table class="ref"><thead><tr><th>Argument</th><th>What it is</th></tr></thead><tbody><tr><td><code>yi</code></td><td>the effect size of each study</td></tr><tr><td><code>vi</code></td><td>the sampling variance of each effect size (or give <code>sei</code>, the standard errors)</td></tr><tr><td><code>method</code></td><td>how the between-study variance is estimated (default <code>"REML"</code>)</td></tr><tr><td><code>mods</code></td><td>moderator columns, for a meta-regression</td></tr><tr><td><code>data</code></td><td>a table holding the columns above, if you pass names</td></tr><tr><td><code>test</code></td><td><code>"z"</code> (default) or <code>"t"</code> for the tests and intervals of the coefficients</td></tr></tbody></table><p>The remaining arguments are advanced options; see the R help.</p></div><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: rma() / rma.uni().  See the module docstring for conventions.

``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
(``subset=[-1]``), or a boolean mask of length k.

Extra keyword arguments (R&#x27;s ``...``): knha, dfs, i2def, r2def, skipr2, outlist, link,
optbeta, alpha, beta, randhet, skiphes, vtype, plus the escalc data arguments
(ai, bi, ci, di, n1i, n2i, x1i, ... ) used when ``yi`` is not given.
``options(na.action)`` is :func:`set_na_action` (an ``na_action`` argument is disregarded with a warning, as in R): &quot;na.omit&quot;, &quot;na.exclude&quot; and &quot;na.pass&quot;
drop studies with missing values (with a warning); &quot;na.fail&quot; stops.  residuals(), fitted(), blup(), hatvalues(),
rstandard(), influence() and the other diagnostics read the option again at the time of their own call, as in R.</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>A log link is used for specifying the relationship between the scale variables and the amount of heterogeneity so that $\tau_i^2$ is guaranteed to be non-negative (R also offers an undocumented argument link=&quot;identity&quot; to use an identity link, but this is more likely to lead to estimation problems; it is not available in Python yet).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>In Python, a built-in quasi-Newton (BFGS) optimizer followed by Newton steps is used; naming another optimizer via control gives a warning and the built-in optimizer is used instead.</li><li>The R control settings hessianCtrl and hesspack (numDeriv, pracma, calculus) are not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An RmaUni object (R class c(&quot;rma.uni&quot;,&quot;rma&quot;)); for location-scale models an RmaLs object (R class c(&quot;rma.ls&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)). Attributes use R&#x27;s names with &#x27;.&#x27; replaced by &#x27;_&#x27; (res.ci_lb); res[&quot;ci.lb&quot;] also works. beta is a 1-D array and vb a p x p array.</p><h4 class="py-notes-h">Examples</h4><p>Column names are passed as strings together with data=, and factor() can be used inside formula strings.</p></div>
```

## Description

```{raw} html
<p>Function to fit meta-analytic equal-, fixed-, and random-effects models and (mixed-effects) meta-regression models using a linear (mixed-effects) model framework. See below and the introduction to the metafor package for more details on these models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

rma_uni(
    yi=None, vi=None, sei=None, weights=None, mods=None, scale=None,
    measure="GEN", data=None, slab=None, subset=None, add=None, to="only0",
    drop00=False, intercept=True, method="REML", weighted=True, test="z",
    level=95, btt=None, att=None, tau2=None, verbose=False, digits=None,
    control=None, na_action=None, **ddd
)
rma(
    yi=None, vi=None, sei=None, weights=None, mods=None, scale=None,
    measure="GEN", data=None, slab=None, subset=None, add=None, to="only0",
    drop00=False, intercept=True, method="REML", weighted=True, test="z",
    level=95, btt=None, att=None, tau2=None, verbose=False, digits=None,
    control=None, na_action=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="yi" data-r="yi"><td><code>yi</code></td><td><code>yi</code></td><td><code>None</code></td><td>Vector of length $k$ with the effect size estimates. See &#x27;Details&#x27;.<br><span class="small">Python: A numeric list or array, the name of a column in data, an escalc result (which also supplies vi and measure), or a formula string such as &quot;yi ~ ablat + year&quot; (then mods is ignored).</span></td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>Vector of length $k$ with the corresponding sampling variances. See &#x27;Details&#x27;.<br><span class="small">Python: A numeric list or array or the name of a column in data. A symmetric matrix is reduced to its diagonal, as in R.</span></td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>Vector of length $k$ with the corresponding standard errors (only relevant when not using vi). See &#x27;Details&#x27;.<br><span class="small">Python: A numeric list or array or the name of a column in data.</span></td></tr><tr data-args="weights" data-r="weights"><td><code>weights</code></td><td><code>weights</code></td><td><code>None</code></td><td>Optional argument to specify a vector of length $k$ with user-defined weights. See &#x27;Details&#x27;.<br><span class="small">Python: A numeric list or array or the name of a column in data.</span></td></tr><tr data-args="" data-r="ai"><td><em>not an argument of rma_uni</em></td><td><code>ai</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="bi"><td><em>not an argument of rma_uni</em></td><td><code>bi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="ci"><td><em>not an argument of rma_uni</em></td><td><code>ci</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="di"><td><em>not an argument of rma_uni</em></td><td><code>di</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="n1i"><td><em>not an argument of rma_uni</em></td><td><code>n1i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="n2i"><td><em>not an argument of rma_uni</em></td><td><code>n2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="x1i"><td><em>not an argument of rma_uni</em></td><td><code>x1i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="x2i"><td><em>not an argument of rma_uni</em></td><td><code>x2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="t1i"><td><em>not an argument of rma_uni</em></td><td><code>t1i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="t2i"><td><em>not an argument of rma_uni</em></td><td><code>t2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="m1i"><td><em>not an argument of rma_uni</em></td><td><code>m1i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="m2i"><td><em>not an argument of rma_uni</em></td><td><code>m2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="sd1i"><td><em>not an argument of rma_uni</em></td><td><code>sd1i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="sd2i"><td><em>not an argument of rma_uni</em></td><td><code>sd2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="xi"><td><em>not an argument of rma_uni</em></td><td><code>xi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="mi"><td><em>not an argument of rma_uni</em></td><td><code>mi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="ri"><td><em>not an argument of rma_uni</em></td><td><code>ri</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="ti"><td><em>not an argument of rma_uni</em></td><td><code>ti</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="fi"><td><em>not an argument of rma_uni</em></td><td><code>fi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="pi"><td><em>not an argument of rma_uni</em></td><td><code>pi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="sdi"><td><em>not an argument of rma_uni</em></td><td><code>sdi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="r2i"><td><em>not an argument of rma_uni</em></td><td><code>r2i</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="mini"><td><em>not an argument of rma_uni</em></td><td><code>mini</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="maxi"><td><em>not an argument of rma_uni</em></td><td><code>maxi</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="" data-r="ni"><td><em>not an argument of rma_uni</em></td><td><code>ni</code></td><td><code>n/a</code></td><td>See below and the documentation of the escalc function for more details.<br><span class="small">Python: Argument (collected by **ddd) and forwarded to escalc() when yi is not given; can be a column name in data.</span></td></tr><tr data-args="mods" data-r="mods"><td><code>mods</code></td><td><code>mods</code></td><td><code>None</code></td><td>Optional argument to include one or more moderators in the model. A single moderator can be given as a vector of length $k$ specifying the values of the moderator. Multiple moderators are specified by giving a matrix with $k$ rows and as many columns as there are moderator variables. Alternatively, a model formula can be used to specify the model. See &#x27;Details&#x27;.<br><span class="small">Python: A vector, a 2-D numpy array (one column per moderator) or a formula string such as &quot;~ ablat + year&quot; evaluated against data.</span></td></tr><tr data-args="scale" data-r="scale"><td><code>scale</code></td><td><code>scale</code></td><td><code>None</code></td><td>Optional argument to include one or more predictors for the scale part in a location-scale model. See &#x27;Details&#x27;.<br><span class="small">Python: Same forms as mods (for example &quot;~ ni100&quot; or &quot;~ 1&quot;); giving it returns an RmaLs object.</span></td></tr><tr data-args="measure" data-r="measure"><td><code>measure</code></td><td><code>measure</code></td><td><code>&quot;GEN&quot;</code></td><td>Character string to specify the type of data supplied to the function. See &#x27;Details&#x27;.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>Optional data frame containing the data supplied to the function.<br><span class="small">Python: A pandas DataFrame, a dict of columns, or an escalc result; column names given as strings are looked up here.</span></td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>Optional vector with labels for the $k$ studies.<br><span class="small">Python: A list or array of labels, or a column name in data.</span></td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td>Optional (logical or numeric) vector to specify the subset of studies that should be used for the analysis.<br><span class="small">Python: A boolean mask, or an integer index array that is 0-based (Python indexing), so R&#x27;s subset=-2 is written as a mask such as np.arange(k) != 1.</span></td></tr><tr data-args="add" data-r="add"><td><code>add</code></td><td><code>add</code></td><td><code>None</code></td><td>See the documentation of the escalc function.</td></tr><tr data-args="to" data-r="to"><td><code>to</code></td><td><code>to</code></td><td><code>&quot;only0&quot;</code></td><td>See the documentation of the escalc function.</td></tr><tr data-args="drop00" data-r="drop00"><td><code>drop00</code></td><td><code>drop00</code></td><td><code>False</code></td><td>See the documentation of the escalc function.</td></tr><tr data-args="intercept" data-r="intercept"><td><code>intercept</code></td><td><code>intercept</code></td><td><code>True</code></td><td>Logical to specify whether an intercept should be added to the model (the default is True). Ignored when mods is a formula.</td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;REML&quot;</code></td><td>Character string to specify whether an equal- or a random-effects model should be fitted. An equal-effects model is fitted when using method=&quot;EE&quot;. A random-effects model is fitted by setting method equal to one of the following: &quot;DL&quot;, &quot;HE&quot; (or &quot;CO&quot;), &quot;HS&quot;, &quot;HSk&quot;, &quot;SJ&quot;, &quot;ML&quot;, &quot;REML&quot;, &quot;EB&quot;, &quot;PM&quot;, &quot;GENQ&quot;, &quot;PMM&quot;, or &quot;GENQM&quot;. The default is &quot;REML&quot;. See &#x27;Details&#x27;.<br><span class="small">Python: A string, or a list of strings that are tried in turn until one converges (see &#x27;Note&#x27;).</span></td></tr><tr data-args="weighted" data-r="weighted"><td><code>weighted</code></td><td><code>weighted</code></td><td><code>True</code></td><td>Logical to specify whether weighted (default) or unweighted estimation should be used to fit the model (the default is True).</td></tr><tr data-args="test" data-r="test"><td><code>test</code></td><td><code>test</code></td><td><code>&quot;z&quot;</code></td><td>Character string to specify how test statistics and confidence intervals for the fixed effects should be computed. By default (test=&quot;z&quot;), Wald-type tests and CIs are obtained, which are based on a standard normal distribution. When test=&quot;t&quot;, a t-distribution is used instead. When test=&quot;knha&quot;, the method by Knapp and Hartung (2003) is used. See &#x27;Details&#x27;.<br><span class="small">Python: Also accepts &quot;hksj&quot; (same as &quot;knha&quot;) and &quot;adhoc&quot;.</span></td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>Numeric value between 0 and 100 to specify the confidence interval level (the default is 95).</td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>Optional vector of indices to specify which coefficients to include in the omnibus test of moderators. Can also be a string to grep for. See &#x27;Details&#x27;.<br><span class="small">Python: Integer indices are 1-based, exactly as in R (btt=[2, 3]); a string is matched against the coefficient names.</span></td></tr><tr data-args="att" data-r="att"><td><code>att</code></td><td><code>att</code></td><td><code>None</code></td><td>Optional vector of indices to specify which scale coefficients to include in the omnibus test. Only relevant for location-scale models. See &#x27;Details&#x27;.<br><span class="small">Python: 1-based indices or a string, as for btt.</span></td></tr><tr data-args="tau2" data-r="tau2"><td><code>tau2</code></td><td><code>tau2</code></td><td><code>None</code></td><td>Optional numeric value to specify the amount of (residual) heterogeneity in a random- or mixed-effects model (instead of estimating it). Useful for sensitivity analyses (e.g., for plotting results as a function of $\tau^2$). If unspecified, the value of $\tau^2$ is estimated from the data.<br><span class="small">Python: A scalar.</span></td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>Logical to specify whether output should be generated on the progress of the model fitting (the default is False). Can also be an integer. Values &gt; 1 generate more verbose output. See &#x27;Note&#x27;.<br><span class="small">Python: Accepted and stored on the fitted object; the progress messages may differ from those printed by R.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is 4.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>Optional list of control values for the iterative estimation algorithms. If unspecified, default values are defined inside the function. See &#x27;Note&#x27;.<br><span class="small">Python: A dict with R&#x27;s names; a dot in a name may be written as an underscore (tau2_init, threshold, maxiter, stepadj, tol, tau2_min, tau2_max, ...). For location-scale models only the default optimizer is available; other optimizer names give a warning.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Additional arguments.<br><span class="small">Python: Accepts the escalc data arguments above and the further arguments knha, dfs, i2def, r2def, skipr2, outlist, link, optbeta, alpha, beta, randhet, skiphes, vtype, onlyo1, addyi, addvi, correct and cutoff. link=&quot;identity&quot; and optbeta/randhet for location-scale models are not available in Python yet. Unknown names are disregarded with a warning.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Not a working argument: a value given here is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot;, as in R, where na.action given to a model-fitting function falls into ... and is disregarded. How studies with missing values are handled is a module option, the counterpart of R&#x27;s options(na.action = ...): set it before fitting with metafor.set_na_action(&quot;na.omit&quot;), &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot; (the default is &quot;na.omit&quot;) and read it with metafor.get_na_action(). The value in force at fit time is stored on the fit as na_action and is the default of the methods that take an na_action keyword.</td></tr></tbody></table>
```

## Details

```{raw} html
<h3 class="rd-sub">Specifying the Data</h3><p>The function can be used in combination with any of the usual effect size measures used in meta-analyses (e.g., log risk ratios, log odds ratios, risk differences, mean differences, standardized mean differences, log transformed ratios of means, raw correlation coefficients, correlation coefficients transformed with Fisher&#x27;s r-to-z transformation), or, more generally, any set of estimates (with corresponding sampling variances) one would like to analyze. Simply specify the estimates via the yi argument and the corresponding sampling variances via the vi argument. Instead of specifying vi, one can specify the standard errors (the square root of the sampling variances) via the sei argument. The escalc function can be used to compute a wide variety of effect size measures (and the corresponding sampling variances) based on various summary statistics. If the estimates were computed with some other software and they are one of the types of measures implemented in escalc, one can use the measure argument to declare what the estimates actually represent (this is for example useful so that plots based on a model object automatically use correct axis labels).</p><p>Note that the second argument of the function is used to specify the sampling variances of the estimates, not the standard errors. So, assuming that the variable with the standard errors is called &#x27;stderrs&#x27;, writing rma(&quot;yi&quot;, &quot;stderrs&quot;, data=dat) would incorrectly pass the standard errors of the estimates to the second argument for the sampling variances, which would yield incorrect results. Instead, rma(&quot;yi&quot;, sei=&quot;stderrs&quot;, data=dat) or rma(dat[&quot;yi&quot;], np.asarray(dat[&quot;stderrs&quot;])**2) would yield correct results.</p><p>Alternatively, the function can automatically calculate the values of a chosen effect size measure (and the corresponding sampling variances) when supplied with the necessary data. The escalc function describes which measures are currently implemented and what data/arguments should then be specified/used. The measure argument should then be set to the desired measure.</p><h3 class="rd-sub">Specifying the Model</h3><p>The function can be used to fit equal-, fixed-, and random-effects models, as well as (mixed-effects) meta-regression models including one or multiple moderators (the difference between the various models is described in detail on the introductory metafor help page).</p><p>Assuming the effect size estimates and corresponding sampling variances are supplied via the yi and vi arguments, an equal-effects model can be fitted with rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=&quot;EE&quot;). Setting method=&quot;FE&quot; fits a fixed-effects model (the interpretation of these models differs despite yielding identical results). Weighted estimation (with inverse-variance weights) is used by default. User-defined weights can be supplied via the weights argument. Unweighted estimation can be used by setting weighted=False (which is the same as setting the weights equal to a constant).</p><p>A random-effects model can be fitted with the same code but setting the method argument to one of the various estimators for the amount of heterogeneity: method=&quot;DL&quot; for the DerSimonian-Laird estimator (DerSimonian &amp; Laird, 1986; Raudenbush, 2009); method=&quot;HE&quot; for the Hedges estimator (Cochran, 1954; Hedges, 1983, 1992); method=&quot;HS&quot; for the Hunter-Schmidt estimator (Hunter &amp; Schmidt, 1990; Viechtbauer et al., 2015); method=&quot;HSk&quot; for the Hunter-Schmidt estimator with a small sample-size correction (Brannick et al., 2019); method=&quot;SJ&quot; for the Sidik-Jonkman estimator (Sidik &amp; Jonkman, 2005b, 2007); method=&quot;ML&quot; for the maximum likelihood estimator (Hardy &amp; Thompson, 1996; Raudenbush, 2009); method=&quot;REML&quot; for the restricted maximum likelihood estimator (Viechtbauer, 2005; Raudenbush, 2009); method=&quot;EB&quot; for the empirical Bayes estimator (Morris, 1983; Berkey et al. 1995); method=&quot;PM&quot; for the Paule-Mandel estimator (Paule &amp; Mandel, 1982; Viechtbauer et al., 2015); method=&quot;GENQ&quot; for the generalized Q-statistic estimator (DerSimonian &amp; Kacker, 2007; Jackson et al., 2014); method=&quot;PMM&quot; for the median-unbiased Paule-Mandel estimator (Viechtbauer, 2021); method=&quot;GENQM&quot; for the median-unbiased generalized Q-statistic estimator (Viechtbauer, 2021).</p><p>For a description of the various estimators, see Brannick et al. (2019), DerSimonian and Kacker (2007), Raudenbush (2009), Veroniki et al. (2016), Viechtbauer (2005), and Viechtbauer et al. (2015). Note that the Hedges estimator is also called the &#x27;variance component estimator&#x27; or &#x27;Cochran estimator&#x27; (hence, one can also use method=&quot;VC&quot; or method=&quot;CO&quot; to choose this estimator), the Sidik-Jonkman estimator is also called the &#x27;model error variance estimator&#x27;, the empirical Bayes estimator is actually identical to the Paule-Mandel estimator (Viechtbauer et al., 2015), and the generalized Q-statistic estimator is a general method-of-moments estimator (DerSimonian &amp; Kacker, 2007) requiring the specification of weights (the HE and DL estimators are just special cases with equal and inverse sampling variance weights, respectively). Finally, the two median-unbiased estimators are versions of the Paule-Mandel and generalized Q-statistic estimators that equate the respective estimating equations not to their expected values, but to the medians of their theoretical distributions (Viechtbauer, 2021).</p><p>One or more moderators can be included in a model via the mods argument. A single moderator can be given as a (row or column) vector of length $k$ specifying the values of the moderator. Multiple moderators are specified by giving an appropriate model matrix (i.e., $X$) with $k$ rows and as many columns as there are moderator variables (e.g., mods=np.column_stack([mod1, mod2, mod3]), where mod1, mod2, and mod3 correspond to the names of the variables for three moderator variables). The intercept is added to the model matrix by default unless intercept=False.</p><p>Alternatively, one can use standard formula syntax to specify the model. In this case, the mods argument should be set equal to a one-sided formula of the form mods=&quot;~ model&quot; (e.g., mods=&quot;~ mod1 + mod2 + mod3&quot;). Interactions, polynomial terms, and factors can be easily added to the model in this manner. When specifying a model formula via the mods argument, the intercept argument is ignored. Instead, the inclusion/exclusion of the intercept is controlled by the specified formula (e.g., mods=&quot;~ 0 + mod1 + mod2 + mod3&quot; or mods=&quot;~ mod1 + mod2 + mod3 - 1&quot; would lead to the removal of the intercept).</p><p>When the effect size estimates and corresponding sampling variances are supplied via the yi and vi (or sei) arguments, one can also specify moderators via the yi argument (e.g., rma(&quot;yi ~ mod1 + mod2 + mod3&quot;, &quot;vi&quot;, data=dat)). In that case, the mods argument is ignored and the inclusion/exclusion of the intercept is again controlled by the specified formula.</p><h3 class="rd-sub">Omnibus Test of Moderators</h3><p>For models including moderators, an omnibus test of all model coefficients is conducted that excludes the intercept (the first coefficient) if it is included in the model. If no intercept is included in the model, then the omnibus test includes all coefficients in the model including the first. Alternatively, one can manually specify the indices of the coefficients to test via the btt (&#x27;betas to test&#x27;) argument (i.e., to test $H_0: \beta_{j \in btt} = 0$, where $\beta_{j \in btt}$ is the set of coefficients to be tested). For example, with btt=[3, 4], only the third and fourth coefficients from the model are included in the test (if an intercept is included in the model, then it corresponds to the first coefficient in the model; the indices are 1-based, as in R). Instead of specifying the coefficient numbers, one can specify a string for btt. In that case, all coefficient names that match the string are used. The omnibus test is called the $Q_M$-test and follows asymptotically a chi-square distribution with $m$ degrees of freedom (with $m$ denoting the number of coefficients tested) under the null hypothesis (that the true value of all coefficients tested is equal to 0).</p><h3 class="rd-sub">Categorical Moderators</h3><p>Categorical moderator variables can be included in the model via the mods argument in the same way that appropriately (dummy) coded categorical variables can be included in linear models. One can either do the dummy coding manually or use a model formula together with factor() to automate the coding (note that string/character variables in a model formula are automatically converted to factors). An example to illustrate these different approaches is provided in the example script.</p><h3 class="rd-sub">Tests and Confidence Intervals</h3><p>By default, tests of individual coefficients in the model (and the corresponding confidence intervals) are based on a standard normal distribution, while the omnibus test is based on a chi-square distribution (see above). As an alternative, one can set test=&quot;t&quot;, in which case tests of individual coefficients and confidence intervals are based on a t-distribution with $k-p$ degrees of freedom, while the omnibus test then uses an F-distribution with $m$ and $k-p$ degrees of freedom (with $k$ denoting the total number of estimates included in the analysis and $p$ the total number of model coefficients including the intercept if it is present). Furthermore, when test=&quot;knha&quot; (or equivalently, test=&quot;hksj&quot;), the method by Hartung (1999), Sidik and Jonkman (2002), and Knapp and Hartung (2003) (the Knapp-Hartung method; also referred to as the Hartung-Knapp-Sidik-Jonkman method) is used, which applies an adjustment to the standard errors of the estimated coefficients (to account for the uncertainty in the estimate of the amount of (residual) heterogeneity) and uses t- and F-distributions as described above. Finally, one can set test=&quot;adhoc&quot;, in which case the Knapp-Hartung method is used, but with the restriction that the adjustment to the standard errors can never result in adjusted standard errors that are smaller than the unadjusted ones (see Jackson et al., 2017, section 4.3).</p><h3 class="rd-sub">Test for (Residual) Heterogeneity</h3><p>A test for (residual) heterogeneity is automatically carried out by the function. Without moderators in the model, this is simply Cochran&#x27;s $Q$-test (Cochran, 1954), which tests whether the variability in the estimates is larger than would be expected based on sampling variability alone. A significant test suggests that the true effects are heterogeneous. When moderators are included in the model, this is the $Q_E$-test for residual heterogeneity, which tests whether the variability in the estimates not accounted for by the moderators included in the model is larger than would be expected based on sampling variability alone.</p><h3 class="rd-sub">Location-Scale Models</h3><p>The function can also be used to fit so-called &#x27;location-scale models&#x27; (Viechtbauer &amp; López-López, 2022). In such models, one can specify not only predictors for the size of the average true effect (i.e., for their &#x27;location&#x27;), but also predictors for the amount of heterogeneity in the true effects (i.e., for their &#x27;scale&#x27;). The model is given by $y_i = \beta_0 + \beta_1 x_{i1} + \beta_2 x_{i2} + \ldots + \beta_{p&#x27;} x_{ip&#x27;} + u_i + \varepsilon_i$, $u_i \sim N(0, \tau_i^2)$, $\varepsilon_i \sim N(0, v_i)$, $\log(\tau_i^2) = \alpha_0 + \alpha_1 z_{i1} + \alpha_2 z_{i2} + \ldots + \alpha_{q&#x27;} z_{iq&#x27;}$, where $x_{i1}, \ldots, x_{ip&#x27;}$ are the values of the $p&#x27;$ predictor variables that may be related to the size of the average true effect (letting $p = p&#x27; + 1$ denote the total number of location coefficients in the model including the model intercept $\beta_0$) and $z_{i1}, \ldots, z_{iq&#x27;}$ are the values of the $q&#x27;$ scale variables that may be related to the amount of heterogeneity in the true effects (letting $q = q&#x27; + 1$ denote the total number of scale coefficients in the model including the model intercept $\alpha_0$). Location variables can be specified via the mods argument as described above (e.g., mods=&quot;~ mod1 + mod2 + mod3&quot;). Scale variables can be specified via the scale argument (e.g., scale=&quot;~ var1 + var2 + var3&quot;). A log link is used for specifying the relationship between the scale variables and the amount of heterogeneity so that $\tau_i^2$ is guaranteed to be non-negative. Estimates of the location and scale coefficients can be obtained either with maximum likelihood (method=&quot;ML&quot;) or restricted maximum likelihood (method=&quot;REML&quot;) estimation. An omnibus test of the scale coefficients is conducted as described above (where the att argument can be used to specify which scale coefficients to include in the test).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;rma.uni&quot;,&quot;rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>estimated coefficients of the model.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>standard errors of the coefficients.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>test statistics of the coefficients.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>vb</code></td><td><code>vb</code></td><td>variance-covariance matrix of the estimated coefficients.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>estimated amount of (residual) heterogeneity. Always 0 when method=&quot;EE&quot;.</td></tr><tr><td><code>se_tau2</code></td><td><code>se.tau2</code></td><td>standard error of the estimated amount of (residual) heterogeneity.</td></tr><tr><td><code>k</code></td><td><code>k</code></td><td>number of studies included in the analysis.</td></tr><tr><td><code>p</code></td><td><code>p</code></td><td>number of coefficients in the model (including the intercept).</td></tr><tr><td><code>m</code></td><td><code>m</code></td><td>number of coefficients included in the omnibus test of moderators.</td></tr><tr><td><code>QE</code></td><td><code>QE</code></td><td>test statistic of the test for (residual) heterogeneity.</td></tr><tr><td><code>QEp</code></td><td><code>QEp</code></td><td>corresponding p-value.</td></tr><tr><td><code>QM</code></td><td><code>QM</code></td><td>test statistic of the omnibus test of moderators.</td></tr><tr><td><code>QMp</code></td><td><code>QMp</code></td><td>corresponding p-value.</td></tr><tr><td><code>I2</code></td><td><code>I2</code></td><td>value of $I^2$. See print for more details.</td></tr><tr><td><code>H2</code></td><td><code>H2</code></td><td>value of $H^2$. See print for more details.</td></tr><tr><td><code>R2</code></td><td><code>R2</code></td><td>value of $R^2$. See print for more details.</td></tr><tr><td><code>int_only</code></td><td><code>int.only</code></td><td>logical that indicates whether the model is an intercept-only model.</td></tr><tr><td><code>yi, vi, X</code></td><td><code>yi, vi, X</code></td><td>the vector of estimates, the corresponding sampling variances, and the model matrix.</td></tr><tr><td><code>fit_stats</code></td><td><code>fit.stats</code></td><td>the log-likelihood, deviance, AIC, BIC, and AICc values under the unrestricted and restricted likelihood.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>For location-scale models, the object is of class <code>c(&quot;rma.ls&quot;,&quot;rma.uni&quot;,&quot;rma&quot;)</code> and includes the following components in addition to the ones listed above:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>alpha</code></td><td><code>alpha</code></td><td>estimated scale coefficients of the model.</td></tr><tr><td><code>se_alpha</code></td><td><code>se.alpha</code></td><td>standard errors of the coefficients.</td></tr><tr><td><code>zval_alpha</code></td><td><code>zval.alpha</code></td><td>test statistics of the coefficients.</td></tr><tr><td><code>pval_alpha</code></td><td><code>pval.alpha</code></td><td>corresponding p-values.</td></tr><tr><td><code>ci_lb_alpha</code></td><td><code>ci.lb.alpha</code></td><td>lower bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>ci_ub_alpha</code></td><td><code>ci.ub.alpha</code></td><td>upper bound of the confidence intervals for the coefficients.</td></tr><tr><td><code>va</code></td><td><code>va</code></td><td>variance-covariance matrix of the estimated coefficients.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>as above, but now a vector of values.</td></tr><tr><td><code>q</code></td><td><code>q</code></td><td>number of scale coefficients in the model (including the intercept).</td></tr><tr><td><code>QS</code></td><td><code>QS</code></td><td>test statistic of the omnibus test of the scale coefficients.</td></tr><tr><td><code>QSp</code></td><td><code>QSp</code></td><td>corresponding p-value.</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table>
```

## Methods

```{raw} html
<p>The results of the fitted model are formatted and printed with the <code>print</code> function. If fit statistics should also be given, use <code>summary</code> (or use the <code>fitstats</code> function to extract them). Full versus reduced model comparisons in terms of fit statistics and likelihood ratio tests can be obtained with <code>anova</code>. Wald-type tests for sets of model coefficients or linear combinations thereof can be obtained with the same function. Permutation tests for the model coefficient(s) can be obtained with <code>permutest</code>. Tests and confidence intervals based on (cluster) robust methods can be obtained with <code>robust</code>.</p><p>Predicted/fitted values can be obtained with <code>predict</code> and <code>fitted</code>. For best linear unbiased predictions, see <code>blup</code> and <code>ranef</code>.</p><p>The <code>residuals</code>, <code>rstandard</code>, and <code>rstudent</code> functions extract raw and standardized residuals. Additional model diagnostics (e.g., to determine influential studies) can be obtained with the <code>influence</code> function. For models without moderators, leave-one-out diagnostics can also be obtained with <code>leave1out</code>. For models with moderators, variance inflation factors can be obtained with <code>vif</code>.</p><p>A confidence interval for the amount of (residual) heterogeneity in the random/mixed-effects model can be obtained with <code>confint</code>. For location-scale models, <code>confint</code> can provide confidence intervals for the scale coefficients.</p><p>Forest, funnel, radial, L&#x27;Abbé, and Baujat plots can be obtained with <code>forest</code>, <code>funnel</code>, <code>radial</code>, <code>labbe</code>, and <code>baujat</code> (radial and L&#x27;Abbé plots only for models without moderators). The <code>qqnorm</code> function provides normal QQ plots of the standardized residuals. One can also call <code>plot</code> on the fitted model object to obtain various plots at once. For random/mixed-effects models, the <code>profile</code> function can be used to obtain a plot of the (restricted) log-likelihood as a function of $\tau^2$. For location-scale models, <code>profile</code> draws analogous plots based on the scale coefficients. For models with moderators, <code>regplot</code> draws scatter plots / bubble plots, showing the (marginal) relationship between the estimates and a selected moderator from the model.</p><p>Tests for funnel plot asymmetry (which may be indicative of publication bias) can be obtained with <code>ranktest</code> and <code>regtest</code>. For models without moderators, the <code>trimfill</code> method can be used to carry out a trim and fill analysis and <code>hc</code> provides a random-effects model analysis that is more robust to publication bias (based on the method by Henmi &amp; Copas, 2010). The test of &#x27;excess significance&#x27; can be carried out with the <code>tes</code> function. The fail-safe N (based on a file drawer analysis) can be computed using <code>fsn</code>. Selection models can be fitted with the <code>selmodel</code> function.</p><p>For models without moderators, a cumulative meta-analysis (i.e., adding one observation at a time) can be obtained with <code>cumul</code>.</p><p>Other extractor functions include <code>coef</code>, <code>vcov</code>, <code>se</code>, <code>logLik</code>, <code>deviance</code>, <code>AIC</code>, <code>BIC</code>, <code>hatvalues</code>, and <code>weights</code>.</p>
```

## Note

```{raw} html
<p>While the HS, HSk, HE, DL, SJ, and GENQ estimators of $\tau^2$ are based on closed-form solutions, the ML, REML, and EB estimators must be obtained iteratively. For this, the function makes use of the Fisher scoring algorithm, which is robust to poor starting values and usually converges quickly (Harville, 1977; Jennrich &amp; Sampson, 1976). By default, the starting value is set equal to the value of the Hedges (HE) estimator and the algorithm terminates when the change in the estimated value of $\tau^2$ is smaller than $10^{-5}$ from one iteration to the next. The maximum number of iterations is 100 by default (which should be sufficient in most cases).</p><p>A different starting value, threshold, and maximum number of iterations can be specified via the control argument by setting control=dict(tau2_init=value, threshold=value, maxiter=value). The step length of the Fisher scoring algorithm can also be adjusted by a desired factor with control=dict(stepadj=value) (values below 1 will reduce the step length). If the estimate jumps around erratically (or cycles through a few values), decreasing the step length (and increasing the maximum number of iterations) can often help with convergence (e.g., control=dict(stepadj=0.5, maxiter=1000)).</p><p>The PM, PMM, and GENQM estimators also involve iterative root-finding algorithms. By default, the desired accuracy (tol) is set equal to the machine epsilon raised to the power 0.25 and the maximum number of iterations (maxiter) to 100 (as above). The upper bound of the interval searched (tau2.max) is set to the larger of 100 and 10*mad(yi)^2 (i.e., 10 times the squared median absolute deviation of the estimates). These values can be adjusted with control=dict(tol=value, maxiter=value, tau2_max=value).</p><p>All of the heterogeneity estimators except SJ can in principle yield negative estimates for the amount of (residual) heterogeneity. However, negative estimates of $\tau^2$ are outside of the parameter space. For the HS, HSk, HE, DL, and GENQ estimators, negative estimates are therefore truncated to zero. For the ML, REML, and EB estimators, the Fisher scoring algorithm makes use of step halving (Jennrich &amp; Sampson, 1976) to guarantee a non-negative estimate. Finally, for the PM, PMM, and GENQM estimators, the lower bound of the interval searched is set to zero by default. For those brave enough to step into risky territory, there is the option to set the lower bound for all these estimators to some other value besides zero (even a negative one) with control=dict(tau2_min=value), but the lowest value permitted is -min(vi) (to ensure that the marginal variances are always non-negative).</p><p>The Hunter-Schmidt estimator for the amount of heterogeneity is defined in Hunter and Schmidt (1990) only in the context of the random-effects model when analyzing correlation coefficients. A general version of this estimator for random- and mixed-effects models not specific to any particular effect size measure is described in Viechtbauer (2005) and Viechtbauer et al. (2015) and is implemented here.</p><p>The Sidik-Jonkman estimator starts with a crude estimate of $\tau^2$, which is then updated as described in Sidik and Jonkman (2005b, 2007). If, instead of the crude estimate, one wants to use a better a priori estimate, one can do so by passing this value via control=dict(tau2_init=value).</p><p>One can also specify a list of estimators via the method argument (e.g., rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=[&quot;REML&quot;, &quot;DL&quot;])). The various estimators are then applied in turn until one converges. This is mostly useful for simulation studies where an estimator (like the REML estimator) is not guaranteed to converge and one can then substitute one (like the DL estimator) that does not involve iterative methods and is guaranteed to provide an estimate.</p><p>Estimates with non-positive sampling variances are problematic. If a sampling variance is equal to zero, then its weight will be $1/0$ for equal-effects models when using weighted estimation. Switching to unweighted estimation is a possible solution then. For random/mixed-effects models, some estimators of $\tau^2$ are undefined when there is at least one sampling variance equal to zero. Other estimators may work, but it may still be necessary to switch to unweighted model fitting, especially when the estimate of $\tau^2$ converges to zero.</p><p>When including moderators in the model, it is possible that the model matrix is not of full rank (i.e., there is a linear relationship between the moderator variables included in the model). The function automatically tries to reduce the model matrix to full rank by removing redundant predictors, but if this fails the model cannot be fitted and an error will be issued. Deleting (redundant) moderator variables from the model as needed should solve this problem.</p><p>Some general words of caution about the assumptions underlying the models: (1) The sampling variances (i.e., the vi values) are treated as if they are known constants, even though in practice they are usually estimates themselves. This implies that the distributions of the test statistics and corresponding confidence intervals are only exact and have nominal coverage when the within-study sample sizes are large (i.e., when the error in the sampling variance estimates is small). Certain effect size measures (e.g., the arcsine square root transformed risk difference and Fisher&#x27;s r-to-z transformed correlation coefficient) are based on variance stabilizing transformations that also help to make the assumption of known sampling variances much more reasonable. (2) When fitting a mixed/random-effects model, $\tau^2$ is estimated and then treated as a known constant thereafter. This ignores the uncertainty in the estimate of $\tau^2$. As a consequence, the standard errors of the parameter estimates tend to be too small, yielding test statistics that are too large and confidence intervals that are not wide enough. The Knapp and Hartung (2003) adjustment (i.e., using test=&quot;knha&quot;) can be used to counter this problem, yielding test statistics and confidence intervals whose properties are closer to nominal. (3) Most effect size measures do not have exactly normal sampling distributions as assumed under the various models. However, the normal approximation usually becomes more accurate for most measures as the within-study sample sizes increase. Therefore, sufficiently large within-study sample sizes are (usually) needed to be certain that the tests and confidence intervals have nominal levels/coverage. Again, certain measures (e.g., Fisher&#x27;s r-to-z transformed correlation coefficient) may be preferable from this perspective as well.</p><p>For location-scale models, model fitting is done via numerical optimization over the model parameters. Nlminb() is used by default and many other optimizers can be chosen via control (e.g., optim methods, minqa, nloptr, nlm, dfoptim, ucminf, lbfgsb3c, subplex, BBoptim, Rcgmin, Rvmmin, optimParallel; constrOptim, solnp or alabama when link=&quot;identity&quot;).</p><p>Under certain circumstances (e.g., when the amount of heterogeneity is very small for certain combinations of values for the scale variables and scale coefficients), the values of the scale coefficients may try to drift towards minus or plus infinity, which can lead to problems with the optimization. One can impose constraints on the scale coefficients via control=dict(alpha_min=minval, alpha_max=maxval) where minval and maxval are either scalars or vectors of the appropriate length.</p><p>Finally, for location-scale models, the standard errors of the scale coefficients are obtained by inverting the Hessian, which is numerically approximated. This may fail, leading to missing values for the standard errors and hence test statistics, p-values, and confidence interval bounds. Even if the Hessian can be approximated and inverted, the standard errors may be unreasonably large when the likelihood surface is very flat around the estimated scale coefficients. This is more likely to happen when $k$ is small and when the amount of heterogeneity is very small under some conditions as defined by the scale coefficients/variables. Setting constraints on the scale coefficients as described above can also help to mitigate this issue.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Berkey, C. S., Hoaglin, D. C., Mosteller, F., &amp; Colditz, G. A. (1995). A random-effects regression model for meta-analysis. Statistics in Medicine, 14(4), 395-411. <a href="https://doi.org/10.1002/sim.4780140406">https://doi.org/10.1002/sim.4780140406</a></li><li>Brannick, M. T., Potter, S. M., Benitez, B., &amp; Morris, S. B. (2019). Bias and precision of alternate estimators in meta-analysis: Benefits of blending Schmidt-Hunter and Hedges approaches. Organizational Research Methods, 22(2), 490-514. <a href="https://doi.org/10.1177/1094428117741966">https://doi.org/10.1177/1094428117741966</a></li><li>Cochran, W. G. (1954). The combination of estimates from different experiments. Biometrics, 10(1), 101-129. <a href="https://doi.org/10.2307/3001666">https://doi.org/10.2307/3001666</a></li><li>DerSimonian, R., &amp; Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials, 7(3), 177-188. <a href="https://doi.org/10.1016/0197-2456(86)90046-2">https://doi.org/10.1016/0197-2456(86)90046-2</a></li><li>DerSimonian, R., &amp; Kacker, R. (2007). Random-effects model for meta-analysis of clinical trials: An update. Contemporary Clinical Trials, 28(2), 105-114. <a href="https://doi.org/10.1016/j.cct.2006.04.004">https://doi.org/10.1016/j.cct.2006.04.004</a></li><li>Hardy, R. J. &amp; Thompson, S. G. (1996). A likelihood approach to meta-analysis with random effects. Statistics in Medicine, 15(6), 619-629. <a href="https://doi.org/10.1002/(SICI)1097-0258(19960330)15:6&lt;619::AID-SIM188&gt;3.0.CO;2-A">https://doi.org/10.1002/(SICI)1097-0258(19960330)15:6&lt;619::AID-SIM188&gt;3.0.CO;2-A</a></li><li>Hartung, J. (1999). An alternative method for meta-analysis. Biometrical Journal, 41(8), 901-916. <a href="https://doi.org/10.1002/(SICI)1521-4036(199912)41:8&lt;901::AID-BIMJ901&gt;3.0.CO;2-W">https://doi.org/10.1002/(SICI)1521-4036(199912)41:8&lt;901::AID-BIMJ901&gt;3.0.CO;2-W</a></li><li>Harville, D. A. (1977). Maximum likelihood approaches to variance component estimation and to related problems. Journal of the American Statistical Association, 72(358), 320-338. <a href="https://doi.org/10.2307/2286796">https://doi.org/10.2307/2286796</a></li><li>Hedges, L. V. (1983). A random effects model for effect sizes. Psychological Bulletin, 93(2), 388-395. <a href="https://doi.org/10.1037/0033-2909.93.2.388">https://doi.org/10.1037/0033-2909.93.2.388</a></li><li>Hedges, L. V. (1992). Meta-analysis. Journal of Educational Statistics, 17(4), 279-296. <a href="https://doi.org/10.3102/10769986017004279">https://doi.org/10.3102/10769986017004279</a></li><li>Hedges, L. V., &amp; Olkin, I. (1985). Statistical methods for meta-analysis. San Diego, CA: Academic Press.</li><li>Henmi, M., &amp; Copas, J. B. (2010). Confidence intervals for random effects meta-analysis and robustness to publication bias. Statistics in Medicine, 29(29), 2969-2983. <a href="https://doi.org/10.1002/sim.4029">https://doi.org/10.1002/sim.4029</a></li><li>Hunter, J. E., &amp; Schmidt, F. L. (1990). Methods of meta-analysis: Correcting error and bias in research findings. Thousand Oaks, CA: Sage.</li><li>Jackson, D., Turner, R., Rhodes, K. &amp; Viechtbauer, W. (2014). Methods for calculating confidence and credible intervals for the residual between-study variance in random effects meta-regression models. BMC Medical Research Methodology, 14, 103. <a href="https://doi.org/10.1186/1471-2288-14-103">https://doi.org/10.1186/1471-2288-14-103</a></li><li>Jackson, D., Law, M., Rücker, G., &amp; Schwarzer, G. (2017). The Hartung-Knapp modification for random-effects meta-analysis: A useful refinement but are there any residual concerns? Statistics in Medicine, 36(25), 3923-3934. <a href="https://doi.org/10.1002/sim.7411">https://doi.org/10.1002/sim.7411</a></li><li>Jennrich, R. I., &amp; Sampson, P. F. (1976). Newton-Raphson and related algorithms for maximum likelihood variance component estimation. Technometrics, 18(1), 11-17. <a href="https://doi.org/10.2307/1267911">https://doi.org/10.2307/1267911</a></li><li>Knapp, G., &amp; Hartung, J. (2003). Improved tests for a random effects meta-regression with a single covariate. Statistics in Medicine, 22(17), 2693-2710. <a href="https://doi.org/10.1002/sim.1482">https://doi.org/10.1002/sim.1482</a></li><li>Morris, C. N. (1983). Parametric empirical Bayes inference: Theory and applications. Journal of the American Statistical Association, 78(381), 47-55. <a href="https://doi.org/10.2307/2287098">https://doi.org/10.2307/2287098</a></li><li>Paule, R. C., &amp; Mandel, J. (1982). Consensus values and weighting factors. Journal of Research of the National Bureau of Standards, 87(5), 377-385. <a href="https://doi.org/10.6028/jres.087.022">https://doi.org/10.6028/jres.087.022</a></li><li>Raudenbush, S. W. (2009). Analyzing effect sizes: Random effects models. In H. Cooper, L. V. Hedges, &amp; J. C. Valentine (Eds.), The handbook of research synthesis and meta-analysis (2nd ed., pp. 295-315). New York: Russell Sage Foundation.</li><li>Sidik, K. &amp; Jonkman, J. N. (2002). A simple confidence interval for meta-analysis. Statistics in Medicine, 21(21), 3153-3159. <a href="https://doi.org/10.1002/sim.1262">https://doi.org/10.1002/sim.1262</a></li><li>Sidik, K., &amp; Jonkman, J. N. (2005a). A note on variance estimation in random effects meta-regression. Journal of Biopharmaceutical Statistics, 15(5), 823-838. <a href="https://doi.org/10.1081/BIP-200067915">https://doi.org/10.1081/BIP-200067915</a></li><li>Sidik, K., &amp; Jonkman, J. N. (2005b). Simple heterogeneity variance estimation for meta-analysis. Journal of the Royal Statistical Society, Series C, 54(2), 367-384. <a href="https://doi.org/10.1111/j.1467-9876.2005.00489.x">https://doi.org/10.1111/j.1467-9876.2005.00489.x</a></li><li>Sidik, K., &amp; Jonkman, J. N. (2007). A comparison of heterogeneity variance estimators in combining results of studies. Statistics in Medicine, 26(9), 1964-1981. <a href="https://doi.org/10.1002/sim.2688">https://doi.org/10.1002/sim.2688</a></li><li>Veroniki, A. A., Jackson, D., Viechtbauer, W., Bender, R., Bowden, J., Knapp, G., Kuss, O., Higgins, J. P., Langan, D., &amp; Salanti, G. (2016). Methods to estimate the between-study variance and its uncertainty in meta-analysis. Research Synthesis Methods, 7(1), 55-79. <a href="https://doi.org/10.1002/jrsm.1164">https://doi.org/10.1002/jrsm.1164</a></li><li>Viechtbauer, W. (2005). Bias and efficiency of meta-analytic variance estimators in the random-effects model. Journal of Educational and Behavioral Statistics, 30(3), 261-293. <a href="https://doi.org/10.3102/10769986030003261">https://doi.org/10.3102/10769986030003261</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Median-unbiased estimators for the amount of heterogeneity in meta-analysis. European Congress of Methodology, Valencia, Spain. <a href="https://www.wvbauer.com/lib/exe/fetch.php/talks:2021_viechtbauer_eam_median_tau2.pdf">https://www.wvbauer.com/lib/exe/fetch.php/talks:2021_viechtbauer_eam_median_tau2.pdf</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697-715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li><li>Viechtbauer, W., López-López, J. A., Sánchez-Meca, J., &amp; Marín-Martínez, F. (2015). A comparison of procedures to test for moderators in mixed-effects meta-regression models. Psychological Methods, 20(3), 360-374. <a href="https://doi.org/10.1037/met0000023">https://doi.org/10.1037/met0000023</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, anova, predict
from metafor import pairmat

dat_bcg = load_dataset("dat.bcg")  # Python: bundled metadat dataset, as a pandas DataFrame

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)  # Python: column names as strings

### fit a random-effects model using the log risk ratios and sampling variances as input
### note: method="REML" is the default, so one could leave this out
print(rma("yi", "vi", data=dat, method="REML"))

### fit a random-effects model using the log risk ratios and standard errors as input
### note: the second argument of rma() is for the *sampling variances*, so we use the
### named argument 'sei' to supply the standard errors to the function
dat["sei"] = np.sqrt(np.asarray(dat["vi"], dtype=float))
print(rma("yi", sei="sei", data=dat))

### fit a random-effects model supplying the 2x2 table cell frequencies to the function
### and requesting that log risk ratios (measure="RR") should be computed based on the data
print(rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat))

### fit a mixed-effects model with two moderators (absolute latitude and publication year)
print(rma("yi", "vi", mods=np.column_stack([dat["ablat"], dat["year"]]), data=dat))  # Python: column_stack for cbind()

### using a model formula to specify the same model
print(rma("yi", "vi", mods="~ ablat + year", data=dat))  # Python: formulas are strings

### using a model formula as part of the yi argument
print(rma("yi ~ ablat + year", "vi", data=dat))

### manual dummy coding of the allocation factor
alloc = np.asarray(dat["alloc"], dtype=object)
dat["alloc_random"] = (alloc == "random").astype(float)  # Python: stored as data columns so the formula can use them
dat["alloc_alternate"] = (alloc == "alternate").astype(float)
dat["alloc_systematic"] = (alloc == "systematic").astype(float)

### test the allocation factor (in the presence of the other moderators)
### note: 'alternate' is the reference level of the allocation factor,
###       since this is the dummy/level we leave out of the model
### note: the intercept is the first coefficient, so with btt=[2, 3] we test
###       coefficients 2 and 3, corresponding to the coefficients for the
###       allocation factor
print(rma("yi", "vi", mods="~ alloc_random + alloc_systematic + year + ablat", data=dat, btt=[2, 3]))  # Python: btt is 1-based as in R

### using a model formula to specify the same model
print(rma("yi", "vi", mods="~ factor(alloc) + year + ablat", data=dat, btt=[2, 3]))

### factor() is not needed as character variables are automatically converted to factors
res = rma("yi", "vi", mods="~ alloc + year + ablat", data=dat, btt=[2, 3])
print(res)

### test all pairwise differences between the 'alloc' levels
print(anova(res, X=pairmat(res, btt="alloc")))  # Python: pairmat takes the model explicitly

### subgrouping versus using a single model with a factor (subgrouping provides
### an estimate of tau^2 within each subgroup, but the number of studies in each
### subgroup is quite small; the model with the allocation factor provides a
### single estimate of tau^2 based on a larger number of studies, but assumes
### that tau^2 is the same within each subgroup)
res_a = rma("yi", "vi", data=dat, subset=(alloc == "alternate"))  # Python: subset is a boolean mask
res_r = rma("yi", "vi", data=dat, subset=(alloc == "random"))
res_s = rma("yi", "vi", data=dat, subset=(alloc == "systematic"))
print(res_a)
print(res_r)
print(res_s)
res = rma("yi", "vi", mods="~ 0 + factor(alloc)", data=dat)
print(res)

############################################################################

### demonstrating that Q_E + Q_M = Q_Total for fixed-effects models
### note: this does not work for random/mixed-effects models, since Q_E and
### Q_Total are calculated under the assumption that tau^2 = 0, while the
### calculation of Q_M incorporates the estimate of tau^2
res = rma("yi", "vi", data=dat, method="FE")
print(res)  # this gives Q_Total
res = rma("yi", "vi", mods="~ ablat + year", data=dat, method="FE")
print(res)  # this gives Q_E and Q_M
print(res.QE + res.QM)

### decomposition of Q_E into subgroup Q-values
res = rma("yi", "vi", mods="~ factor(alloc)", data=dat)
print(res)
res_a = rma("yi", "vi", data=dat, subset=(alloc == "alternate"))
res_r = rma("yi", "vi", data=dat, subset=(alloc == "random"))
res_s = rma("yi", "vi", data=dat, subset=(alloc == "systematic"))
print(res_a.QE)  # Q-value within subgroup "alternate"
print(res_r.QE)  # Q-value within subgroup "random"
print(res_s.QE)  # Q-value within subgroup "systematic"
print(res.QE)
print(res_a.QE + res_r.QE + res_s.QE)

############################################################################

### an example of a location-scale model
dat = load_dataset("dat.bangertdrowns2004")

### fit a standard random-effects model
res = rma("yi", "vi", data=dat)
print(res)

### fit the same model as a location-scale model
res = rma("yi", "vi", scale="~ 1", data=dat)
print(res)

### check that we obtain the same estimate for tau^2
print(predict(res, newscale=1, transf=np.exp))

### add the total sample size (per 100) as a location and scale predictor
dat["ni100"] = np.asarray(dat["ni"], dtype=float) / 100
res = rma("yi", "vi", mods="~ ni100", scale="~ ni100", data=dat)
print(res)

### variables in the location and scale parts can differ
res = rma("yi", "vi", mods="~ ni100 + meta", scale="~ ni100 + imag", data=dat)
print(res)
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (484 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=&quot;REML&quot;))</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, sei=&quot;sei&quot;, data=dat))</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(measure=&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=dat))</code></p><pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, mods=np.column_stack([dat[&quot;ablat&quot;], dat[&quot;year&quot;]]), data=dat))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
.1        -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
.2         0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, mods=&quot;~ ablat + year&quot;, data=dat))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi ~ ablat + year&quot;, &quot;vi&quot;, data=dat))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, mods=&quot;~ alloc_random + alloc_systematic + year + ablat&quot;, data=dat, btt=[2, 3]))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1796 (SE = 0.1425)
tau (square root of estimated tau^2 value):             0.4238
I^2 (residual heterogeneity / unaccounted variability): 73.09%
H^2 (unaccounted variability / sampling variability):   3.72
R^2 (amount of heterogeneity accounted for):            42.67%

Test for Residual Heterogeneity:
QE(df = 8) = 26.2030, p-val = 0.0010

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.3663, p-val = 0.5050

Model Results:

                  estimate       se     zval    pval     ci.lb    ci.ub    
intrcpt           -14.4984  38.3943  -0.3776  0.7057  -89.7498  60.7531    
alloc_random       -0.3421   0.4180  -0.8183  0.4132   -1.1613   0.4772    
alloc_systematic    0.0101   0.4467   0.0226  0.9820   -0.8654   0.8856    
year                0.0075   0.0194   0.3849  0.7003   -0.0306   0.0456    
ablat              -0.0236   0.0132  -1.7816  0.0748   -0.0495   0.0024  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, mods=&quot;~ factor(alloc) + year + ablat&quot;, data=dat, btt=[2, 3]))</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1796 (SE = 0.1425)
tau (square root of estimated tau^2 value):             0.4238
I^2 (residual heterogeneity / unaccounted variability): 73.09%
H^2 (unaccounted variability / sampling variability):   3.72
R^2 (amount of heterogeneity accounted for):            42.67%

Test for Residual Heterogeneity:
QE(df = 8) = 26.2030, p-val = 0.0010

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.3663, p-val = 0.5050

Model Results:

                         estimate       se     zval    pval     ci.lb    ci.ub 
intrcpt                  -14.4984  38.3943  -0.3776  0.7057  -89.7498  60.7531 
factor(alloc)random       -0.3421   0.4180  -0.8183  0.4132   -1.1613   0.4772 
factor(alloc)systematic    0.0101   0.4467   0.0226  0.9820   -0.8654   0.8856 
year                       0.0075   0.0194   0.3849  0.7003   -0.0306   0.0456 
ablat                     -0.0236   0.0132  -1.7816  0.0748   -0.0495   0.0024 
                           
intrcpt                    
factor(alloc)random        
factor(alloc)systematic    
year                       
ablat                    . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1796 (SE = 0.1425)
tau (square root of estimated tau^2 value):             0.4238
I^2 (residual heterogeneity / unaccounted variability): 73.09%
H^2 (unaccounted variability / sampling variability):   3.72
R^2 (amount of heterogeneity accounted for):            42.67%

Test for Residual Heterogeneity:
QE(df = 8) = 26.2030, p-val = 0.0010

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.3663, p-val = 0.5050

Model Results:

                 estimate       se     zval    pval     ci.lb    ci.ub    
intrcpt          -14.4984  38.3943  -0.3776  0.7057  -89.7498  60.7531    
allocrandom       -0.3421   0.4180  -0.8183  0.4132   -1.1613   0.4772    
allocsystematic    0.0101   0.4467   0.0226  0.9820   -0.8654   0.8856    
year               0.0075   0.0194   0.3849  0.7003   -0.0306   0.0456    
ablat             -0.0236   0.0132  -1.7816  0.0748   -0.0495   0.0024  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;)))</code></p><pre class="out">Hypothesis:                                      
1: -allocrandom + allocsystematic = 0 

Results:
   estimate     se   zval   pval   
1:   0.3522 0.3357 1.0489 0.2942   

Test of Hypothesis:
QM(df = 1) = 1.1002, p-val = 0.2942</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_a)</code></p><pre class="out">Random-Effects Model (k = 2; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.1326 (SE = 0.2286)
tau (square root of estimated tau^2 value):      0.3641
I^2 (total heterogeneity / total variability):   82.02%
H^2 (total variability / sampling variability):  5.56

Test for Heterogeneity:
Q(df = 1) = 5.5625, p-val = 0.0183

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.5408  0.2816  -1.9204  0.0548  -1.0927  0.0111  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_r)</code></p><pre class="out">Random-Effects Model (k = 7; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3925 (SE = 0.3029)
tau (square root of estimated tau^2 value):      0.6265
I^2 (total heterogeneity / total variability):   89.93%
H^2 (total variability / sampling variability):  9.93

Test for Heterogeneity:
Q(df = 6) = 110.2133, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.9710  0.2760  -3.5186  0.0004  -1.5118  -0.4301  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_s)</code></p><pre class="out">Random-Effects Model (k = 4; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.4003 (SE = 0.4199)
tau (square root of estimated tau^2 value):      0.6327
I^2 (total heterogeneity / total variability):   86.42%
H^2 (total variability / sampling variability):  7.36

Test for Heterogeneity:
Q(df = 3) = 16.5919, p-val = 0.0009

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.4242  0.3597  -1.1792  0.2383  -1.1293  0.2809    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 1:3):
QM(df = 3) = 15.9842, p-val = 0.0011

Model Results:

                         estimate      se     zval    pval    ci.lb    ci.ub 
factor(alloc)alternate    -0.5180  0.4412  -1.1740  0.2404  -1.3827   0.3468 
factor(alloc)random       -0.9658  0.2672  -3.6138  0.0003  -1.4896  -0.4420 
factor(alloc)systematic   -0.4289  0.3449  -1.2434  0.2137  -1.1050   0.2472 
                             
factor(alloc)alternate       
factor(alloc)random      *** 
factor(alloc)systematic      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Fixed-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.12%
H^2 (total variability / sampling variability):  12.69

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4303  0.0405  -10.6247  &lt;.0001  -0.5097  -0.3509  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Fixed-Effects with Moderators Model (k = 13)

I^2 (residual heterogeneity / unaccounted variability): 64.70%
H^2 (unaccounted variability / sampling variability):   2.83
R^2 (amount of heterogeneity accounted for):            77.67%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 123.9079, p-val &lt; .0001

Model Results:

         estimate       se     zval    pval    ci.lb    ci.ub      
intrcpt   17.1518  10.8321   1.5834  0.1133  -4.0786  38.3822      
ablat     -0.0339   0.0040  -8.4766  &lt;.0001  -0.0417  -0.0260  *** 
year      -0.0085   0.0055  -1.5518  0.1207  -0.0192   0.0022      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.QE + res.QM)</code></p><pre class="out">152.23300808165618</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.7675, p-val = 0.4132

Model Results:

                         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt                   -0.5180  0.4412  -1.1740  0.2404  -1.3827  0.3468    
factor(alloc)random       -0.4478  0.5158  -0.8682  0.3853  -1.4588  0.5632    
factor(alloc)systematic    0.0890  0.5600   0.1590  0.8737  -1.0086  1.1867    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_a.QE)</code></p><pre class="out">5.562513507983851</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_r.QE)</code></p><pre class="out">110.21326117518791</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_s.QE)</code></p><pre class="out">16.59186357953582</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.QE)</code></p><pre class="out">132.3676382627076</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res_a.QE + res_r.QE + res_s.QE)</code></p><pre class="out">132.36763826270757</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Random-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0499 (SE = 0.0197)
tau (square root of estimated tau^2 value):      0.2235
I^2 (total heterogeneity / total variability):   58.37%
H^2 (total variability / sampling variability):  2.40

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val &lt; .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2219  0.0460  4.8209  &lt;.0001  0.1317  0.3122  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Location-Scale Model (k = 48; tau^2 estimator: REML)

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val &lt; .0001

Model Results (Location):

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2219  0.0460  4.8210  &lt;.0001  0.1317  0.3122  *** 

Model Results (Scale):

estimate      se     zval    pval    ci.lb    ci.ub      
 -2.9970  0.4603  -6.5107  &lt;.0001  -3.8992  -2.0948  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newscale=1, transf=np.exp))</code></p><pre class="out">   pred  ci.lb  ci.ub 
 0.0499 0.0203 0.1231 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Location-Scale Model (k = 48; tau^2 estimator: REML)

Test for Residual Heterogeneity:
QE(df = 46) = 95.1352, p-val &lt; .0001

Test of Location Coefficients (coefficient 2):
QM(df = 1) = 7.8268, p-val = 0.0051

Model Results (Location):

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.3017  0.0661   4.5629  &lt;.0001   0.1721   0.4313  *** 
ni100     -0.0553  0.0198  -2.7976  0.0051  -0.0940  -0.0165   ** 

Test of Scale Coefficients (coefficient 2):
QM(df = 1) = 3.1850, p-val = 0.0743

Model Results (Scale):

         estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt   -1.9209  0.6690  -2.8713  0.0041  -3.2321  -0.6097  ** 
ni100     -0.9174  0.5141  -1.7847  0.0743  -1.9250   0.0901   . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Location-Scale Model (k = 46; tau^2 estimator: REML)

Test for Residual Heterogeneity:
QE(df = 43) = 82.2711, p-val = 0.0003

Test of Location Coefficients (coefficients 2:3):
QM(df = 2) = 12.4826, p-val = 0.0019

Model Results (Location):

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.2303  0.0655   3.5166  0.0004   0.1019   0.3586  *** 
ni100     -0.0565  0.0188  -3.0113  0.0026  -0.0933  -0.0197   ** 
meta       0.1469  0.0690   2.1305  0.0331   0.0118   0.2820    * 

Test of Scale Coefficients (coefficients 2:3):
QM(df = 2) = 5.0289, p-val = 0.0809

Model Results (Scale):

         estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt   -2.3456  0.8354  -2.8079  0.0050  -3.9829  -0.7084  ** 
ni100     -0.9995  0.6087  -1.6421  0.1006  -2.1925   0.1935     
imag       2.1258  1.1857   1.7929  0.0730  -0.1981   4.4497   . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 3 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 3 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (3 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma_ls fits (scale formulas, links, optimisers, tests, fixed alpha, errors)</dd>
<dt>R reference cases</dt><dd>50</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>47 of the 50 R cases matched, 3 did not; 8 of the 50 are R errors, which Python also raised with the same text in 8; largest relative gap among passing value cases 3.9e-16 (kind B) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>3 case(s) did not match: 3 with numeric difference beyond the tolerance; largest relative gap listed among them 5.1e-05; first ids ls/bcg/optimizer=optim, ls/bcg/optimizer=Nelder-Mead, ls/bcg/optimizer=BFGS</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>rma_uni fits (16 tau2 estimators, test z/t/knha, moderators, weights, subset, missing values, k = 1 and 2, error paths)</dd>
<dt>R reference cases</dt><dd>359</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>359 of the 359 R cases matched, 0 did not; 45 of the 359 are R errors, which Python also raised with the same text in 45; largest relative gap among passing value cases 3.7e-13 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>print of rma_uni fits (8 methods by 16 models, plus edge cases)</dd>
<dt>R reference cases</dt><dd>132</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>132 of the 132 R cases matched, 0 did not; 0 of the 132 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>print of rma_ls fits</dd>
<dt>R reference cases</dt><dd>5</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 of the 5 R cases matched, 0 did not; 0 of the 5 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 45768da2, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun-merge/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 45768da2 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched (ls/bcg/optimizer=nlm, ls/bcg/optimizer=uobyqa, predict/vcov) and none to not matched; the comparison as a whole now matches 1306 of its 1318 compared cases (1303 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>print and summary text of rma_uni and rma_ls fits</dd>
<dt>R reference cases</dt><dd>64</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>64 of the 64 R cases matched, 0 did not; 0 of the 64 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/mh); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (u-ML-ls|fit, u-ML-ls|ranef, u-ML-ls|vcov, u-REML-ls|fit, u-REML-ls|print, u-REML-ls|summary, u-REML-ls|vcov) and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2336 of 2345 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2343 of 2345 before; skipped cases and rows not run are not counted). The gap sentence of earlier runs of this group no longer applies after the rerun of 20 December 2026 and is replaced (setaside_supersede_p100.json). </p>
<dl class="ev">
<dt>Group</dt><dd>the fitted rma_uni and rma_ls objects (a fixed list of result fields; methods comparison)</dd>
<dt>R reference cases</dt><dd>39</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>39 of the 39 R cases matched, 0 did not; 5 of the 39 are R errors, which Python also raised with the same text in 5; largest relative gap among passing value cases 1.8e-12 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-mh-methods-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/mh); post-fix rerun of 16 December 2026 on the committed source of the package (local commit d4133665, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder cm-el-rerun-16dec/mh); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/mh); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/mh))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 20 per-function groups that replace the group &quot;result methods of rma_uni and rma_ls&quot; (1144 of 1144 cases in all): each case is counted for the function its R call ends in. Names are compared only where the Python result carries names; 34 of the 39 cases are not checked for names. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and 3 to not matched (u-ML-ls|ranef, u-REML-ls|print, u-REML-ls|summary); the comparison as a whole then matched 2335 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 16 December 2026 the Python side alone was run again on the committed source of local commit d4133665 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on; rma_glmm on its lme4-exact arithmetic; the only change of the source against the run of 15 December 2026 is the default Hessian of rma_glmm(model = &quot;CM.EL&quot;, method = &quot;ML&quot;), set by the owner&#x27;s ruling of 16 December 2026), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (g-bcg-CMEL-ML|fit) and none to not matched; the comparison as a whole now matches 2336 of its 2345 compared cases (2335 of 2345 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (u-ML-ls|fit, u-ML-ls|ranef, u-ML-ls|vcov, u-REML-ls|fit, u-REML-ls|print, u-REML-ls|summary, u-REML-ls|vcov) and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2336 of 2345 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 2343 of its 2345 compared cases (2343 of 2345 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>rma (the measure that a fit takes from the data it is given (column names, pandas columns, an escalc object, a subset, an explicit measure) and R&#x27;s size warning; R: rma.uni)</dd>
<dt>R reference cases</dt><dd>90</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>90 of the 90 compared cases matched, 0 did not; first comparison 76 of 90; previous rerun 76 of 90 (first comparison on 6 December 2026 (256 of 283), blind as to the tolerances and the comparison script; first post-fix rerun the same day of the Python side only (258 of 283); second post-fix rerun the same day of the Python side only (283 of 283), against the same stored R results and tolerances, not blind to the fixes, which are the two changes the first comparison itself proposed (R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-measure-attr-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Post-fix rerun, not blind: the first comparison matched 256 of 283 cases (27 did not); a first rerun after two fixes (the width rule of the printed layout, and a copy of the data frame so that its attributes reach a column taken from it) matched 258 of 283 (the two printed-output cases that were known to fail); a second rerun, after two more fixes in the fit functions (the measure and the sample sizes are now read from the attributes of a pandas column, and the measure of the second to fourth outcome column of an escalc object is read from that column&#x27;s own attribute), matched 283 of 283. Each rerun was of the Python side alone, against the same stored R results and the same tolerances. 25 cases changed from not matched to matched in the second rerun (27 against the first comparison) and no case changed from matched to not matched, against either earlier run (regressions: none). The two fixes of the second rerun are the changes that the first comparison itself proposed, so a match after them is not independent evidence of agreement. R and Python numbers are compared from 15-digit text, so agreement is shown to about 1e-13 relative at best. Independent check, with caveats: the verifier&#x27;s own comparator gives 283 of 283 (258 and 256 for the earlier runs) and found no loosening. It could not confirm that the package source stayed unchanged while these runs were made: the runs ended about 05:59 on 6 December 2026, and the source files of rma_uni, rma_mv and rma_glmm had a later modification time (06:00) and checksums that differ from those recorded before the runs, so the result holds for the source as it stood at about 05:58 and cannot be reproduced byte for byte now (the working copy is shared and uncommitted, and was being edited by others). The fixes themselves read correctly against R, but the same two files carry unrelated edits of others, so the change cannot be attributed to these fixes alone; one possible side effect was not tested: in rma_mv a measure read from a pandas column&#x27;s attributes may override a measure the user passed. Fit-measure check: all 112 fit cases match in the second rerun; in the first comparison 25 did not (the measure that a fit takes from the data was not met for a pandas column passed on its own, 11 of 14 cases for rma and 11 of 14 for rma_mv, and for the second to fourth outcome column of an escalc object given as data, 3 of 14). Only dat.assink2016 has effect sizes large enough to trigger R&#x27;s size warning: R warns in four call forms and Python now matches all four. The cutoff argument is barely tested: 3 of its 4 cases hit a fault of R (&quot;object &#x27;addtxt&#x27; not found&quot;) that Python copies with the same text, and the fourth gives no warning. The four cases in which R stops (one with k = 0, three with that internal fault of R) are stopped by the package with the same text. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. </p>
<dl class="ev">
<dt>Group</dt><dd>rma_uni (one non-default value for each of the 50 formal arguments of R&#x27;s rma.uni; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>50</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>50 of the 50 argument rows matched, 0 did not; previous run 48 of 50; 1 of the 50 are rows where R also stops, 1 with the same message as Python (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 50 matched rows of this name, 49 return a result: R&#x27;s own result changes with the argument in 44, it does not in 2 (the row shows only that Python accepts the argument), and in 3 this is not measured. The other 1 is a row where R stops and Python stops with the same message. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 3 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (3 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="ls/bcg/optimizer=optim"><code>ls/bcg/optimizer=optim</code> (group "rma_ls fits (scale formulas, links, optimisers, tests, fixed alpha, errors)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: p100:r1:ls/bcg/optimizer=optim; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/optim/runs.json, made by r1_jitter.py) and the package values at local commit 4465222c (implementation-optim.json). Note: Measured at source local commit 4465222c: 10 values differ from R (largest absolute gap 7.68e-05; tolerance 1e-08 + 1e-06 relative, unchanged). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R&#x27;s own value moves by at least the gap at every failing element: smallest move/gap 2.03 (tightest element pval.alpha[1]: gap 2.52e-06, R moves 5.11e-06). R is never NA at a failing element.</li><li class="setaside-case" data-rule="R1" data-case="ls/bcg/optimizer=Nelder-Mead"><code>ls/bcg/optimizer=Nelder-Mead</code> (group "rma_ls fits (scale formulas, links, optimisers, tests, fixed alpha, errors)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: p100:r1:ls/bcg/optimizer=Nelder-Mead; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/optim/runs.json, made by r1_jitter.py) and the package values at local commit 4465222c (implementation-optim.json). Note: Measured at source local commit 4465222c: 10 values differ from R (largest absolute gap 3.86e-05; tolerance 1e-08 + 1e-06 relative, unchanged). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R&#x27;s own value moves by at least the gap at every failing element: smallest move/gap 5.01 (tightest element zval.alpha[1]: gap 1.53e-05, R moves 7.68e-05). R is never NA at a failing element.</li><li class="setaside-case" data-rule="R1" data-case="ls/bcg/optimizer=BFGS"><code>ls/bcg/optimizer=BFGS</code> (group "rma_ls fits (scale formulas, links, optimisers, tests, fixed alpha, errors)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: p100:r1:ls/bcg/optimizer=BFGS; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/optim/runs.json, made by r1_jitter.py) and the package values at local commit 4465222c (implementation-optim.json). Note: Measured at source local commit 4465222c: 10 values differ from R (largest absolute gap 7.68e-05; tolerance 1e-08 + 1e-06 relative, unchanged). Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R&#x27;s own value moves by at least the gap at every failing element: smallest move/gap 2.03 (tightest element pval.alpha[1]: gap 2.52e-06, R moves 5.11e-06). R is never NA at a failing element.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<p class="note"><strong>Further evidence (no effect on the label above).</strong> A diagnosis of the end points of location-scale (scale model) fits, run on 6 December 2026 with rules written before the run. R&#x27;s own log-likelihood was computed at R&#x27;s end point and at Python&#x27;s, for 25 models from earlier comparisons. For Python, 18 end points equal R&#x27;s, 5 have the same likelihood as R&#x27;s within 1e-10 relative, and 2 are lower than R&#x27;s (1 read as R numerical noise because R&#x27;s own end point loses at least as much under a change of 1e-12 in one input, 1 read as a difference of the package); no Python end point is lower than R&#x27;s by more than 3.6e-10 in log-likelihood. The diagnosis&#x27;s own criterion (no counted case is a difference of the package) is not met, by that one case.</p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (fits_ls, fits_uni, fits_ls_print, methods_print, meth_fit, argsweep_rma_uni_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower); a location-scale model fitted with optimizer = &quot;nlm&quot; runs the translation of R&#x27;s nlm inside the R-order arithmetic of rma_uni (the default on this platform since 19 December 2026); a location-scale model fitted with optimizer = &quot;uobyqa&quot; runs a translation of minqa&#x27;s UOBYQA (minqa 1.2.8) inside the R-order arithmetic of rma_uni (the default on this platform since 20 December 2026; with the opt-out the earlier BFGS and Newton stand-in runs, with a warning). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that rerun (20 December 2026, the comparisons behind the names that became Measured that day), so it does not show which of the switches a given case depends on; rows taken from a separate harness copy (the clubSandwich, vi0, gosh cluster, profile cl, predict vcov and rma_mv dfoptim optimiser rows) were not run with the defaults off and are left out of it. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#fits_ls">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.rma_uni(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/rma.uni.html"><code>rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rma_uni.html"><code>rma_uni</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> rma.uni(tau2=Inf) stops for a model with one coefficient</p><p class="note-on-r"><strong>Note on R:</strong> rma.uni(randhet=TRUE) on a model without a scale part warns and then stops</p><p class="note-on-r"><strong>Note on R:</strong> rma.uni() leaves options(na.action=&quot;na.pass&quot;) set for the session when a formula cannot be evaluated</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/rma.uni.html"><code>rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>rma.uni</code>.</p>
<p>R help page: <a href="topics/rma.uni.html"><code>rma.uni</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
