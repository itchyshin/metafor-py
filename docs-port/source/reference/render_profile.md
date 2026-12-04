```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_profile`

```{raw} html
<p class="rd-title sig-summary">Profile Likelihood Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_profile(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L276-L292">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html"><code>profile.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.profile.rma().  ``x`` is a profile result (dict); with several components either R&#x27;s layout
(list of parts plus &#x27;comps&#x27;) or this version&#x27;s {&quot;parts&quot;: [...], &quot;comps&quot;: n}.</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, parallel processing is not available yet; these arguments are accepted and ignored.</li><li>Drawing the profiles of several components at once (a result with comps &gt; 1) is not available in Python yet; profile each component separately (e.g., tau2=1, tau2=2, rho=1) and plot each result.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;profile.rma&quot;: a dict keyed with R&#x27;s names (only one of the parameter keys, depending on the parameter that was actually profiled). When several components are profiled, the result is {&quot;parts&quot;: [...], &quot;comps&quot;: n} with one such dict per component. In R, the list is returned invisibly.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Functions to profile the (restricted) log-likelihood for objects of class &quot;rma.uni&quot;, &quot;rma.mv&quot;, &quot;rma.uni.selmodel&quot;, and &quot;rma.ls&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
profile(fitted, *args, **kw)
# S3 method for class 'rma.mv'
profile(fitted, *args, **kw)
# S3 method for class 'rma.uni.selmodel'
profile_selmodel(
    fitted, tau2=None, delta=None, xlim=None, ylim=None, steps=20, lltol=0.001,
    progbar=True, parallel="no", ncpus=1, cl=None, plot=False, exp=False, **ddd
)
# S3 method for class 'rma.ls'
profile_rma_ls(
    fitted, alpha=None, xlim=None, ylim=None, steps=20, lltol=0.001,
    progbar=True, parallel="no", ncpus=1, cl=None, plot=False, exp=False, **ddd
)
# S3 method for class 'profile.rma'
render_profile(x)
# S3 method for class 'profile.rma'
plot_profile(
    x, xlim=None, ylim=None, pch=19, xlab=None, ylab=None, main=None,
    refline=True, cline=False, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="fitted"><td><em>not an argument of render_profile</em></td><td><code>fitted</code></td><td><code>n/a</code></td><td>an object of class &quot;rma.uni&quot;, &quot;rma.mv&quot;, &quot;rma.uni.selmodel&quot;, or &quot;rma.ls&quot;.<br><span class="small">Python: An RmaUni, RmaMv, RmaUniSelmodel or RmaLs object.</span><br><span class="small">Python: taken by <a href="profile.html"><code>profile</code></a> (<code>fitted</code>, default <code>required</code>), <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>fitted</code>, default <code>required</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>fitted</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;profile.rma&quot; (for plot and print).<br><span class="small">Python: The dict returned by the profile functions.</span></td></tr><tr data-args="" data-r="sigma2"><td><em>not an argument of render_profile</em></td><td><code>sigma2</code></td><td><code>n/a</code></td><td>optional integer to specify for which σ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="tau2"><td><em>not an argument of render_profile</em></td><td><code>tau2</code></td><td><code>n/a</code></td><td>optional integer to specify for which τ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv and selection models (for selection models: tau2=True profiles only τ²).</span><br><span class="small">Python: taken by <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>tau2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="rho"><td><em>not an argument of render_profile</em></td><td><code>rho</code></td><td><code>n/a</code></td><td>optional integer to specify for which ρ parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="gamma2"><td><em>not an argument of render_profile</em></td><td><code>gamma2</code></td><td><code>n/a</code></td><td>optional integer to specify for which γ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="phi"><td><em>not an argument of render_profile</em></td><td><code>phi</code></td><td><code>n/a</code></td><td>optional integer to specify for which φ parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="delta"><td><em>not an argument of render_profile</em></td><td><code>delta</code></td><td><code>n/a</code></td><td>optional integer to specify for which δ parameter the likelihood should be profiled.<br><span class="small">Python: Selection models only.</span><br><span class="small">Python: taken by <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>delta</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="alpha"><td><em>not an argument of render_profile</em></td><td><code>alpha</code></td><td><code>n/a</code></td><td>optional integer to specify for which α parameter the likelihood should be profiled.<br><span class="small">Python: Location-scale models only.</span><br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>alpha</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="xlim"><td><em>not an argument of render_profile</em></td><td><code>xlim</code></td><td><code>n/a</code></td><td>optional vector to specify the lower and upper limit of the parameter over which the profiling should be done. If unspecified, the function sets these limits automatically.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>xlim</code>, default <code>None</code>), <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>xlim</code>, default <code>None</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>xlim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ylim"><td><em>not an argument of render_profile</em></td><td><code>ylim</code></td><td><code>n/a</code></td><td>optional vector to specify the y-axis limits when plotting the profiled likelihood. If unspecified, the function sets these limits automatically.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>ylim</code>, default <code>None</code>), <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>ylim</code>, default <code>None</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>ylim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="steps"><td><em>not an argument of render_profile</em></td><td><code>steps</code></td><td><code>n/a</code></td><td>number of points between xlim[1] and xlim[2] (inclusive) for which the likelihood should be evaluated (the default is 20). Can also be a numeric vector of length 2 or longer to specify for which parameter values the likelihood should be evaluated (in this case, xlim is automatically set to the range of steps if unspecified).<br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>steps</code>, default <code>20</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>steps</code>, default <code>20</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lltol"><td><em>not an argument of render_profile</em></td><td><code>lltol</code></td><td><code>n/a</code></td><td>numerical tolerance used when comparing values of the profiled log-likelihood with the log-likelihood of the fitted model (the default is 1e-03).<br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>lltol</code>, default <code>0.001</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>lltol</code>, default <code>0.001</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="progbar"><td><em>not an argument of render_profile</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td>logical to specify whether a progress bar should be shown (the default is True).<br><span class="small">Python: Accepted for compatibility; no progress bar is shown.</span><br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>progbar</code>, default <code>True</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>progbar</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="parallel"><td><em>not an argument of render_profile</em></td><td><code>parallel</code></td><td><code>n/a</code></td><td>character string to specify whether parallel processing should be used (the default is &quot;no&quot;). For parallel processing, set to either &quot;snow&quot; or &quot;multicore&quot;. See Details.<br><span class="small">Python: Accepted but ignored: the profile is always computed in one process; results do not depend on it.</span></td></tr><tr data-args="" data-r="ncpus"><td><em>not an argument of render_profile</em></td><td><code>ncpus</code></td><td><code>n/a</code></td><td>integer to specify the number of processes to use in the parallel processing.<br><span class="small">Python: Accepted but ignored.</span><br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>ncpus</code>, default <code>1</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>ncpus</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="cl"><td><em>not an argument of render_profile</em></td><td><code>cl</code></td><td><code>n/a</code></td><td>optional cluster to use if parallel=&quot;snow&quot;. If unspecified, a cluster on the local machine is created for the duration of the call.<br><span class="small">Python: Accepted but ignored.</span><br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>cl</code>, default <code>None</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>cl</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="plot"><td><em>not an argument of render_profile</em></td><td><code>plot</code></td><td><code>n/a</code></td><td>logical to specify whether the profile plot should be drawn after profiling is finished (the default in R is TRUE).<br><span class="small">Python: Differs from R: the profile functions never draw. Call plot_profile on the result to draw the plot.</span></td></tr><tr data-args="" data-r="pch"><td><em>not an argument of render_profile</em></td><td><code>pch</code></td><td><code>n/a</code></td><td>plotting symbol to use. By default, a filled circle is used.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>pch</code>, default <code>19</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="refline"><td><em>not an argument of render_profile</em></td><td><code>refline</code></td><td><code>n/a</code></td><td>logical to specify whether the value of the parameter estimate should be indicated by a dotted vertical line and its log-likelihood value by a dotted horizontal line (the default is True).<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>refline</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="cline"><td><em>not an argument of render_profile</em></td><td><code>cline</code></td><td><code>n/a</code></td><td>logical to specify whether a horizontal reference line should be added to the plot that indicates the log-likelihood value corresponding to the 95% profile confidence interval (the default is False). Can also be a numeric value between 0 and 100 to specify the confidence interval level.</td></tr><tr data-args="" data-r="xlab"><td><em>not an argument of render_profile</em></td><td><code>xlab</code></td><td><code>n/a</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>xlab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ylab"><td><em>not an argument of render_profile</em></td><td><code>ylab</code></td><td><code>n/a</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>ylab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="main"><td><em>not an argument of render_profile</em></td><td><code>main</code></td><td><code>n/a</code></td><td>title for the plot. If unspecified, the function sets an appropriate title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>main</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of render_profile</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Unknown names raise an error.</span></td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of render_profile</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> plot_profile: whether to render the figure (otherwise only the drawing record is built).<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of render_profile</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> plot_profile: an existing matplotlib Axes to draw into.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>exp</code><br><em>not an argument of render_profile</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Show the likelihood instead of the log-likelihood (an option R reads from its ... argument).<br><span class="small">Python: taken by <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a> (<code>exp</code>, default <code>False</code>), <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>exp</code>, default <code>False</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function fixes a particular parameter of the model and then computes the maximized (restricted) log-likelihood over the remaining parameters of the model. By fixing the parameter of interest to a range of values, a profile of the (restricted) log-likelihood is constructed.</p><h3 class="rd-sub">Selecting the Parameter(s) to Profile</h3><p>The parameters that can be profiled depend on the model object:</p><p>For objects of class &quot;rma.uni&quot; obtained with the rma_uni function, the function profiles over τ² (not for equal-effects models).</p><p>For objects of class &quot;rma.mv&quot; obtained with the rma_mv function, profiling is done by default over all variance and correlation components of the model. Alternatively, one can use the sigma2, tau2, rho, gamma2, or phi arguments to specify over which parameter the profiling should be done. Only one of these arguments can be used at a time. A single integer is used to specify the number of the parameter.</p><p>For selection model objects of class &quot;rma.uni.selmodel&quot; obtained with the selmodel function, profiling is done by default over τ² (for models where this is an estimated parameter) and all selection model parameters. Alternatively, one can choose to profile only τ² by setting tau2=True or one can select one of the selection model parameters to profile by specifying its number via the delta argument.</p><p>For location-scale model objects of class &quot;rma.ls&quot; obtained with the rma_uni function, profiling is done by default over all α parameters that are part of the scale model. Alternatively, one can select one of the parameters to profile by specifying its number via the alpha argument.</p><h3 class="rd-sub">Interpreting Profile Likelihood Plots</h3><p>A profile likelihood plot should show a single peak at the corresponding ML/REML estimate. If refline=True (the default), the value of the parameter estimate is indicated by a dotted vertical line and its log-likelihood value by a dotted horizontal line. Hence, the intersection of these two lines should correspond to the peak (assuming that the model was fitted with ML/REML estimation).</p><p>When profiling a variance component (or some other parameter that cannot be negative), the peak may be at zero (if this corresponds to the ML/REML estimate of the parameter). In this case, the profiled log-likelihood should be a monotonically decreasing function of the parameter. Similarly, when profiling a correlation component, the peak may be at -1 or +1.</p><p>If the profiled log-likelihood has multiple peaks, this indicates that the likelihood surface is not unimodal. In such cases, the ML/REML estimate may correspond to a local optimum (when the intersection of the two dotted lines is not at the highest peak).</p><p>If the profile is flat (over the entire parameter space or large portions of it), then this suggests that at least some of the parameters of the model are not identifiable (and the parameter estimates obtained are to some extent arbitrary). See Raue et al. (2009) for some further discussion of parameter identifiability and the use of profile likelihoods to check for this.</p><p>The function checks whether any profiled log-likelihood value is actually larger than the log-likelihood of the fitted model (using a numerical tolerance of lltol). If so, a warning is issued as this might indicate that the optimizer did not identify the actual ML/REML estimate of the parameter profiled.</p><h3 class="rd-sub">Parallel Processing</h3><p>Profiling requires repeatedly refitting the model, which can be slow when k is large and/or the model is complex (the latter especially applies to &quot;rma.mv&quot; objects and also to certain &quot;rma.uni.selmodel&quot; or &quot;rma.ls&quot; objects). On machines with multiple cores, one can try to speed things up by delegating the model fitting to separate worker processes, that is, by setting parallel=&quot;snow&quot; or parallel=&quot;multicore&quot; and ncpus to some value larger than 1.</p><p>plot_profile draws the profile of one parameter.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;profile.rma&quot;</code>. The object is a list (or list of such lists) containing the following components:</p><p>One of the following (depending on the parameter that was actually profiled):</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>sigma2</code></td><td><code>sigma2</code></td><td>values of σ² over which the likelihood was profiled.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>values of τ² over which the likelihood was profiled.</td></tr><tr><td><code>rho</code></td><td><code>rho</code></td><td>values of ρ over which the likelihood was profiled.</td></tr><tr><td><code>gamma2</code></td><td><code>gamma2</code></td><td>values of γ² over which the likelihood was profiled.</td></tr><tr><td><code>phi</code></td><td><code>phi</code></td><td>values of φ over which the likelihood was profiled.</td></tr><tr><td><code>delta</code></td><td><code>delta</code></td><td>values of δ over which the likelihood was profiled.</td></tr><tr><td><code>alpha</code></td><td><code>alpha</code></td><td>values of α over which the likelihood was profiled.</td></tr></tbody></table><p>In addition, the following components are included:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>ll</code></td><td><code>ll</code></td><td>(restricted) log-likelihood values at the corresponding parameter values.</td></tr><tr><td><code>beta</code></td><td><code>beta</code></td><td>a matrix with the estimated model coefficients at the corresponding parameter values.</td></tr><tr><td><code>ci.lb</code></td><td><code>ci.lb</code></td><td>a matrix with the lower confidence interval bounds of the model coefficients at the corresponding parameter values.</td></tr><tr><td><code>ci.ub</code></td><td><code>ci.ub</code></td><td>a matrix with the upper confidence interval bounds of the model coefficients at the corresponding parameter values.</td></tr><tr><td><code>comps, xlim, ylim, method, vc, maxll, I2, H2, warnings</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>Note that the list is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Raue, A., Kreutz, C., Maiwald, T., Bachmann, J., Schilling, M., Klingmuller, U., &amp; Timmer, J. (2009). Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. Bioinformatics, 25(15), 1923--1929. <a href="https://doi.org/10.1093/bioinformatics/btp358">https://doi.org/10.1093/bioinformatics/btp358</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697--715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li><li><a href="confint.html"><code>confint</code></a>: confidence intervals for variance components and coefficients</li><li><a href="plot_profile.html"><code>plot_profile</code></a>: draw a stored profile likelihood</li><li><a href="render_profile.html"><code>render_profile</code></a>: the printed text of a profile likelihood</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/profile.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rma_mv, profile, to_long
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

b = load_dataset("dat.bcg")

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b)

### fit random-effects model using rma.uni()
res = rma("yi", "vi", data=dat)

### profile over tau^2
profile(res, progbar=False)

### adjust xlim
profile(res, progbar=False, xlim=[0, 1])

### specify tau^2 values at which to profile the likelihood
profile(res, progbar=False, steps=list(np.linspace(0, 0.2, 20)) + list(np.arange(0.3, 1.0001, 0.1)))

### change data into long format
dl = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(b), append=False).to_dict()
dl["study"] = np.asarray(dl["study"].as_character())   # Factor columns do not survive np.asarray, use plain arrays

### set levels/labels for group ("con" = control/non-vaccinated, "exp" = experimental/vaccinated)
dl["group"] = np.where(np.asarray(dl["group"].as_character()) == "2", "con", "exp")   # R: factor(group, levels=c(2,1), labels=c("con","exp"))

### calculate log odds and corresponding sampling variances
dat_long = escalc(measure="PLO", xi="out1", mi="out2", data=dl)
print(dat_long)

### fit bivariate random-effects model using rma.mv()
res = rma_mv("yi", "vi", mods="~ group", random="~ group | study", struct="UN", data=dat_long)
print(res)

### profile over tau^2_1, tau^2_2, and rho
### note: for rho, adjust region over which profiling is done ('zoom in' on area around estimate)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
# R: par(mfrow=c(2,2)) (four panels)
profile(res, tau2=1)
profile(res, tau2=2)
profile(res, rho=1, xlim=[0.90, 0.98])
# ---- end of the part not run by default ----

### an example where the peak of the likelihood profile is at 0
dat = escalc(measure="RD", n1i="n1i", n2i="n2i", ai="ai", ci="ci", data=load_dataset("dat.hine1989"))
res = rma("yi", "vi", data=dat)
profile(res, progbar=False)
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


   study group out1  out2      yi     vi 
1      1   exp    4   119 -3.3928 0.2584 
2      1   con   11   128 -2.4541 0.0987 
3      2   exp    6   300 -3.9120 0.1700 
4      2   con   29   274 -2.2458 0.0381 
5      3   exp    3   228 -4.3307 0.3377 
6      3   con   11   209 -2.9444 0.0957 
7      4   exp   62 13536 -5.3860 0.0162 
8      4   con  248 12619 -3.9295 0.0041 
9      5   exp   33  5036 -5.0279 0.0305 
10     5   con   47  5761 -4.8087 0.0215 
11     6   exp  180  1361 -2.0230 0.0063 
12     6   con  372  1079 -1.0649 0.0036 
13     7   exp    8  2537 -5.7593 0.1254 
14     7   con   10   619 -4.1255 0.1016 
15     8   exp  505 87886 -5.1592 0.0020 
16     8   con  499 87892 -5.1713 0.0020 
17     9   exp   29  7470 -5.5514 0.0346 
18     9   con   45  7232 -5.0796 0.0224 
19    10   exp   17  1699 -4.6046 0.0594 
20    10   con   65  1600 -3.2034 0.0160 
21    11   exp  186 50448 -5.6030 0.0054 
22    11   con  141 27197 -5.2621 0.0071 
23    12   exp    5  2493 -6.2118 0.2004 
24    12   con    3  2338 -6.6584 0.3338 
25    13   exp   27 16886 -6.4384 0.0371 
26    13   con   29 17825 -6.4211 0.0345 


Multivariate Meta-Analysis Model (k = 26; method: REML)

Variance Components:

outer factor: study (nlvls = 13)
inner factor: group (nlvls = 2)

            estim    sqrt  k.lvl  fixed  level 
tau^2.1    2.6173  1.6178     13     no    con 
tau^2.2    1.5486  1.2444     13     no    exp 

     rho.con  rho.exp    con  exp 
con        1               -   13 
exp   0.9450        1     no    - 

Test for Residual Heterogeneity:
QE(df = 24) = 5270.3863, p-val < .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 15.5470, p-val < .0001

Model Results:

          estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    -4.0960  0.4529  -9.0432  <.0001  -4.9837  -3.2082  *** 
groupexp   -0.7414  0.1880  -3.9430  <.0001  -1.1099  -0.3729  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html#examples">the examples of the R help page <code>profile.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (5 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_profile(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html"><code>profile.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/profile.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_profile.html"><code>rtext_profile</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/profile.rma.html"><code>profile.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.profile.rma</code>.</p>
<p>R help page: <a href="topics/profile.rma.html"><code>profile.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>profile.rma</code> under Plots / Figures).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
