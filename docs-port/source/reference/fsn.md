```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fsn`

```{raw} html
<p class="rd-title sig-summary">Fail-Safe N Analysis (File Drawer Analysis)</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fsn(</span><span class="sig-l">    x, vi=None, sei=None, type=None, alpha=0.05, target=None, method=None,</span><span class="sig-l">    exact=False, verbose=False, digits=None, data=None, subset=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L1055-L1343">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/fsn.html"><code>fsn</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Fail-safe N (file drawer analysis).

Computes the minimum number of studies averaging null results that would have to be added
to the observed studies to overturn the conclusion of a meta-analysis (Rosenthal, Orwin,
Rosenberg, or a general method). R: ``fsn()``.

The fail-safe N is not an estimate of the number of missing studies; it only says how many
studies would have to be hiding in file drawers for the finding to change.

Parameters
----------
x : array_like or RmaUni
    Effect size estimates, or a fitted model from :func:`rma` without moderators (then
    ``type=&quot;General&quot;`` is used).
vi : array_like or None, default None
    Sampling variances. Ignored (with a warning) when ``x`` is a model.
sei : array_like or None, default None
    Standard errors (only one of ``vi`` and ``sei`` is needed).
type : {&quot;Rosenthal&quot;, &quot;Orwin&quot;, &quot;Rosenberg&quot;, &quot;General&quot;} or None, default None
    Method. If None, &quot;Rosenthal&quot; for a vector input and &quot;General&quot; for a model. Rosenthal
    reduces the one-tailed combined p-value (Stouffer&#x27;s method) to ``alpha``; Orwin reduces
    the (weighted if ``vi`` is given) average to ``target``; Rosenberg reduces the p-value
    of the equal-effects pooled estimate to ``alpha``; &quot;General&quot; does either for a chosen
    model (``method``).
alpha : float, default 0.05
    Target significance level (Rosenthal, Rosenberg, General).
target : float or None, default None
    Target pooled estimate (Orwin, General). For Orwin the default is half the average
    estimate, which is arbitrary; set it to a practically irrelevant value. A target with
    the opposite sign to the observed average is sign-flipped.
method : str or None, default None
    Model fitting method for ``type=&quot;General&quot;`` (for example &quot;REML&quot; or &quot;EE&quot;). Default is
    &quot;REML&quot; or the method of the fitted model.
exact : bool, default False
    For ``type=&quot;General&quot;``, use exact (slower) instead of approximate (faster) calculations.
verbose : bool, default False
    Whether to print progress of the calculations for ``type=&quot;General&quot;``.
digits : int or None, default None
    Number of decimal places used when printing.
data : dict or data frame, optional
    Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
subset : array_like or str, optional
    Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
    name of such a column in ``data``. Only used with vector input; ignored with a warning when
    ``x`` is a model (R: ``subset``).
**ddd
    Further arguments, for example ``pool`` (&quot;stouffer&quot; or &quot;fisher&quot;, default &quot;stouffer&quot;)
    and ``interval``/``tol``/``maxiter`` for the root search. Any argument R does not know
    here is disregarded with a warning, as in R.

Returns
-------
BiasResult
    Object with attributes ``type``, ``fsnum`` (the fail-safe N), ``pval``, ``alpha``,
    ``target``, ``meanes`` (average estimate, Orwin) and, for ``type=&quot;General&quot;``, ``est``,
    ``tau2`` and ``method``.

Notes
-----
If the observed result is already non-significant (or already below the target), the
fail-safe N is zero. For ``type=&quot;General&quot;`` values above 10^7 are reported as &quot;&gt;1e+07&quot;.

References
----------
Rosenthal, R. (1979). The file drawer problem and tolerance for null results.
Psychological Bulletin, 86, 638-641.

Orwin, R. G. (1983). A fail-safe N for effect size in meta-analysis. Journal of Educational
Statistics, 8, 157-159.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; mf.fsn(yi, vi).fsnum
158.0
&gt;&gt;&gt; mf.fsn(yi, vi, type=&quot;Orwin&quot;, target=0.1).fsnum
30.0
&gt;&gt;&gt; mf.fsn(res).type
&#x27;General&#x27;

See Also
--------
trimfill, regtest, tes</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class BiasResult (kind &quot;fsn&quot;) with attribute access (for example res.fsnum). Some components may be nan if they are not applicable to the chosen method. The results are formatted with render_fsn() and printed with print().</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>tau2_fsn</code></td><td><code>tau2.fsn</code></td><td>the estimated amount of heterogeneity when combining the observed studies with those in the file drawer.</td></tr><tr><td><code>pval_fsn</code></td><td><code>pval.fsn</code></td><td>the p-value when combining the observed studies with those in the file drawer.</td></tr></tbody></table></div>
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
<ul class="see-also"><li><a href="regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="ranktest.html"><code>ranktest</code></a>: rank correlation test for funnel plot asymmetry</li><li><a href="trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.12%
H^2 (total variability / sampling variability):  12.69

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4303  0.0405  -10.6247  <.0001  -0.5097  -0.3509  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Fail-safe N Calculation Using the Rosenthal Approach

Observed Significance Level: <.0001
Target Significance Level:   0.05

Fail-safe N: 598


Fail-safe N Calculation Using the Orwin Approach

Average Effect Size: -0.7407
Target Effect Size:  -0.0513

Fail-safe N: 175


Fail-safe N Calculation Using the Orwin Approach

Average Effect Size: -0.4303
Target Effect Size:  -0.0513

Fail-safe N: 97


Fail-safe N Calculation Using the General Approach

Average Effect Size:         -0.4303 (with file drawer: -0.0509)
Observed Significance Level:  <.0001 (with file drawer:  0.0003)
Target Effect Size:          -0.0513

Fail-safe N: 97


Fail-safe N Calculation Using the Rosenberg Approach

Average Effect Size:         -0.4303
Observed Significance Level:  <.0001
Target Significance Level:    0.05

Fail-safe N: 370
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/fsn.html#examples">the examples of the R help page <code>fsn</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;publication-bias and diagnostic tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif&quot;, matched: 591 of 603 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>publication-bias and diagnostic tests: trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif</dd>
<dt>R reference cases</dt><dd>603</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>591 of the 603 R cases matched, 12 did not; 51 of the 603 are R errors, which Python also raised with the same text in 51; largest relative gap among passing value cases 6.1e-11 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>hettest with two studies (1 case): the score statistic is 0.05301153671 where R gives 0.05085059172 (relative 4.3e-2). vif on rma_ls fits (7 cases): relative gaps 7e-7 to 5.8e-6. vif on rma_mv and DL fits (4 cases): relative gaps just above 1e-10, up to 9.8e-10.</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">vif(sim) is not covered. No per-case tolerance override. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</dd>
<dt>R reference cases</dt><dd>47</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>47 of the 47 R cases matched, 0 did not; 1 of the 47 are R errors, which Python also raised with the same text in 1 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">3 to 5 cases per function on three data sets (bcg, hackshaw1998, egger2001). Counted apart from the influence and bias groups. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#bias">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fsn(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/fsn.html"><code>fsn</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/fsn.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/fsn.html"><code>fsn</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> fsn(type=&quot;General&quot;) draws random numbers, so it moves the random stream and its result changes in the last digits from call to call</p><p class="note-on-r"><strong>Note on R:</strong> fsn() on rma.mh and rma.peto fits stops in `&amp;&amp;`</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/fsn.html"><code>fsn</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/fsn.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>fsn</code>.</p>
<p>R help page: <a href="topics/fsn.html"><code>fsn</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
