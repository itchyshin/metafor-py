```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vif`

```{raw} html
<p class="rd-title sig-summary">Variance Inflation Factors for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vif(</span><span class="sig-l">    x, btt=None, att=None, table=False, reestimate=False, sim=False,</span><span class="sig-l">    progbar=True, seed=None, parallel=&quot;no&quot;, ncpus=1, cl=None, digits=None,</span><span class="sig-l">    **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L2797-L3021">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vif.html"><code>vif</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Variance inflation factors for meta-regression models.

Computes (generalized) variance inflation factors for the coefficients of a model with
moderators, to examine multicollinearity among the moderators. R: ``vif()``.

The VIF of coefficient j is Var[b_j] / Var[b&#x27;_j], where b&#x27;_j is the estimate if the other
moderators were not in the model. Its square root is the standard error inflation factor
(SIF). For sets of coefficients that belong together (dummy variables of a factor,
polynomials, splines), pass them via ``btt``: this gives the generalized VIF (GVIF; Fox and
Monette, 1992) and its GSIF = GVIF ** (1 / (2 m)) for m coefficients. Location-scale models
can also be examined for the scale coefficients (``att``).

Parameters
----------
x : RmaUni
    A fitted model with moderators (for a model with one moderator the VIF is always 1).
btt : int, str, list or None, default None
    Indices (or a list of such sets) of the coefficients for which a GVIF is computed; a
    string is matched against the coefficient names. If None, VIFs of the individual
    coefficients are computed.
att : int, str, list or None, default None
    Same as ``btt`` for the scale coefficients of a location-scale model.
table : bool, default False
    Whether to add the VIFs to the coefficient table (only when ``btt``/``att`` is None).
reestimate : bool, default False
    Whether to refit the model when removing the other moderators, which accounts for the
    effect on residual heterogeneity (more accurate, slower). Works for ``rma.uni``,
    ``rma.ls`` and ``rma.mv`` fits. A failed refit gives a missing (G)VIF. For ``rma.mv`` fits
    with known correlation matrices (``R``), the refits use the matrices in the order of the
    levels of the grouping variable, as R does; ``NotImplementedError`` is raised when that
    order cannot be identified from the fit (a matrix with row/column names not in level
    order whose variance component is estimated as zero, or several such matrices).
sim : bool or int, default False
    Whether to simulate the distribution of each (G)VIF under independence by refitting the
    model with randomly permuted moderators (``True`` gives 1000 iterations, an integer of 2
    or more sets the number). Results are stored in ``sim`` and the proportion of simulated
    values at or below the observed (G)VIF in ``prop``. Available for location (``btt``)
    coefficients of ``rma.uni``, ``rma.ls`` and ``rma.mv`` fits (including ``rma.mv`` fits with
    known correlation matrices via ``R``); the scale part raises ``NotImplementedError``.
progbar : bool, default True
    Only relevant for ``sim``.
seed : int or None, default None
    Only relevant for ``sim``.
parallel : {&quot;no&quot;, &quot;snow&quot;, &quot;multicore&quot;}, default &quot;no&quot;
    R&#x27;s choice of parallel back end for the simulation. The simulated data sets are fitted one after the
    other here whatever the value; with a ``seed`` the result is the same as R&#x27;s in every mode, because
    simulation ``l`` starts from ``seed + l``.
ncpus : int, default 1
    Number of processes R would use (checked as in R, not used).
cl : object or None, default None
    R&#x27;s cluster object (accepted, not used).
digits : int or None, default None
    Number of decimal places used when printing.
**ddd
    Further arguments: ``fixed`` and ``intercept`` (bool).

Returns
-------
BiasResult
    Object with attributes ``vif`` (list of dicts with ``spec``, ``coefs``, ``coefname``,
    ``m``, ``vif`` and ``sif``), ``vifs`` (array of the VIF/GVIF values) and ``names``. For
    location-scale models with both parts, ``beta`` and ``alpha`` components are returned.

Notes
-----
There is no firm cutoff for a &quot;large&quot; VIF; values of 5 or 10 are sometimes suggested but are
essentially arbitrary.

References
----------
Fox, J. and Monette, G. (1992). Generalized collinearity diagnostics. Journal of the
American Statistical Association, 87, 178-183.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; mods = np.column_stack([[0.1, 0.5, 0.9, 0.4, 0.3, 0.8, 0.2, 0.7, 0.6, 1.0], np.arange(1.0, 11.0)])
&gt;&gt;&gt; res = mf.rma(yi, vi, mods=mods)
&gt;&gt;&gt; v = mf.vif(res)
&gt;&gt;&gt; v.names
[&#x27;X1&#x27;, &#x27;X2&#x27;]
&gt;&gt;&gt; np.round(v.vifs, 4)
array([1.3986, 1.3986])
&gt;&gt;&gt; round(float(v.vif[0][&quot;sif&quot;]), 4)
1.1826
&gt;&gt;&gt; mf.vif(res, btt=[2, 3]).vif[0][&quot;m&quot;]
2

See Also
--------
rma, vcov</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>This simulation approach is not available in Python yet.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>The simulation and the parallel processing are not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;vif.rma&quot; in R; here a result object whose attributes follow R&#x27;s element names. Print it with print(render_vif(v)). When x is a location-scale model and (G)VIFs can be computed for both the location and the scale coefficients, the result has the attributes beta and alpha, each a result as described here. To format the results as a data frame, use as_data_frame_vif.</p></div>
```

## Description

```{raw} html
<p>Function to compute (generalized) variance inflation factors (VIFs) for fitted models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

vif(
    x, btt=None, att=None, table=False, reestimate=False, sim=False,
    progbar=True, seed=None, parallel="no", ncpus=1, cl=None, digits=None,
    **ddd
)
# S3 method for class 'rma'
vif(
    x, btt=None, att=None, table=False, reestimate=False, sim=False,
    progbar=True, seed=None, parallel="no", ncpus=1, cl=None, digits=None,
    **ddd
)
# S3 method for class 'vif.rma'
render_vif(x, digits=None, num=False)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model (from rma / rma_uni, rma_glmm or rma_mv) for vif, or the result of vif for render_vif.</td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>Optional vector of indices (or a list of such vectors) to specify a set of coefficients for which a generalized variance inflation factor (GVIF) should be computed. Can also be a string to search for in the coefficient names (regular expression). Indices are 1-based, as in R.</td></tr><tr data-args="att" data-r="att"><td><code>att</code></td><td><code>att</code></td><td><code>None</code></td><td>Optional vector of indices (or a list of such vectors) to specify a set of scale coefficients for which a GVIF should be computed. Can also be a string to search for. Only relevant for location-scale models (see rma_uni).</td></tr><tr data-args="table" data-r="table"><td><code>table</code></td><td><code>table</code></td><td><code>False</code></td><td>Whether the VIFs should be added to the model coefficient table. Only relevant when btt (or att) is not specified.</td></tr><tr data-args="reestimate" data-r="reestimate"><td><code>reestimate</code></td><td><code>reestimate</code></td><td><code>False</code></td><td>Whether the model should be re-estimated when removing moderator variables from the model for computing a (G)VIF.</td></tr><tr data-args="sim" data-r="sim"><td><code>sim</code></td><td><code>sim</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> Whether the distribution of each (G)VIF under independence should be simulated. Can also be an integer to specify how many values to simulate (when True, the default is 1000).<br><span class="small">Python: Simulating the distribution of the (G)VIFs under independence (random reshuffling of the model matrix) is not available in Python yet: sim=True or an integer of 2 or more raises an error.</span></td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>True</code></td><td>Whether a progress bar should be shown when sim=True.<br><span class="small">Python: Accepted, but only used by sim, which is not available in Python yet.</span></td></tr><tr data-args="seed" data-r="seed"><td><code>seed</code></td><td><code>seed</code></td><td><code>None</code></td><td>Optional value to specify the seed of the random number generator when sim=True (for reproducibility).<br><span class="small">Python: Accepted, but only used by sim, which is not available in Python yet.</span></td></tr><tr data-args="parallel" data-r="parallel"><td><code>parallel</code></td><td><code>parallel</code></td><td><code>&quot;no&quot;</code></td><td><strong>Not available yet.</strong> String to specify whether parallel processing should be used (&quot;no&quot;, &quot;snow&quot; or &quot;multicore&quot;); only used with sim.<br><span class="small">Python: Parallel processing is not available in Python yet; it only matters for sim, which is not available either.</span></td></tr><tr data-args="ncpus" data-r="ncpus"><td><code>ncpus</code></td><td><code>ncpus</code></td><td><code>1</code></td><td><strong>Not available yet.</strong> Number of processes to use in the parallel processing.<br><span class="small">Python: Parallel processing is not available in Python yet; it only matters for sim, which is not available either.</span></td></tr><tr data-args="cl" data-r="cl"><td><code>cl</code></td><td><code>cl</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> Optional cluster to use if parallel=&quot;snow&quot;.<br><span class="small">Python: Parallel processing is not available in Python yet; it only matters for sim, which is not available either.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object (for render_vif, the value stored by vif is used).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments. The ones R accepts here, fixed and intercept, are accepted: fixed=True matches a string given to btt/att literally instead of as a regular expression; intercept=True treats the intercept like the other coefficients (by default the intercept is left out of the VIF computations).<br><span class="small">Python: also accepted here: <code>num</code> (Printing only (render_vif): whether to number the rows of the printed table. (R accepts this through the dots of its print method.))</span></td></tr><tr data-args="" data-r=""><td><code>num</code><br><em>not an argument of vif</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Printing only (render_vif): whether to number the rows of the printed table. (R accepts this through the dots of its print method.)<br><span class="small">Python: taken by <a href="render_vif.html"><code>render_vif</code></a> (<code>num</code>, default <code>False</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function computes (generalized) variance inflation factors (VIFs) for meta-regression models. Hence, the model given via x must include moderator variables (and more than one for this to be useful, as the VIF for a model with a single moderator variable is always equal to 1).</p><h3 class="rd-sub">VIFs for Individual Coefficients</h3><p>By default (if btt is not specified), VIFs are computed for the individual model coefficients.</p><p>Let $b_j$ denote the estimate of the $j$th model coefficient of a particular meta-regression model and $\text{Var}[b_j]$ its variance (the corresponding diagonal element of the matrix obtained with vcov). Moreover, let $b&#x27;_j$ denote the estimate of the same coefficient if the other moderator variables had not been included in the model and $\text{Var}[b&#x27;_j]$ the corresponding variance. Then the VIF for the coefficient is $\text{VIF}[b_j] = \text{Var}[b_j] / \text{Var}[b&#x27;_j]$, which indicates the inflation in the variance of the estimated coefficient due to potential collinearity of the $j$th moderator with the other moderators in the model. The square root of a VIF gives the corresponding standard error inflation factor (SIF).</p><h3 class="rd-sub">GVIFs for Sets of Coefficients</h3><p>If the model includes factors (coded as multiple dummy variables) or other sets of moderators that belong together (for example polynomials or cubic splines), one may want to examine how much the variance in all of the coefficients in the set is jointly affected by collinearity with the other moderators. For this, a generalized variance inflation factor (GVIF) (Fox &amp; Monette, 1992) can be computed by setting btt to the indices of those coefficients. The square root of a GVIF indicates the inflation in the confidence ellipse/(hyper)ellipsoid for the set of coefficients due to collinearity. To make this value more directly comparable to SIFs (based on single coefficients), the function computes the generalized standard error inflation factor (GSIF) by raising the GVIF to the power $1/(2m)$, where $m$ is the number of coefficients in the set. One can also give a list of indices/strings, in which case GVIFs/GSIFs of all list elements are computed. See Examples.</p><p>For location-scale models fitted with rma_uni, the att argument can be used in an analogous way to specify the indices of the scale coefficients for which a GVIF should be computed.</p><h3 class="rd-sub">Re-Estimating the Model</h3><p>The usual way of computing the VIF for a coefficient (or a GVIF for a set) uses some linear algebra to avoid re-estimating the model when removing the other moderators. This speeds up the computations considerably, but it assumes that the other moderators do not affect other aspects of the model, in particular the amount of residual heterogeneity (or, more generally, any variance/correlation components in a more complex model, such as those fitted with rma_mv).</p><p>For a more accurate (but slower) computation of each (G)VIF, set reestimate=True, in which case the model is refitted to account for the effect that removing the other moderators has on all aspects of the model. Refitting may fail, in which case the corresponding (G)VIF is missing.</p><h3 class="rd-sub">Interpreting the Size of (G)VIFs</h3><p>A large VIF suggests that the precision with which a coefficient (or a set of coefficients for a GVIF) can be estimated is negatively affected by multicollinearity among the moderators. There is no specific cutoff for deciding whether a (G)VIF is &#x27;large&#x27;. Values such as 5 or 10 have been suggested as rules of thumb, but such cutoffs are essentially arbitrary.</p><h3 class="rd-sub">Simulating the Distribution of (G)VIFs Under Independence</h3><p>A more principled approach is to simulate the distribution of a (G)VIF under independence and examine how extreme the observed value is under this distribution. The distribution is simulated by randomly reshuffling the columns of the model matrix (to break any dependence between the moderators) and recomputing the (G)VIF, 1000 times by default (sim can be set to an integer instead). When the model was specified with a formula via mods and the data via data, each column of the data is reshuffled and the formula is evaluated within the reshuffled data, so factor/character variables and derived terms (interactions, polynomials, splines) are handled correctly; this is the recommended approach. If the model matrix was given directly to mods, its columns are reshuffled directly, which cannot account for inherent relationships between variables (for example an interaction term should not be reshuffled by itself). The proportion of simulated values smaller than the observed (G)VIF is then computed; a proportion close to 1 indicates that the observed value is extreme. The principle is the same as that of Horn&#x27;s (1965) parallel analysis for choosing the number of components / factors in a principal component / factor analysis.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;vif.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>vif</code></td><td><code>vif</code></td><td>List of dicts (one per coefficient or set) with spec, coefs, coefname, m, vif and sif: the (G)VIFs, (G)SIFs and some additional information.</td></tr><tr><td><code>vifs</code></td><td><code>vifs</code></td><td>Array with the (G)VIFs.</td></tr><tr><td><code>table</code></td><td><code>table</code></td><td>The model coefficient table (only when table=True).</td></tr><tr><td><code>sim</code></td><td><code>sim</code></td><td>Matrix with the simulated (G)VIF values (only when sim=TRUE).<br><span class="small">Python: Not available in Python yet.</span></td></tr><tr><td><code>prop</code></td><td><code>prop</code></td><td>Proportions of simulated values smaller than the observed (G)VIFs (only when sim=TRUE).<br><span class="small">Python: Not available in Python yet.</span></td></tr><tr><td><code>names, bttspec, attspec, digits</code></td><td><code>...</code></td><td>Some additional elements.</td></tr></tbody></table><p>When <code>x</code> was a location-scale model object and (G)VIFs can be computed for both the location and the scale coefficients, then the object is a list with elements <code>beta</code> and <code>alpha</code>, where each element is a <code>&quot;vif.rma&quot;</code> object as described above.</p><p>The results are formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function. When <code>sim=TRUE</code>, the distribution of each (G)VIF can be plotted with the <code>plot</code> function.</p>
```

## Note

```{raw} html
<p>If the fitted model involved redundant predictors that were dropped, sim cannot be used; remove the redundancies first. Sim refits the model (by default) 1000 times, and combined with reestimate this is multiplied by the number of (G)VIFs computed, which is computationally expensive. When refitting fails, the simulated value(s) are missing; coefficients that become inestimable after reshuffling give simulated values of Inf (the limit of a (G)VIF under perfect multicollinearity). On machines with multiple cores R can delegate the refits to worker processes (parallel=&quot;snow&quot; or &quot;multicore&quot; with ncpus &gt; 1).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Belsley, D. A., Kuh, E., &amp; Welsch, R. E. (1980). Regression diagnostics. New York: Wiley.</li><li>Fox, J., &amp; Monette, G. (1992). Generalized collinearity diagnostics. Journal of the American Statistical Association, 87(417), 178-183. <a href="https://doi.org/10.2307/2290467">https://doi.org/10.2307/2290467</a></li><li>Horn, J. L. (1965). A rationale and test for the number of factors in factor analysis. Psychometrika, 30(2), 179-185. <a href="https://doi.org/10.1007/BF02289447">https://doi.org/10.1007/BF02289447</a></li><li>Stewart, G. W. (1987). Collinearity and least squares regression. Statistical Science, 2(1), 68-84. <a href="https://doi.org/10.1214/ss/1177013439">https://doi.org/10.1214/ss/1177013439</a></li><li>Wax, Y. (1992). Collinearity diagnosis for a relative risk regression-analysis: An application to assessment of diet cancer relationship in epidemiologic studies. Statistics in Medicine, 11(10), 1273-1287. <a href="https://doi.org/10.1002/sim.4780111003">https://doi.org/10.1002/sim.4780111003</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W., &amp; López-López, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods. 13(6), 697-715. <a href="https://doi.org/10.1002/jrsm.1562">https://doi.org/10.1002/jrsm.1562</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="plot_vif.html"><code>plot_vif</code></a>: plot the simulated distribution of the variance inflation factors</li><li><a href="as_data_frame_vif.html"><code>as_data_frame_vif</code></a>: the table of variance inflation factors</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/vif.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 3 parts that R wraps in <code>\dontrun{}</code> are marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, plot
import numpy as np
from metafor import escalc, rma, vif

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")

### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ length + wic + feedback + info + pers + imag + meta", data=dat)

### get variance inflation factors
print(vif(res))

### use the simulation approach to analyze the size of the VIFs
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
print(vif(res, sim=True, seed=1234))
# ---- end of the part not run by default ----

### get variance inflation factors using the re-estimation approach
print(vif(res, reestimate=True))

### show that VIFs are not influenced by scaling of the predictors
### to standardize the predictors (R: u <- scale; here scale() is used directly in the formula)
res = rma("yi", "vi", mods="~ scale(length) + scale(wic) + scale(feedback) + scale(info) + scale(pers) + scale(imag) + scale(meta)", data=dat)
print(vif(res, reestimate=True))

### get full table
print(vif(res, reestimate=True, table=True))

############################################################################
### an example where the VIFs are close to 1, but actually reflect considerable
### multicollinearity as can be seen based on the simulation approach
dat = load_dataset("dat.mcdaniel1994")
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=dat)
res = rma("yi", "vi", mods="~ factor(type) + factor(struct)", data=dat)
print(res)
print(vif(res))

### use the simulation approach to analyze the size of the VIFs
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
vifs = vif(res, sim=True, seed=1234)
print(vifs)
plot(vifs, lwd=[2, 2], breaks=np.arange(1, 2 + 1e-9, 0.0015), xlim=[1, 1.08])
# ---- end of the part not run by default ----
### an example for a location-scale model
res = rma("yi", "vi", mods="~ factor(type) + factor(struct)", scale="~ factor(type) + factor(struct)", data=dat)
print(res)
v = vif(res)
print(v)

############################################################################
### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### fit meta-regression model where one predictor (alloc) is a three-level factor
res = rma("yi", "vi", mods="~ ablat + alloc + year", data=dat)

### get variance inflation factors for all individual coefficients
print(vif(res, table=True))

### generalized variance inflation factor for the 'alloc' factor
print(vif(res, btt=[3, 4]))

### can also specify a string to grep for
print(vif(res, btt="alloc"))

### can also specify a list for the 'btt' argument (and use the simulation approach)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
print(vif(res, btt=[2, [3, 4], 5], sim=True, seed=1234))
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (132 lines, click to show)</summary><pre class="out">
length     wic  feedback    info    pers    imag    meta 
1.5371  1.3860    1.6490  1.8340  5.6780  1.1554  4.5333 


             vif  prop 
length    1.5371  0.95 
wic       1.3860  0.86 
feedback  1.6490  0.98 
info      1.8340  0.98 
pers      5.6780  1.00 
imag      1.1554  0.47 
meta      4.5333  1.00 


length     wic  feedback    info    pers    imag    meta 
1.3877  1.2043    1.5060  1.4980  5.2195  1.4386  4.3244 


scale(length)  scale(wic)  scale(feedback)  scale(info)  scale(pers)  scale(imag)  scale(meta) 
       1.3877      1.2043           1.5060       1.4980       5.2195       1.4386       4.3244 


                estimate     se    zval   pval   ci.lb  ci.ub    vif    sif 
intrcpt           0.1825 0.0406  4.4898 &lt;.0001  0.1028 0.2621     NA     NA 
scale(length)     0.0458 0.0496  0.9240 0.3555 -0.0514 0.1431 1.3877 1.1780 
scale(wic)       -0.0210 0.0487 -0.4308 0.6666 -0.1164 0.0744 1.2043 1.0974 
scale(feedback)   0.0329 0.0524  0.6265 0.5310 -0.0699 0.1357 1.5060 1.2272 
scale(info)      -0.0460 0.0418 -1.1006 0.2711 -0.1280 0.0360 1.4980 1.2239 
scale(pers)      -0.0573 0.0956 -0.5992 0.5490 -0.2446 0.1301 5.2195 2.2846 
scale(imag)       0.1004 0.0452  2.2233 0.0262  0.0119 0.1890 1.4386 1.1994 
scale(meta)       0.0981 0.0850  1.1537 0.2486 -0.0685 0.2647 4.3244 2.0795 


Mixed-Effects Model (k = 145; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0302 (SE = 0.0054)
tau (square root of estimated tau^2 value):             0.1737
I^2 (residual heterogeneity / unaccounted variability): 80.11%
H^2 (unaccounted variability / sampling variability):   5.03
R^2 (amount of heterogeneity accounted for):            0.82%

Test for Residual Heterogeneity:
QE(df = 141) = 699.1018, p-val &lt; .0001

Test of Moderators (coefficients 2:4):
QM(df = 3) = 4.8181, p-val = 0.1856

Model Results:

                 estimate      se     zval    pval    ci.lb   ci.ub      
intrcpt            0.2652  0.0228  11.6339  &lt;.0001   0.2206  0.3099  *** 
factor(type)p     -0.0688  0.0916  -0.7506  0.4529  -0.2483  0.1108      
factor(type)s      0.0402  0.0622   0.6455  0.5186  -0.0818  0.1622      
factor(struct)u   -0.0653  0.0424  -1.5394  0.1237  -0.1485  0.0179      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


factor(type)p  factor(type)s  factor(struct)u 
       1.0703         1.0431           1.1107 


                    vif  prop 
factor(type)p    1.0703  0.99 
factor(type)s    1.0431  0.97 
factor(struct)u  1.1107  1.00 


Location-Scale Model (k = 145; tau^2 estimator: REML)

Test for Residual Heterogeneity:
QE(df = 141) = 699.1018, p-val &lt; .0001

Test of Location Coefficients (coefficients 2:4):
QM(df = 3) = 8.7224, p-val = 0.0332

Model Results (Location):

                 estimate      se     zval    pval    ci.lb   ci.ub      
intrcpt            0.2646  0.0260  10.1919  &lt;.0001   0.2137  0.3154  *** 
factor(type)p     -0.0707  0.0543  -1.3029  0.1926  -0.1770  0.0356      
factor(type)s      0.0287  0.0499   0.5756  0.5649  -0.0691  0.1266      
factor(struct)u   -0.0656  0.0357  -1.8385  0.0660  -0.1356  0.0043    . 

Test of Scale Coefficients (coefficients 2:4):
QM(df = 3) = 10.0588, p-val = 0.0181

Model Results (Scale):

                 estimate      se      zval    pval     ci.lb    ci.ub      
intrcpt           -3.1082  0.2150  -14.4600  &lt;.0001   -3.5295  -2.6869  *** 
factor(type)p     -3.1571  9.5670   -0.3300  0.7414  -21.9081  15.5940      
factor(type)s     -1.6582  1.0660   -1.5556  0.1198   -3.7474   0.4311      
factor(struct)u   -1.4484  0.5121   -2.8285  0.0047   -2.4520  -0.4447   ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Location Coefficients:

factor(type)p  factor(type)s  factor(struct)u 
       1.0585         1.1737           1.2137 

Scale Coefficients:

factor(type)p  factor(type)s  factor(struct)u 
       1.0069         1.0073           1.0142 


                estimate      se    zval   pval    ci.lb   ci.ub    vif    sif 
intrcpt         -14.4984 38.3943 -0.3776 0.7057 -89.7498 60.7531     NA     NA 
ablat            -0.0236  0.0132 -1.7816 0.0748  -0.0495  0.0024 1.7697 1.3303 
allocrandom      -0.3421  0.4180 -0.8183 0.4132  -1.1613  0.4772 2.0858 1.4442 
allocsystematic   0.0101  0.4467  0.0226 0.9820  -0.8654  0.8856 2.0193 1.4210 
year              0.0075  0.0194  0.3849 0.7003  -0.0306  0.0456 1.9148 1.3838 


Collinearity Diagnostics (coefficients 3:4):
GVIF = 1.2339, GSIF = 1.0540


Collinearity Diagnostics (coefficients 3:4):
GVIF = 1.2339, GSIF = 1.0540


  coefs m    vif    sif prop 
1     2 1 1.7697 1.3303 0.83 
2   3:4 2 1.2339 1.0540 0.23 
3     5 1 1.9148 1.3838 0.87</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 12 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 12 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (12 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>vif (publication-bias and diagnostic-test comparison)</dd>
<dt>R reference cases</dt><dd>56</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>48 of the 56 R cases matched, 8 did not; 7 of the 56 are R errors, which Python also raised with the same text in 7; largest relative gap among passing value cases 1.4e-11 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>8 case(s) did not match. vif-bcg2DL-table: vif table on a DL fit with the uncentred moderators ablat + year (badly conditioned X&#x27;WX): relative gap 2.9e-10; vif-ls1-, vif-ls1-table=TRUE, vif-ls1-reestimate=TRUE, vif-ls2-, vif-ls2-table=TRUE, vif-ls2-reestimate=TRUE, vif-ls2-att=L2: vif on rma_ls fits: relative gaps 2.5e-10 to 8.8e-6 (the location-scale fit is by an optimiser and its standard errors come from a numerical Hessian)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 8 per-function groups that replace the group &quot;publication-bias and diagnostic tests&quot; (595 of 603 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<dl class="ev">
<dt>Group</dt><dd>vif (every model class and edge inputs; values, draws, printed text and plot outcome)</dd>
<dt>R reference cases</dt><dd>215</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>211 of the 215 compared R cases matched, 4 did not; 65 of the 215 are R errors, which Python also raised with the same text in 65; first comparison 211 of 215 (first comparison on 6 December 2026 (5105 of 5317 compared); post-fix rerun the same day of the Python side only (5125 of 5317) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/bias); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/bt); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/bt))</dd>
<dt>Unmatched, measured gap</dt><dd>4 case(s) did not match. 1 case(s) (ls_c/vif/reestimate=True): implementation bug: unresolved: rma.ls permutation refits (R&#x27;s own draws move under jitter in the same way, by less than the gap); 1 case(s) (ls_c/vif/sim=10,seed=42/dist): R numerical noise: vif(sim) draw of a degenerate refit (VIF 2.6e8): R&#x27;s own value becomes NA under jitter; 1 case(s) (lsNA_c/vif/table=True): implementation bug: unresolved: rma.ls fit with NA on a flat likelihood ridge (alpha about -220; R moves 2.8 under jitter, the gap is 11.8; <code>metafor</code> for Python&#x27;s log-likelihood is higher by 4.5e-10); 1 case(s) (lsNA_c/vif/sim=10,seed=42/dist): implementation bug: unresolved: vif(sim) on the flat-likelihood rma.ls fit with NA: one simulated refit is NA in <code>metafor</code> for Python (R&#x27;s own NA positions move under jitter, not this one)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The publication-bias and diagnostic functions called on every model class and on edge inputs: values, seeded draws, printed text and plot outcome. 7204 cases were fixed before the first run; 1887 were skipped by rule (R&#x27;s own fit or call stops, so the case that depends on it has nothing to compare), leaving 5317 compared. Post-fix rerun, not blind: the first comparison matched 5105 of 5317; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 5125 of 5317 matched (192 did not). 23 cases changed from not matched to matched (regtest 7, trimfill 6, hettest 6 with its printed text, ranktest 2, hc 1, vif 1) and 3 cases changed from matched to not matched: these are regressions of the fixes, stated for the name hettest below. Net, failures fell from 212 to 192. Of the 192, 108 are differences of the package, 69 R numerical noise and 15 faults of R (in the first comparison, 126, 66 and 20); the record&#x27;s counts of the remaining classes were not recounted by the independent check. Of the first comparison&#x27;s noise cases, 32 were a printed last digit on a decimal rounding tie, a rule written after the results were seen; this page sets aside only numeric cases and never printed ones. In the first comparison, 1090 of the matches were both sides stopping with the same text, and 511 plot cases test only that both sides finish or both stop; warnings are not compared. The test amended its tolerance once before the first run, after looking at the package&#x27;s output on 8 models (a slab type difference was counted, not failed). clubSandwich was not run; permutation and simulation sizes are small. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 8 cases changed to matched and none to not matched; the comparison as a whole then matched 5204 of 7204 cases (5196 before). Independently verified, with caveats: the verifier&#x27;s own recount agrees with every count (5105 before, 5125 after; 23 cases changed to matched and 3 to not matched; 1887 skipped, unchanged) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 3 regressions of the fixes (stated below); some matches sit at about 1e-15, where the absolute floor of 1e-12 decides (for example regtest on uzy_FE: R 4.9e-15, Python -4.5e-16); the remaining 192 are not fully fixed, and the split into 108, 69 and 15 was not recounted by the verifier; the review of the source changes was limited (821 changed files in the working copy). From the first comparison: 7204 is not the number tested, 5317 were compared, and 1887 ids were skipped because R itself stopped upstream; about 3,500 of the matches carry compared numbers or printed text, the rest are agreed refusals (1090) or outcome-only plot cases (511); rma_glmm, selmodel and rma_mv are mostly refusal matches; 64 matches are cases where R stops with an internal error text that the package copies word for word (this is not claimed as intended behaviour); of the 66 cases classed as R noise only 19 were numeric, and 47 were printed text judged by a rule written after the run; 41 of the 126 differences of the package were both sides refusing with different wording; 134 cumul matches depend on a slab type amendment made after a smoke run on 8 models. Post-fix rerun, not blind: the first comparison matched 211 of 215; the rerun of 13 December matched 211 of 215; the post-fix rerun matched 211 of 215. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 5 further cases were skipped and are not counted (R&#x27;s own fit or call stops, so the printed or drawn case that depends on it has nothing to compare). In 2 of the matched cases R&#x27;s result carries names that <code>metafor</code> for Python&#x27;s lacks (counted, not failed). State of the package at run time: the counts given here are from the rerun of 16 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local git commit fad9e4f4 (not a released version; its source differs from that of local commit d85341f4 only in the print path of vif for rma.ls fits); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. Script repair of 10 December 2026, made after the results were seen (not blind): the rule that sorts printed-text failures into classes put three collapse = TRUE cases under a wrong row-label cause; they fail only on the last printed digit, at a rounding tie of tau2, and are now classed with the other last-digit cases. No case, R value or tolerance changed. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it. On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 5216 of its 5317 compared cases (5204 of 5317 before; skipped cases and rows not run are not counted). Rerun of 16 December 2026, made after the results were seen (not blind): the whole comparison was run again, Python side only, on the committed source of local git commit fad9e4f4 (the source of local commit d85341f4 plus one change, the print of vif(table = TRUE) for an rma.ls fit, which now prints the p-value column with one digit, as R does), against the same stored R results, tolerances and comparison scripts. Three cases changed to matched (ls_ML, ls_b and ls_c, vif, table = TRUE, printed text), none to not matched; the comparison as a whole then matched 5219 of its 5317 compared cases. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of vif</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; run again on 8 December 2026 after the comparison script was repaired with the results already seen (not blind); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-influence-bias-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/infl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/infl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 14 per-function groups that replace the group &quot;printed output of the influence and bias results&quot; (47 of 47 cases in all): each case is counted for the function its R call ends in. Script repairs of 8 December 2026, made after the results were seen (not blind) and carried in this rerun: the R wrapper had changed the text of an R error, and a named result vector was read as a single value; cases and tolerances unchanged. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1006 of 1049 cases (1005 before). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 29 cases changed to matched and none to not matched; the comparison as a whole then matched 1082 of its 1096 compared cases (1053 of 1096 before; skipped cases and rows not run are not counted). Harness repair of 15 December 2026, made after the results were seen (not blind; owner ruling R-b4): the comparison reads the rma.mv models&#x27; fixed variance components (sigma2, tau2, rho) and the year-centred moderator kon$yearc at R&#x27;s exact bits (R&#x27;s values written with 17 significant digits) instead of the 15-digit text of the stored reference. The R results compared against, the cases and the tolerances were not changed. Rerun of 16 December 2026, made after the results were seen (not blind), by the user&#x27;s ruling of 16 December 2026: the whole comparison was run again, Python side only, on the committed source of local git commit d6415bd8 (the merged local build plus the scoped R-order arithmetic that rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use on plain rma.uni fits; every other path is unchanged), with a NEW copy of the influence runner (run_influence_exactinputs.py) that reads all R model inputs at full precision (17 significant digits) instead of 15; the stored R results, the cases, the comparison and the tolerances (relative 1e-10, absolute 1e-12) are the same, and the old runner, oracles and records are untouched. Six cases changed to matched (REML_mods, the model with the uncentred moderator year: rstudent, cooks.distance, influence twice, rstandard twice), none to not matched; the comparison as a whole then matched 1088 of its 1096 cases. The same run with the 15-digit inputs (the earlier runner) is kept in the comparison folder for transparency; with it the whole comparison matched 1082 of 1096, so these six matches rest on the exact-input copy. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 12 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (12 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="vif-bcg2DL-table"><code>vif-bcg2DL-table</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at the failing element over 20 seeds (smallest move/gap 3.0080; at the tightest element /table_est[0] the gap is 4.46e-10 and R&#x27;s largest move is 1.342e-09); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls1-"><code>vif-ls1-</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 8.8704; at the tightest element /beta/vif[0] the gap is 5.224e-08 and R&#x27;s largest move is 4.634e-07); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls1-table=TRUE"><code>vif-ls1-table=TRUE</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 12 failing elements over 20 seeds (smallest move/gap 2.1730; at the tightest element /alpha/table_se the gap is 4.334e-08 and R&#x27;s largest move is 9.418e-08); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls1-reestimate=TRUE"><code>vif-ls1-reestimate=TRUE</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 8.9005; at the tightest element /beta/vif[0] the gap is 3.133e-07 and R&#x27;s largest move is 2.788e-06); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls2-"><code>vif-ls2-</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 1.3608; at the tightest element /alpha/sif[0] the gap is 4.997e-05 and R&#x27;s largest move is 6.8e-05); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls2-table=TRUE"><code>vif-ls2-table=TRUE</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 11 failing elements over 20 seeds (smallest move/gap 1.3607; at the tightest element /alpha/table_se[1] the gap is 2.602e-08 and R&#x27;s largest move is 3.541e-08); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls2-reestimate=TRUE"><code>vif-ls2-reestimate=TRUE</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 1.3607; at the tightest element /alpha/sif[1] the gap is 4.972e-05 and R&#x27;s largest move is 6.765e-05); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="vif-ls2-att=L2"><code>vif-ls2-att=L2</code> (group "vif (publication-bias and diagnostic-test comparison)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at both failing elements over 20 seeds (smallest move/gap 1.3608; at the tightest element /alpha/sif the gap is 4.997e-05 and R&#x27;s largest move is 6.8e-05); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="ls_c/vif/reestimate=True"><code>ls_c/vif/reestimate=True</code> (group "vif (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at both failing elements over 20 seeds (smallest move/gap 1.2032; at the tightest element alpha.vif[0] the gap is 5.91e-06 and R&#x27;s largest move is 7.111e-06); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="ls_c/vif/sim=10,seed=42/dist"><code>ls_c/vif/sim=10,seed=42/dist</code> (group "vif (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 1.1513; at the tightest element alpha.sim[3] the gap is 2.201e+08 and R&#x27;s largest move is 2.534e+08); R is also NA at an element in 12 of the 20 seeds, which is R1&#x27;s own condition that R&#x27;s result turns NA.</li><li class="setaside-case" data-rule="R1" data-case="lsNA_c/vif/table=True"><code>lsNA_c/vif/table=True</code> (group "vif (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 3.8421; at the tightest element beta.table_est[0] the gap is 2.842e-07 and R&#x27;s largest move is 1.092e-06); R is never NA at those elements.</li><li class="setaside-case" data-rule="R1" data-case="lsNA_c/vif/sim=10,seed=42/dist"><code>lsNA_c/vif/sim=10,seed=42/dist</code> (group "vif (every model class and edge inputs; values, draws, printed text and plot outcome)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository&#x27;s documentation folder (R <code>metafor</code> 5.3-4, 20 seeds, run 16 Dec 2026 against this package at local commit d85341f4; seed 0 reproduces the stored R value in every case). Note: Measured at local commit d85341f4 of this package (16 December 2026): this package returns NA where R returns a number, at 2 elements (beta.sim[16]); R itself is NA in 3 of 20 seeds. The numeric move-to-gap rule is not defined at a position where one side is NA, so this case rests on the NA clause of R1 alone. The NA clause was accepted for the anova cases on 14 December 2026; by the user&#x27;s ruling of 16 December 2026 it is extended to this one vif case, and to no other.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias_vif">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vif(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/vif.html"><code>vif</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/vif.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vif.html"><code>vif</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> vif(sim=, reestimate=TRUE) for the scale part of a location-scale model uses the location coefficients</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vif.html"><code>vif</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vif.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vif</code>, <code>vif.rma</code>.</p>
<p>R help page: <a href="topics/vif.html"><code>vif</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
