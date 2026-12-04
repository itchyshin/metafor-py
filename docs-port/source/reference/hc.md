```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `hc`

```{raw} html
<p class="rd-title sig-summary">Meta-Analysis based on the Method by Henmi and Copas (2010)</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.hc(object, digits=None, transf=False, targs=None, control=None, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/bias_tests.py#L1677-L1824">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/hc.html"><code>hc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Henmi-Copas method for a random-effects model (robust to small-study effects).

Computes a pooled estimate based on the inverse-variance weights of an equal-effects model
(so the weights do not become more uniform as heterogeneity grows), while the heterogeneity
(estimated by the DerSimonian-Laird estimator) is still incorporated into the standard error
and confidence interval (Henmi and Copas, 2010). It is a sensitivity analysis for certain
forms of publication bias. R: ``hc()`` (``hc.rma.uni``).

Parameters
----------
object : RmaUni
    A fitted ``rma.uni`` model without moderators.
digits : int or None, default None
    Number of decimal places used when printing. If None, taken from the model.
transf : callable or bool, default False
    Function to transform the estimate and interval bounds (for example ``np.exp``; see also
    the ``transf_*`` functions). False for no transformation.
targs : object or None, default None
    Additional arguments required by ``transf``.
control : dict or None, default None
    Control values for the iterative root search: ``tol`` (default
    ``eps ** 0.25``) and ``maxiter`` (default 1000).
**ddd
    Further arguments (currently unused).

Returns
-------
BiasResult
    Object with attributes ``beta``, ``se``, ``ci_lb``, ``ci_ub`` (Henmi-Copas results),
    ``beta_rma``, ``se_rma``, ``ci_lb_rma``, ``ci_ub_rma`` (from the original model),
    ``tau2`` and ``method`` (the DerSimonian-Laird heterogeneity used) and ``method_rma``.

References
----------
Henmi, M. and Copas, J. B. (2010). Confidence intervals for random effects meta-analysis
and robustness to publication bias. Statistics in Medicine, 29, 2969-2983.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
&gt;&gt;&gt; vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; h = mf.hc(res)
&gt;&gt;&gt; round(float(h.beta), 4), round(float(h.se), 4)
(0.3906, 0.0761)
&gt;&gt;&gt; round(float(h.ci_lb), 4), round(float(h.ci_ub), 4)
(0.2331, 0.548)

See Also
--------
rma, trimfill</pre></details><h4 class="py-notes-h">Note: the Python version</h4><ul><li>The method uses a root-finding search (R&#x27;s uniroot).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;hc.rma.uni&quot; in R; here a result object whose attributes follow R&#x27;s names (&#x27;.&#x27; replaced by &#x27;_&#x27;; res[&#x27;ci.lb&#x27;] also works). Print it with print(render_hc(res)).</p><h4 class="py-notes-h">Examples</h4><p>The R examples translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to obtain a pooled estimate and corresponding confidence interval under a random-effects model using the method described by Henmi and Copas (2010).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

hc(object, digits=None, transf=False, targs=None, control=None, **ddd)
# S3 method for class 'rma.uni'
hc(object, digits=None, transf=False, targs=None, control=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>A fitted rma_uni model without moderators.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>False</code></td><td>Optional function to transform the estimate and the corresponding interval bounds (for example transf=np.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function given to transf.</td></tr><tr data-args="control" data-r="control"><td><code>control</code></td><td><code>control</code></td><td><code>None</code></td><td>Control values for the iterative algorithm (dict with tol and maxiter). If unspecified, default values are used. See Note.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Not used.</span></td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of hc</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="render_hc.html"><code>render_hc</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model given via object must be a model without moderators (an equal- or a random-effects model).</p><p>With the usual methods for fitting a random-effects model (weighted estimation with inverse-variance weights), the weights given to smaller and larger studies become more uniform as the amount of heterogeneity increases. As a consequence, the pooled estimate can become increasingly biased under certain forms of publication bias (where smaller studies on one side of the funnel plot are missing). The method by Henmi and Copas (2010) counteracts this problem by giving a pooled estimate based on the inverse-variance weights of an equal-effects model, which are not affected by the amount of heterogeneity. The amount of heterogeneity is still estimated (with the DerSimonian-Laird estimator) and included in the standard error of the pooled estimate and the confidence interval.</p><p>Currently, hc only handles rma_uni fits. It is therefore a way of conducting a sensitivity analysis after the model has been fitted with rma_uni.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;hc.rma.uni&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>beta</code></td><td>The pooled estimate.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>Corresponding standard error.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>Lower bound of the confidence interval.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>Upper bound of the confidence interval.</td></tr><tr><td><code>beta_rma, se_rma, ci_lb_rma, ci_ub_rma, tau2, tau2_rma, method, method_rma, digits</code></td><td><code>...</code></td><td>some additional elements/values.<br><span class="small">Python: Some additional elements (the results of the original model and the heterogeneity estimates).</span></td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>The method uses a root-finding search. By default, the desired accuracy is $\epsilon^{0.25}$ (machine epsilon to the power 0.25) and the maximum number of iterations is 1000. Both can be changed with control, for example control={&quot;tol&quot;: 1e-8, &quot;maxiter&quot;: 2000}.</p>
```

## Author

```{raw} html
<p>Original code by Henmi and Copas (2010). Corrected for typos by Michael Dewey (lists@dewey.myzen.co.uk). Incorporated into the package with some small adjustments for consistency with the other functions in the package by Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Henmi, M., &amp; Copas, J. B. (2010). Confidence intervals for random effects meta-analysis and robustness to publication bias. Statistics in Medicine, 29(29), 2969-2983. <a href="https://doi.org/10.1002/sim.4029">https://doi.org/10.1002/sim.4029</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/hc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=load_dataset("dat.lee2004"))
print(dat)
### meta-analysis based on log odds ratios
res = rma("yi", "vi", data=dat)
print(res)
### funnel plot as in Henmi and Copas (2010)
funnel(res, yaxis="seinv", refline=0, xlim=(-3, 3), ylim=(0.5, 3.5), steps=7, digits=1, back="white")
### use method by Henmi and Copas (2010) as a sensitivity analysis
print(hc(res))
### back-transform results to odds ratio scale
print(hc(res, transf=np.exp))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


   id        study year ai n1i ci n2i      yi     vi 
1   1      Agarwal 2000 18 100 20 100 -0.1301 0.1303 
2   2      Agarwal 2002  5  50 18  50 -1.6219 0.3090 
3   3     Alkaissi 1999  9  20  7  20  0.4184 0.4218 
4   4     Alkaissi 2002 32 135 31 139  0.0792 0.0825 
5   5        Allen 1994  9  23 10  23 -0.1795 0.3595 
6   6 Andrzejowski 1996 11  18 12  18 -0.2412 0.4838 
7   7       Duggal 1998 69 122 80 122 -0.3805 0.0697 
8   8       Dundee 1986  3  25 12  25 -1.9124 0.5390 
9   9 Ferrera-Love 1996  1  30  1  30  0.0000 2.0690 
10 10       Gieron 1993 11  30 19  30 -1.0931 0.2871 
11 11       Harmon 1999  7  44 16  39 -1.3021 0.2759 
12 12       Harmon 2000  4  47  6  47 -0.4531 0.4643 
13 13           Ho 1996  1  30 13  30 -3.0990 1.1702 
14 14         Rusy 2002 24  40 71  80 -1.6600 0.2294 
15 15         Wang 2002 16  50 53  88 -1.1687 0.1394 
16 16       Zarate 2001 28 110 25 111  0.1610 0.0995 


Random-Effects Model (k = 16; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3526 (SE = 0.2254)
tau (square root of estimated tau^2 value):      0.5938
I^2 (total heterogeneity / total variability):   62.35%
H^2 (total variability / sampling variability):  2.66

Test for Heterogeneity:
Q(df = 15) = 38.4231, p-val = 0.0008

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.6820  0.2013  -3.3877  0.0007  -1.0766  -0.2874  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    method   tau2 estimate     se   ci.lb   ci.ub 
rma   REML 0.3526  -0.6820 0.2013 -1.0766 -0.2874 
hc      DL 0.3325  -0.5145 0.2178 -0.9994 -0.0295 


    method   tau2 estimate  ci.lb  ci.ub 
rma   REML 0.3526   0.5056 0.3408 0.7502 
hc      DL 0.3325   0.5978 0.3681 0.9709
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/hc.html#examples">the examples of the R help page <code>hc</code></a>.</p>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.hc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/hc.html"><code>hc</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/hc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/hc.html"><code>hc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/hc.html"><code>hc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/hc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>hc</code>, <code>hc.rma.uni</code>.</p>
<p>R help page: <a href="topics/hc.html"><code>hc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#publication-bias">Publication Bias</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
