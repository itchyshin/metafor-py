```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `profile_rma_ls`

```{raw} html
<p class="rd-title sig-summary">Profile Likelihood Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.profile_rma_ls(</span><span class="sig-l">    fitted, alpha=None, xlim=None, ylim=None, steps=20, lltol=0.001,</span><span class="sig-l">    progbar=True, parallel=&quot;no&quot;, ncpus=1, cl=None, plot=False, exp=False, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/profile_ls_methods.py#L39-L123">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html"><code>profile.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: profile.rma.ls().</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, parallel processing is not available yet; these arguments are accepted and ignored.</li><li>Drawing the profiles of several components at once (a result with comps &gt; 1) is not available in Python yet; profile each component separately (e.g., tau2=1, tau2=2, rho=1) and plot each result.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;profile.rma&quot;: a dict keyed with R&#x27;s names (only one of the parameter keys, depending on the parameter that was actually profiled). When several components are profiled, the result is {&quot;parts&quot;: [...], &quot;comps&quot;: n} with one such dict per component. In R, the list is returned invisibly.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="fitted" data-r="fitted"><td><code>fitted</code></td><td><code>fitted</code></td><td><code>required</code></td><td>an object of class &quot;rma.uni&quot;, &quot;rma.mv&quot;, &quot;rma.uni.selmodel&quot;, or &quot;rma.ls&quot;.<br><span class="small">Python: An RmaUni, RmaMv, RmaUniSelmodel or RmaLs object.</span></td></tr><tr data-args="" data-r="x"><td><em>not an argument of profile_rma_ls</em></td><td><code>x</code></td><td><code>n/a</code></td><td>an object of class &quot;profile.rma&quot; (for plot and print).<br><span class="small">Python: The dict returned by the profile functions.</span></td></tr><tr data-args="" data-r="sigma2"><td><em>not an argument of profile_rma_ls</em></td><td><code>sigma2</code></td><td><code>n/a</code></td><td>optional integer to specify for which σ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="tau2"><td><em>not an argument of profile_rma_ls</em></td><td><code>tau2</code></td><td><code>n/a</code></td><td>optional integer to specify for which τ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv and selection models (for selection models: tau2=True profiles only τ²).</span><br><span class="small">Python: taken by <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>tau2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="rho"><td><em>not an argument of profile_rma_ls</em></td><td><code>rho</code></td><td><code>n/a</code></td><td>optional integer to specify for which ρ parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="gamma2"><td><em>not an argument of profile_rma_ls</em></td><td><code>gamma2</code></td><td><code>n/a</code></td><td>optional integer to specify for which γ² parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="phi"><td><em>not an argument of profile_rma_ls</em></td><td><code>phi</code></td><td><code>n/a</code></td><td>optional integer to specify for which φ parameter the likelihood should be profiled.<br><span class="small">Python: rma.mv only.</span></td></tr><tr data-args="" data-r="delta"><td><em>not an argument of profile_rma_ls</em></td><td><code>delta</code></td><td><code>n/a</code></td><td>optional integer to specify for which δ parameter the likelihood should be profiled.<br><span class="small">Python: Selection models only.</span><br><span class="small">Python: taken by <a href="profile_selmodel.html"><code>profile_selmodel</code></a> (<code>delta</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="alpha" data-r="alpha"><td><code>alpha</code></td><td><code>alpha</code></td><td><code>None</code></td><td>optional integer to specify for which α parameter the likelihood should be profiled.<br><span class="small">Python: Location-scale models only.</span></td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>optional vector to specify the lower and upper limit of the parameter over which the profiling should be done. If unspecified, the function sets these limits automatically.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>optional vector to specify the y-axis limits when plotting the profiled likelihood. If unspecified, the function sets these limits automatically.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>20</code></td><td>number of points between xlim[1] and xlim[2] (inclusive) for which the likelihood should be evaluated (the default is 20). Can also be a numeric vector of length 2 or longer to specify for which parameter values the likelihood should be evaluated (in this case, xlim is automatically set to the range of steps if unspecified).</td></tr><tr data-args="lltol" data-r="lltol"><td><code>lltol</code></td><td><code>lltol</code></td><td><code>0.001</code></td><td>numerical tolerance used when comparing values of the profiled log-likelihood with the log-likelihood of the fitted model (the default is 1e-03).</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>True</code></td><td>logical to specify whether a progress bar should be shown (the default is True).<br><span class="small">Python: Accepted for compatibility; no progress bar is shown.</span></td></tr><tr data-args="parallel" data-r="parallel"><td><code>parallel</code></td><td><code>parallel</code></td><td><code>&quot;no&quot;</code></td><td>character string to specify whether parallel processing should be used (the default is &quot;no&quot;). For parallel processing, set to either &quot;snow&quot; or &quot;multicore&quot;. See Details.<br><span class="small">Python: Accepted but ignored: the profile is always computed in one process; results do not depend on it.</span></td></tr><tr data-args="ncpus" data-r="ncpus"><td><code>ncpus</code></td><td><code>ncpus</code></td><td><code>1</code></td><td>integer to specify the number of processes to use in the parallel processing.<br><span class="small">Python: Accepted but ignored.</span></td></tr><tr data-args="cl" data-r="cl"><td><code>cl</code></td><td><code>cl</code></td><td><code>None</code></td><td>optional cluster to use if parallel=&quot;snow&quot;. If unspecified, a cluster on the local machine is created for the duration of the call.<br><span class="small">Python: Accepted but ignored.</span></td></tr><tr data-args="plot" data-r="plot"><td><code>plot</code></td><td><code>plot</code></td><td><code>False</code></td><td>logical to specify whether the profile plot should be drawn after profiling is finished (the default in R is TRUE).<br><span class="small">Python: Differs from R: the profile functions never draw. Call plot_profile on the result to draw the plot.</span></td></tr><tr data-args="" data-r="pch"><td><em>not an argument of profile_rma_ls</em></td><td><code>pch</code></td><td><code>n/a</code></td><td>plotting symbol to use. By default, a filled circle is used.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>pch</code>, default <code>19</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="refline"><td><em>not an argument of profile_rma_ls</em></td><td><code>refline</code></td><td><code>n/a</code></td><td>logical to specify whether the value of the parameter estimate should be indicated by a dotted vertical line and its log-likelihood value by a dotted horizontal line (the default is True).<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>refline</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="cline"><td><em>not an argument of profile_rma_ls</em></td><td><code>cline</code></td><td><code>n/a</code></td><td>logical to specify whether a horizontal reference line should be added to the plot that indicates the log-likelihood value corresponding to the 95% profile confidence interval (the default is False). Can also be a numeric value between 0 and 100 to specify the confidence interval level.</td></tr><tr data-args="" data-r="xlab"><td><em>not an argument of profile_rma_ls</em></td><td><code>xlab</code></td><td><code>n/a</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>xlab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ylab"><td><em>not an argument of profile_rma_ls</em></td><td><code>ylab</code></td><td><code>n/a</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>ylab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="main"><td><em>not an argument of profile_rma_ls</em></td><td><code>main</code></td><td><code>n/a</code></td><td>title for the plot. If unspecified, the function sets an appropriate title.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>main</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Unknown names raise an error.</span><br><span class="small">Python: also accepted here: <code>sqrt</code> (Profile τ instead of τ² (an option R reads from its ... argument).); <code>refit</code> (A function refit(**vc) / refit(; vc...) that refits the rma.mv model with the given variance-component values.); <code>draw</code> (plot_profile: whether to render the figure (otherwise only the drawing record is built).); <code>ax</code> (plot_profile: an existing matplotlib Axes to draw into.)</span></td></tr><tr data-args="exp" data-r="..."><td><code>exp</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>exp</code>).</strong> Show the likelihood instead of the log-likelihood (an option R reads from its ... argument).</td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of profile_rma_ls</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> plot_profile: whether to render the figure (otherwise only the drawing record is built).<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of profile_rma_ls</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> plot_profile: an existing matplotlib Axes to draw into.<br><span class="small">Python: taken by <a href="plot_profile.html"><code>plot_profile</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (59 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat_long)</code></p><pre class="out">   study group out1  out2      yi     vi 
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
26    13   con   29 17825 -6.4211 0.0345 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 26; method: REML)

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
QE(df = 24) = 5270.3863, p-val &lt; .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 15.5470, p-val &lt; .0001

Model Results:

          estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    -4.0960  0.4529  -9.0432  &lt;.0001  -4.9837  -3.2082  *** 
groupexp   -0.7414  0.1880  -3.9430  &lt;.0001  -1.1099  -0.3729  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>profile for rma_ls</dd>
<dt>R reference cases</dt><dd>10</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>10 of the 10 R cases matched, 0 did not; 1 of the 10 are R errors, which Python also raised with the same text in 1 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/rp); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rp); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rp))</dd>
<dt>Unmatched, measured gap</dt><dd>The default grid for alpha, and the likelihood on it, differ from R&#x27;s by 1.1e-6 to 2.5e-4 relative (the differences the comparison lists for the 3 cases); the grid is derived from the confidence interval of alpha.</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, and the default grid of profile() is set with R&#x27;s qnorm(0.995), bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 442 of its 450 compared cases (441 of 450 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (profile|ls/bcg-mods-scale/alpha=1, profile|ls/bcg-mods-scale/alpha=2, profile|ls/bcg-scale-ablat/alpha=2, profile|sel/bcg-beta/tau2=1, profile|sel/bcg-halfnorm/tau2=1, profile|sel/bcg-logistic/delta=1, profile|sel/hack-negexp/delta=1) and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (442 of 450 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>profile() on rma_ls fits (fits comparison)</dd>
<dt>R reference cases</dt><dd>1</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1 of the 1 R cases matched, 0 did not; 0 of the 1 are R errors, which Python also raised with the same text in 0 (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-fits-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/fits); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/fits); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/fits))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;result methods of rma_ls fits&quot; (15 of 15 cases in all): each case is counted for the function its R call ends in. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the encoder writes R&#x27;s one-column string data frame (the hyp of anova with X =) in the same shape as the package&#x27;s dict, so an equivalent representation is no longer counted as different; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched and 4 to not matched (ls/bcg/optimizer=BFGS, ls/bcg/optimizer=optim, ls/bcg/scale=ablatc/ML, uni/hack/mods); the comparison as a whole then matched 1227 of 1318 cases (1229 before). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 24 cases changed to matched and none to not matched; the comparison as a whole now matches 1251 of its 1318 compared cases (1227 of 1318 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison (1318 cases) was run again, Python side only, on the committed source of local commit 6c4b8e49 (the source of the run of 15 December 2026 plus the later commits of the package, and one change to ranef() for an rma_mv fit: the tables it returns now give R&#x27;s column names pi.lb and pi.ub in their data-frame view, to_dict(); printed text already used them), on a miniconda installation of Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), the rma_mv R-order path on, with the runner, the specification, the stored R results, the comparison and the tolerances unchanged. Two cases changed to matched (mvranef/kon, mvranef/berkey), none to not matched; the comparison as a whole then matched 1253 of its 1318 cases. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1303 of its 1318 compared cases (1253 of 1318 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>profile_rma_ls (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>21</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>21 of the 21 compared R cases matched, 0 did not; 2 of the 21 are R errors, which Python also raised with the same text in 2; first comparison 15 of 21 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script; rerun on 9 December 2026 (1148 of 1238), after the repair of the jitter check of the comparison script, and rerun of the Python side only on 12 December 2026 (1149 of 1238); not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/profmat); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pf); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pf); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pf))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix reruns, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again the same day against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that differed in that rerun are classed in its record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and then differed only by a number that R itself does not reproduce, after the label problem was fixed. On 9 December 2026 the jitter check of the comparison script was repaired after the results were seen (not blind): the check in R now also perturbs the block that the nearest-positive-definite step works on, and only the result of that check was regenerated. In the rerun of the Python side that day, after further fixes to the package, 1148 of 1238 matched: 1 case changed to matched (matreg 1) and none to not matched; the record classes the 90 that differed as 33 differences of the package and 57 R numerical noise. On 12 December 2026, after further fixes to the package, the Python side alone was run again: 1149 of 1238 matched, 3 cases changed to matched (plot_profile 1, confint 2) and 2 to not matched (pls/bcg-scale-ablatc-ML/alpha=1/print, pls/bcg-scale-ablatc-ML/alpha=2); the record classes the 89 that differed as 38 differences of the package and 51 R numerical noise. After the fixes to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched (matreg 5, confint_matreg 2, summary_matreg 1, predict_matreg 2) and none to not matched, and 1159 of 1238 match (79 do not). The 79 that still differ are classed in the record as 35 differences of the package and 44 R numerical noise by the same rule. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 5 cases changed to matched and none to not matched; the comparison as a whole then matched 1164 of 1246 cases (1159 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 9, 12 and 13 December have not been independently verified): the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the 49 &#x27;R noise&#x27; cases of that rerun were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and those runs are tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 15 of 21; the rerun of 13 December matched 14 of 21; the rerun of 15 December matched 14 of 21; the post-fix rerun matched 21 of 21. The counts of changes that follow are against the last earlier run named. 7 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: the counts given here are from the rerun of 17 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 72925641 (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, the default grid of profile() is set with R&#x27;s qnorm(0.995), and the critical value of confint for selmodel uses R&#x27;s qnorm, both bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 1173 of its 1238 compared cases (1164 of 1238 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 61 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1173 of 1238 before; skipped cases and rows not run are not counted). </p>
<p class="note"><strong>Further evidence (no effect on the label above).</strong> A diagnosis of the end points of location-scale (scale model) fits, run on 6 December 2026 with rules written before the run. R&#x27;s own log-likelihood was computed at R&#x27;s end point and at Python&#x27;s, for 25 models from earlier comparisons. For Python, 18 end points equal R&#x27;s, 5 have the same likelihood as R&#x27;s within 1e-10 relative, and 2 are lower than R&#x27;s (1 read as R numerical noise because R&#x27;s own end point loses at least as much under a change of 1e-12 in one input, 1 read as a difference of the package); no Python end point is lower than R&#x27;s by more than 3.6e-10 in log-likelihood. The diagnosis&#x27;s own criterion (no counted case is a difference of the package) is not met, by that one case.</p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (profile_ls, fits_ls_m_profile, profmat_profile_rma_ls) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profile_ls">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.profile_rma_ls(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html"><code>profile.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/profile.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/profile_rma_ls.html"><code>profile_rma_ls</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/profile.rma.html"><code>profile.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/profile.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>profile.rma.ls</code>.</p>
<p>R help page: <a href="topics/profile.rma.html"><code>profile.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
