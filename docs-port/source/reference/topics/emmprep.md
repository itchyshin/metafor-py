---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `emmprep`

```{raw} html
<p class="rd-title">Create a Reference Grid for the &#x27;emmeans&#x27; Function</p><p class="small">R help page <a href="emmprep.html"><code>emmprep</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/emmprep.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>emmprep</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../emmprep.html"><code>emmprep</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="../model_matrix.html"><code>model_matrix</code></a>: the model matrix of the fitted model</li></ul><h4 class="py-notes-h">Details: the Python version</h4><ul><li>Python has no emmeans package. emmprep() returns an EmmGrid object holding the same inputs that R hands to qdrg (coefficients, their variance-covariance matrix, degrees of freedom, sigma, back-transformation, formula and data).</li><li>Other weighting schemes (weights=&quot;proportional&quot;), the by and at arguments, and the other emmGrid methods (contrast, pairs, joint_tests, predict with interval=&quot;predict&quot;) are not available yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An EmmGrid object: the reference grid (R returns an &quot;emmGrid&quot; object created by emmeans::qdrg). It is typically used with its emmeans method.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>bhat</code></td><td><code>bhat</code></td><td>Model coefficients.</td></tr><tr><td><code>V</code></td><td><code>V</code></td><td>Their variance-covariance matrix.</td></tr><tr><td><code>df</code></td><td><code>df</code></td><td>Degrees of freedom used for tests and intervals.</td></tr><tr><td><code>sigma</code></td><td><code>sigma</code></td><td>Square root of the tau^2 estimate.</td></tr><tr><td><code>tran</code></td><td><code>tran</code></td><td>Name of the back-transformation (or none).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to create a reference grid for computing estimated marginal means (in R, for use with the emmeans function from the package of the same name).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

emmprep(x, verbose=False, file=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model (RmaUni or RmaGlmm). Models whose predictors were dropped for rank deficiency cannot be used, and the model must have been fitted with a formula for mods (or have no moderators).</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>Logical: whether information on some (extracted) settings should be printed when creating the reference grid.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments. In R these are passed on to emmeans::qdrg. Here the recognized overrides are data (a dict or data frame with the variables of the model; by default the data used in the fit), df (degrees of freedom), sigma (square root of tau^2) and tran (transformation name).<br><span class="small">Python: Other qdrg arguments (for example at) are not available in Python yet.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Where the verbose output is written (default: standard output).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The emmeans package is a popular R package that facilitates the computation of &#x27;estimated marginal means&#x27;. The function is a wrapper around the qdrg function from the emmeans package to make fitted models compatible with the latter. Unless one needs to pass additional arguments to qdrg, one simply applies this function to the fitted model and then emmeans (or one of the other functions that can be applied to emmGrid objects) to the resulting object to obtain the desired estimated marginal means.</p><p>Its emmeans(spec, type, level) method computes estimated marginal means with equal cell weighting, overall for spec=&quot;1&quot; or for the factor(s) or covariate(s) named in spec; type=&quot;response&quot; applies the back-transformation (for log or logit links).</p>
```

## Value

```{raw} html
<p>An <code>&quot;emmGrid&quot;</code> object as created by the <code>qdrg</code> function from the <code>emmeans</code> package.</p><p>The resulting object will typically be used in combination with the <code>emmeans</code> function.</p>
```

## Note

```{raw} html
<p>When creating the reference grid, the function extracts the degrees of freedom for tests/confidence intervals from the model object (if the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;; otherwise the degrees of freedom are infinity). In some cases, there is not just a single value for the degrees of freedom, but an entire vector (e.g., for models fitted with rma_mv). In this case, the smallest value will be used (as a conservative option). One can set a different/custom value for the degrees of freedom with df=value.</p><p>When the model object contains information about the effect size measure used in the analysis (which should be the case if the effect size estimates were computed with escalc or if the measure argument was set when fitting the model), then information about the appropriate back-transformation (if available) is stored as part of the returned object. If so, the back-transformation is applied when computing the marginal means with type=&quot;response&quot;.</p><p>The function also tries to extract the estimated value of $\tau^2$ (or more precisely, its square root) from the model object (when the model is a random/mixed-effects model). This value is only needed when computing prediction intervals or when applying the bias adjustment in the back-transformation. For some models (e.g., those fitted with rma_mv), it is not possible to automatically extract the estimate. In this case, one can manually set the value with sigma=value (note: the argument is called sigma, following the conventions of emmeans, and one must supply the square root of the $\tau^2$ estimate).</p><p>By default, the reference grid is created based on the data used for fitting the original model (which is typically the sensible thing to do). One can specify a different dataset with data=obj, where obj must contain the same variables as used in the original model fitted.</p><p>If the model fitted involved redundant predictors that were dropped from the model (due to &#x27;rank deficiencies&#x27;), then the function cannot be used. In this case, one should remove any redundancies in the model fitted before using this function.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/emmprep.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

from metafor import model_matrix_rma
# R: if (require(emmeans)) emmeans(sav, ...) -- R's emmeans package is not part of the package; EmmGrid.emmeans() is the counterpart.

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

### fit meta-regression model with absolute latitude as predictor
res = rma("yi", "vi", mods="~ ablat", data=dat)
print(res)

### create reference grid
sav = emmprep(res, verbose=True)
### estimated marginal mean (back-transformed to the risk ratio scale)
sav.emmeans("1")
### same as the predicted effect at the mean absolute latitude
print(predict(res, newmods=np.mean(np.asarray(bcg["ablat"], dtype=float)), transf=np.exp, digits=3))   # Python: mean of ablat taken from the data, R uses model.matrix(res, asdf=TRUE)$ablat

### fit meta-regression model with allocation factor
res = rma("yi", "vi", mods="~ alloc", data=dat)
print(res)
### create reference grid
sav = emmprep(res)
### estimated marginal mean using proportional cell weighting
# Not available in metafor for Python yet: sav.emmeans("1", weights="proportional")   (emmeans() has no weights argument)
### estimated marginal mean using equal cell weighting (this is actually the default)
sav.emmeans("1")   # Python: emmeans() always uses equal cell weighting; it has no weights argument
al = np.asarray(bcg["alloc"])
cm = [np.mean(al == "random"), np.mean(al == "systematic")]   # colMeans(model.matrix(res))[-1]; reference level is 'alternate'
### same as the predicted effect using cell proportions as observed in the data
### or using equal proportions for the three groups
print(predict(res, newmods=cm, transf=np.exp, digits=3))
print(predict(res, newmods=[1 / 3, 1 / 3], transf=np.exp, digits=3))

### fit meta-regression model with absolute latitude and allocation as predictors
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(res)
### create reference grid
sav = emmprep(res)
### estimated marginal mean using equal cell weighting
sav.emmeans("1")
### same as the predicted effect at the mean absolute latitude and using equal proportions
### for the allocation factor
print(predict(res, newmods=[np.mean(np.asarray(bcg["ablat"], dtype=float)), 1 / 3, 1 / 3], transf=np.exp, digits=3))
### create reference grid with ablat set equal to 10, 30, and 50 degrees
sav = emmprep(res, at={"ablat": [10, 30, 50]})
### estimated marginal means at the three ablat values
# Not available in metafor for Python yet: sav.emmeans("1", by="ablat")   (emmeans() has no by argument)
### same as the predicted effect at the chosen absolute latitude values and using equal
### proportions for the allocation factor
print(predict(res, newmods=np.column_stack([[10, 30, 50], np.full(3, 1 / 3), np.full(3, 1 / 3)]), transf=np.exp, digits=3))

############################################################################

### copy data into 'dat' and examine data
mc = load_dataset("dat.mcdaniel1994")

### calculate r-to-z transformed correlations and corresponding sampling variances
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=mc)

### mixed-effects model with interview type as factor
res = rma("yi", "vi", mods="~ factor(type)", data=dat, test="knha")
print(res)
### create reference grid
sav = emmprep(res, verbose=True)
### estimated marginal mean (back-transformed to the correlation scale)
sav.emmeans("1")
### same as the predicted correlation using equal cell proportions
print(predict(res, newmods=[1 / 3, 1 / 3], transf=transf_ztor, digits=3))
### estimated marginal means for the three interview types
sav.emmeans("type")
### same as the predicted correlations
print(predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]]), transf=transf_ztor, digits=3))

### illustrate use of the 'df' and 'sigma' arguments
res = rma_mv("yi", "vi", mods="~ factor(type)", random="~ 1 | study", data=dat, test="t", dfs="contain")
print(res)
### create reference grid
sav = emmprep(res, verbose=True, df=154, sigma=0.1681)
### estimated marginal mean (back-transformed to the correlation scale)
sav.emmeans("1")
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (170 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0764 (SE = 0.0591)
tau (square root of estimated tau^2 value):             0.2763
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 16.3571, p-val &lt; .0001

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.2515  0.2491   1.0095  0.3127  -0.2368   0.7397      
ablat     -0.0291  0.0072  -4.0444  &lt;.0001  -0.0432  -0.0150  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">sav = emmprep(res, verbose=True)</code></p><pre class="out">Extracted formula:  ~ ablat 
Value of tau^2:     0.0764 
Transformation:     log</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.mean(np.asarray(bcg[&quot;ablat&quot;], dtype=float)), transf=np.exp, digits=3))</code></p><pre class="out">   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4856 0.3932 0.5997 0.2716 0.8684 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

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
intrcpt           -0.5180  0.4412  -1.1740  0.2404  -1.3827  0.3468    
allocrandom       -0.4478  0.5158  -0.8682  0.3853  -1.4588  0.5632    
allocsystematic    0.0890  0.5600   0.1590  0.8737  -1.0086  1.1867    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=cm, transf=np.exp, digits=3))</code></p><pre class="out">   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4811 0.3307 0.6999 0.1397 1.6569 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[1 / 3, 1 / 3], transf=np.exp, digits=3))</code></p><pre class="out">   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.5286 0.3524 0.7928 0.1520 1.8380 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1446 (SE = 0.1124)
tau (square root of estimated tau^2 value):             0.3803
I^2 (residual heterogeneity / unaccounted variability): 70.11%
H^2 (unaccounted variability / sampling variability):   3.35
R^2 (amount of heterogeneity accounted for):            53.84%

Test for Residual Heterogeneity:
QE(df = 9) = 26.2034, p-val = 0.0019

Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.0605, p-val = 0.0114

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt            0.2932  0.4050   0.7239  0.4691  -0.5006   1.0870     
ablat             -0.0273  0.0092  -2.9650  0.0030  -0.0453  -0.0092  ** 
allocrandom       -0.2675  0.3504  -0.7633  0.4453  -0.9543   0.4193     
allocsystematic    0.0585  0.3795   0.1540  0.8776  -0.6854   0.8023     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[np.mean(np.asarray(bcg[&quot;ablat&quot;], dtype=float)), 1 / 3, 1 / 3], transf=np.exp, digits=3))</code></p><pre class="out">   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.5020 0.3793 0.6644 0.2264 1.1130 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.column_stack([[10, 30, 50], np.full(3, 1 / 3), np.full(3, 1 / 3)]), transf=np.exp, digits=3))</code></p><pre class="out">    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 0.9520 0.5926 1.5293 0.3936 2.3026 
2 0.5517 0.4175 0.7289 0.2490 1.2225 
3 0.3197 0.2066 0.4948 0.1348 0.7584 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 157; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0282 (SE = 0.0049)
tau (square root of estimated tau^2 value):             0.1681
I^2 (residual heterogeneity / unaccounted variability): 79.62%
H^2 (unaccounted variability / sampling variability):   4.91
R^2 (amount of heterogeneity accounted for):            1.92%

Test for Residual Heterogeneity:
QE(df = 154) = 738.4411, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
F(df1 = 2, df2 = 154) = 2.6775, p-val = 0.0719

Model Results:

               estimate      se     tval   df    pval    ci.lb    ci.ub      
intrcpt          0.2474  0.0196  12.6425  154  &lt;.0001   0.2088   0.2861  *** 
factor(type)p   -0.1228  0.0608  -2.0210  154  0.0450  -0.2429  -0.0028    * 
factor(type)s    0.0573  0.0625   0.9176  154  0.3603  -0.0661   0.1807      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">sav = emmprep(res, verbose=True)</code></p><pre class="out">Extracted formula:  ~ factor(type) 
Degrees of freedom: 154 
Value of tau^2:     0.0282 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=[1 / 3, 1 / 3], transf=transf_ztor, digits=3))</code></p><pre class="out">   pred  ci.lb  ci.ub   pi.lb  pi.ub 
 0.2218 0.1681 0.2743 -0.1106 0.5097 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]]), transf=transf_ztor, digits=3))</code></p><pre class="out">    pred  ci.lb  ci.ub   pi.lb  pi.ub 
1 0.2425 0.2058 0.2785 -0.0866 0.5239 
2 0.1240 0.0109 0.2339 -0.2225 0.4426 
3 0.2957 0.1854 0.3986 -0.0473 0.5762 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 157; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed  factor 
sigma^2    0.0282  0.1681    157     no   study 

Test for Residual Heterogeneity:
QE(df = 154) = 738.4411, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
F(df1 = 2, df2 = 154) = 2.9228, p-val = 0.0568

Model Results:

               estimate      se     tval   df    pval    ci.lb    ci.ub      
intrcpt          0.2474  0.0187  13.2089  154  &lt;.0001   0.2104   0.2844  *** 
factor(type)p   -0.1228  0.0582  -2.1115  154  0.0363  -0.2377  -0.0079    * 
factor(type)s    0.0573  0.0598   0.9587  154  0.3392  -0.0608   0.1754      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">sav = emmprep(res, verbose=True, df=154, sigma=0.1681)</code></p><pre class="out">Extracted formula:  ~ factor(type) 
Degrees of freedom: 154 
Value of tau^2:     0.0283 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/emmprep.html#examples">the examples of the R help page <code>emmprep</code></a>.</p>
```
