---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `fsn`

```{raw} html
<p class="rd-title">Fail-Safe N Analysis (File Drawer Analysis)</p><p class="small">R help page <a href="fsn.html"><code>fsn</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fsn.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>fsn</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../fsn.html"><code>fsn</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class BiasResult (kind &quot;fsn&quot;) with attribute access (for example res.fsnum). Some components may be nan if they are not applicable to the chosen method. The results are formatted with render_fsn() and printed with print().</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>tau2_fsn</code></td><td><code>tau2.fsn</code></td><td>the estimated amount of heterogeneity when combining the observed studies with those in the file drawer.</td></tr><tr><td><code>pval_fsn</code></td><td><code>pval.fsn</code></td><td>the p-value when combining the observed studies with those in the file drawer.</td></tr></tbody></table></div>
```

## Description

```{raw} html
<p>Function to compute the fail-safe N (also called a file drawer analysis).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

fsn(
    x, vi=None, sei=None, type=None, alpha=0.05, target=None, method=None,
    exact=False, verbose=False, digits=None, data=None, subset=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector with the effect size estimates or a fitted model (from rma() or rma_uni()).</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>vector with the corresponding sampling variances. Ignored if x is a fitted model.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional (logical or numeric) vector to specify the subset of studies that should be used for the calculation. Ignored if x is a fitted model.<br><span class="small">Python: Not available in Python yet; subset the vectors before passing them.</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional data frame containing the variables given to the arguments above.<br><span class="small">Python: Not available in Python yet; pass the columns themselves (for example fsn(dat[&quot;yi&quot;], dat[&quot;vi&quot;])).</span></td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>None</code></td><td>optional string to specify the type of method to use for the calculation of the fail-safe N. Possible options are &quot;Rosenthal&quot; (the default when x is a vector with estimates), &quot;Orwin&quot;, &quot;Rosenberg&quot;, or &quot;General&quot; (the default when x is a fitted model). Can be abbreviated. See Details.<br><span class="small">Python: &quot;Binomial&quot; is also accepted.</span></td></tr><tr data-args="alpha" data-r="alpha"><td><code>alpha</code></td><td><code>alpha</code></td><td><code>0.05</code></td><td>target alpha level for the Rosenthal, Rosenberg, and General methods (the default is 0.05).</td></tr><tr data-args="target" data-r="target"><td><code>target</code></td><td><code>target</code></td><td><code>None</code></td><td>target pooled estimate for the Orwin and General methods.</td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>None</code></td><td>optional string to specify the model fitting method for type=&quot;General&quot; (if unspecified, either &quot;REML&quot; by default or the method that was used in fitting the model). See rma_uni for options.</td></tr><tr data-args="exact" data-r="exact"><td><code>exact</code></td><td><code>exact</code></td><td><code>False</code></td><td>logical to specify whether the general method should be based on exact (but slower) or approximate (but faster) calculations.</td></tr><tr data-args="verbose" data-r="verbose"><td><code>verbose</code></td><td><code>verbose</code></td><td><code>False</code></td><td>logical to specify whether output should be generated on the progress of the calculations for type=&quot;General&quot; (the default is False).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: The recognised extra arguments are listed next.</span><br><span class="small">Python: also accepted here: <code>pool</code> (How p-values are combined for the Rosenthal method: &quot;stouffer&quot; (default) or &quot;fisher&quot;.); <code>mumiss</code> (Average effect of the studies assumed to be in the file drawer (default 0, i.e. null results).); <code>maxint</code> (Upper bound on the reported fail-safe N.); <code>tol</code> (Tolerance of the root search used by the iterative methods.); <code>maxiter</code> (Maximum number of iterations of the root search.); <code>interval</code> (Search interval of the root search (default (0, 50k)).); <code>tau2</code> (Fix the amount of heterogeneity for type=&quot;General&quot;.); <code>test</code> (Test used for type=&quot;General&quot; (for example &quot;z&quot; or &quot;t&quot;).); <code>weighted</code> (Switch inverse-variance weighting on or off (Orwin and General methods).)</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to calculate the &#x27;fail-safe N&#x27;, that is, the minimum number of studies averaging null results that would have to be added to a given set of $k$ studies to change the conclusion of a meta-analysis. If this number is small (in relation to the actual number of studies), then this indicates that the results based on the observed studies are not robust to publication bias (of the form assumed by the method, that is, where a set of studies averaging null results is missing). The method is also called a &#x27;file drawer analysis&#x27; as it assumes that there is a set of studies averaging null results hiding in file drawers, which can overturn the findings from a meta-analysis. There are various types of methods that are all based on the same principle, which are described in more detail further below. Note that the fail-safe N is not an estimate of the number of missing studies, only how many studies must be hiding in file drawers for the findings to be overturned.</p><p>Via argument x, one can either pass a vector with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or a fitted model. When passing a model object to argument x, the model must be a model without moderators (i.e., either an equal- or a random-effects model).</p><h3 class="rd-sub">Rosenthal Method</h3><p>The Rosenthal method (type=&quot;Rosenthal&quot;) calculates the minimum number of studies averaging null results that would have to be added to a given set of studies to reduce the (one-tailed) combined significance level (i.e., p-value) to a particular alpha level, which can be specified via the alpha argument (0.05 by default). The calculation is based on Stouffer&#x27;s method for combining p-values and is described in Rosenthal (1979). Note that the method is primarily of interest for historical reasons, but the other methods described below are more closely aligned with the way meta-analyses are typically conducted in practice.</p><h3 class="rd-sub">Orwin Method</h3><p>The Orwin method (type=&quot;Orwin&quot;) calculates the minimum number of studies averaging null results that would have to be added to a given set of studies to reduce the pooled estimate to a target value (as specified via the target argument). The method is described in Orwin (1983). When vi (or sei) is not specified, the method is based on the unweighted average of the estimates; otherwise, the method uses the inverse-variance weighted average. If the target argument is not specified, then the target value will be equal to the (unweighted) average of the estimates divided by 2 (which is entirely arbitrary and will always lead to a fail-safe N number that is equal to $k$). One should really set target to a value that reflects a pooled estimate that would be considered to be practically irrelevant. Note that if target has the opposite sign as the actually observed average, then its sign is automatically flipped.</p><h3 class="rd-sub">Rosenberg Method</h3><p>The Rosenberg method (type=&quot;Rosenberg&quot;) calculates the minimum number of studies averaging null results that would have to be added to a given set of studies to reduce the significance level (i.e., p-value) of the pooled estimate (as estimated based on an equal-effects model) to a particular alpha level, which can be specified via the alpha argument (0.05 by default). The method is described in Rosenberg (2005). Note that the p-value is calculated based on a standard normal distribution (instead of a t-distribution, as suggested by Rosenberg, 2005), but the difference is typically negligible.</p><h3 class="rd-sub">General Method</h3><p>This method is a generalization of the methods by Orwin and Rosenberg (see Viechtbauer, 2024). By default (i.e., when target is not specified), it calculates the minimum number of studies averaging null results that would have to be added to a given set of studies to reduce the significance level (i.e., p-value) of the pooled estimate (as estimated based on a chosen model) to a particular alpha level, which can be specified via the alpha argument (0.05 by default). The type of model that is used in the calculation is chosen via the method argument. If this is unspecified, then a random-effects model is automatically used (using method=&quot;REML&quot;) or the method that was used in fitting the model (see rma_uni for options). Therefore, when setting method=&quot;EE&quot;, then an equal-effects model is used, which yields (essentially) identical results as Rosenberg&#x27;s method.</p><p>If target is specified, then the method calculates the minimum number of studies averaging null results that would have to be added to a given set of studies to reduce the pooled estimate (as estimated based on a chosen model) to a target value (as specified via the target argument). As described above, the type of model that is used in the calculation is chosen via the method argument. When setting method=&quot;EE&quot;, then an equal-effects model is used, which yields (essentially) identical results as Orwin&#x27;s method with inverse-variance weights.</p><p>The method uses an iterative algorithm for calculating the fail-safe N, which can be computationally expensive especially when N is large. By default, the method uses approximate (but faster) calculations, but when setting exact=True, the method uses exact (but slower) calculations. The difference between the two is typically negligible. If N is larger than $10^7$, then the calculated number is given as &gt;1e+07.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;fsn&quot;</code>. The object is a list containing the following components (some of which may be <code>NA</code> if they are not applicable to the chosen method):</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>type</code></td><td><code>type</code></td><td>the type of method used.</td></tr><tr><td><code>fsnum</code></td><td><code>fsnum</code></td><td>the calculated fail-safe N.</td></tr><tr><td><code>est</code></td><td><code>est</code></td><td>the pooled estimate based on the observed studies (also available as meanes).</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>the estimated amount of heterogeneity based on the observed studies.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the p-value of the observed results.</td></tr><tr><td><code>alpha</code></td><td><code>alpha</code></td><td>the specified target alpha level.</td></tr><tr><td><code>target</code></td><td><code>target</code></td><td>the target pooled estimate.</td></tr><tr><td><code>est_fsn</code></td><td><code>est.fsn</code></td><td>the pooled estimate when combining the observed studies with those in the file drawer.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>the estimated amount of heterogeneity when combining the observed studies with those in the file drawer.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the p-value when combining the observed studies with those in the file drawer.</td></tr><tr><td><code>method, ub_sign, digits</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>If the significance level of the pooled estimate is already above the specified alpha level or if the pooled estimate is already below the target value for the given set of studies, then the fail-safe N value is zero.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Rosenthal, R. (1979). The &quot;file drawer problem&quot; and tolerance for null results. Psychological Bulletin, 86(3), 638-641. <a href="https://doi.org/10.1037/0033-2909.86.3.638">https://doi.org/10.1037/0033-2909.86.3.638</a></li><li>Orwin, R. G. (1983). A fail-safe N for effect size in meta-analysis. Journal of Educational Statistics, 8(2), 157-159. <a href="https://doi.org/10.3102/10769986008002157">https://doi.org/10.3102/10769986008002157</a></li><li>Rosenberg, M. S. (2005). The file-drawer problem revisited: A general weighted method for calculating fail-safe numbers in meta-analysis. Evolution, 59(2), 464-468. <a href="https://doi.org/10.1111/j.0014-3820.2005.tb01004.x">https://doi.org/10.1111/j.0014-3820.2005.tb01004.x</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2024). A fail-safe N computation based on the random-effects model. Annual Meeting of the Society for Research Synthesis Methodology, Amsterdam, The Netherlands. <a href="https://www.wvbauer.com/lib/exe/fetch.php/talks:2024_viechtbauer_srsm_fail_safe_n.pdf">https://www.wvbauer.com/lib/exe/fetch.php/talks:2024_viechtbauer_srsm_fail_safe_n.pdf</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="../ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="../trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="../tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="../selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/fsn.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit equal-effects model
print(rma("yi", "vi", data=dat, method="EE"))
yi, vi = dat["yi"], dat["vi"]
### fail-safe N computations
print(fsn(yi, vi))
print(fsn(yi, type="Orwin", target=np.log(0.95)))  # target corresponds to a 5% risk reduction
print(fsn(yi, vi, type="Orwin", target=np.log(0.95)))  # Orwin's method with 1/vi weights
print(fsn(yi, vi, type="General", target=np.log(0.95), method="EE"))  # like Orwin's method
print(fsn(yi, vi, type="Rosenberg"))
print(fsn(yi, vi, type="General", method="EE"))  # like Rosenberg's method
print(fsn(yi, vi, type="General"))  # based on a random-effects model
print(fsn(yi, vi, type="General", target=np.log(0.95)))  # based on a random-effects model
### fit a random-effects model and use fsn() on the model object
res = rma("yi", "vi", data=dat)
print(fsn(res))
print(fsn(res, target=np.log(0.95)))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (107 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=&quot;EE&quot;))</code></p><pre class="out">Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.12%
H^2 (total variability / sampling variability):  12.69

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4303  0.0405  -10.6247  &lt;.0001  -0.5097  -0.3509  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi))</code></p><pre class="out">Fail-safe N Calculation Using the Rosenthal Approach

Observed Significance Level: &lt;.0001
Target Significance Level:   0.05

Fail-safe N: 598</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, type=&quot;Orwin&quot;, target=np.log(0.95)))</code></p><pre class="out">Fail-safe N Calculation Using the Orwin Approach

Average Effect Size: -0.7407
Target Effect Size:  -0.0513

Fail-safe N: 175</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;Orwin&quot;, target=np.log(0.95)))</code></p><pre class="out">Fail-safe N Calculation Using the Orwin Approach

Average Effect Size: -0.4303
Target Effect Size:  -0.0513

Fail-safe N: 97</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;General&quot;, target=np.log(0.95), method=&quot;EE&quot;))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.4303 (with file drawer: -0.0509)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.0003)
Target Effect Size:          -0.0513

Fail-safe N: 97</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;Rosenberg&quot;))</code></p><pre class="out">Fail-safe N Calculation Using the Rosenberg Approach

Average Effect Size:         -0.4303
Observed Significance Level:  &lt;.0001
Target Significance Level:    0.05

Fail-safe N: 370</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;General&quot;, method=&quot;EE&quot;))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.4303 (with file drawer: -0.0146)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.0503)
Target Significance Level:    0.05

Fail-safe N: 370</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;General&quot;))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.7145 (with file drawer: -0.2112)
Amount of Heterogeneity:      0.3132 (with file drawer:  0.4214)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.0543)
Target Significance Level:    0.05

Fail-safe N: 26</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(yi, vi, type=&quot;General&quot;, target=np.log(0.95)))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.7145 (with file drawer: -0.0508)
Amount of Heterogeneity:      0.3132 (with file drawer:  0.3516)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.3109)
Target Effect Size:          -0.0513

Fail-safe N: 138</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(res))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.7145 (with file drawer: -0.2112)
Amount of Heterogeneity:      0.3132 (with file drawer:  0.4214)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.0543)
Target Significance Level:    0.05

Fail-safe N: 26</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fsn(res, target=np.log(0.95)))</code></p><pre class="out">Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.7145 (with file drawer: -0.0508)
Amount of Heterogeneity:      0.3132 (with file drawer:  0.3516)
Observed Significance Level:  &lt;.0001 (with file drawer:  0.3109)
Target Effect Size:          -0.0513

Fail-safe N: 138</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fsn.html#examples">the examples of the R help page <code>fsn</code></a>.</p>
```
