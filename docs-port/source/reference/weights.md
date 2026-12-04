```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `weights`

```{raw} html
<p class="rd-title sig-summary">Compute Weights for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.weights(x, *a, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L69-L72">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html"><code>weights.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Weights given to the estimates when fitting a model.

Covers :func:`rma_uni` fits and, through the same ``metafor.weights`` entry point, :func:`rma_mh` and
:func:`rma_peto` fits. R: ``weights()``.

Parameters
----------
x : RmaUni, RmaMh or RmaPeto
    A fitted model.
type : {&quot;diagonal&quot;, &quot;matrix&quot;}, default &quot;diagonal&quot;
    Return only the diagonal of the weight matrix or the whole matrix.
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value the model was fitted with (``na_action`` of the fitting function, &quot;na.omit&quot; unless given).

Returns
-------
numpy.ndarray
    With ``type=&quot;diagonal&quot;``, the weights in percent (they add up to 100). With ``type=&quot;matrix&quot;``, the
    weight matrix, which is always diagonal for these model types.

Notes
-----
For a random-effects fit the weights are proportional to ``1 / (vi + tau2)``; for an equal-effects fit to
``1 / vi``. Unweighted fits give every study the weight 1/k.

See Also
--------
hatvalues, influence

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; w = mf.weights(res)
&gt;&gt;&gt; np.round(w, 2)
array([14.64, 11.14, 17.38, 12.65,  8.19, 21.37, 14.64])
&gt;&gt;&gt; round(float(w.sum()), 6)
100.0
&gt;&gt;&gt; mf.weights(res, type=&quot;matrix&quot;).shape
(7, 7)</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>Either a vector (numpy array; for weights_mv a vector keyed by the study labels) with the diagonal elements of the weight matrix or the entire weight matrix (for weights_mv returned as a tuple (matrix, slab)). When only the diagonal elements are returned, they are given in % (and they add up to 100%).</p><p>When the entire weight matrix is requested, this is always a diagonal matrix for rma_uni, rma_mh and rma_peto fits.</p><p>For rma_mv fits, the structure of the weight matrix depends on the model fitted (i.e., the random effects included and the variance-covariance matrix of the sampling errors) but is often more complex and not just diagonal.</p><p>For intercept-only rma_mv models, one can also take the sum over the rows in the weight matrix, which are actually the weights assigned to the estimates when estimating the model intercept. These weights can be obtained with type=&quot;rowsum&quot; (as with type=&quot;diagonal&quot;, they are also given in %). See <a href="https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models">https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models</a> for a discussion of this.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Functions to compute the weights given to the estimates during the model fitting for rma_uni, rma_mh, rma_peto, and rma_mv fits.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
weights(x, *a, **kw)
# S3 method for class 'rma.mh'
weights(x, *a, **kw)
# S3 method for class 'rma.peto'
weights(x, *a, **kw)
# S3 method for class 'rma.glmm'
weights(x, *a, **kw)
# S3 method for class 'rma.mv'
weights_mv(x, type="diagonal", na_action=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model: an RmaUni, RmaMh or RmaPeto object for weights, or an RmaMv object for weights_mv. The method is not (yet) implemented for RmaGlmm objects.</td></tr><tr data-args="" data-r="type"><td><em>not an argument of weights</em></td><td><code>type</code></td><td><code>n/a</code></td><td>character string to specify whether to return only the diagonal of the weight matrix (&quot;diagonal&quot;) or the entire weight matrix (&quot;matrix&quot;). For rma_mv fits, this can also be &quot;rowsum&quot; for &#x27;row-sum weights&#x27; (for intercept-only models).<br><span class="small">Python: taken by <a href="weights_mv.html"><code>weights_mv</code></a> (<code>type</code>, default <code>&quot;diagonal&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="a kw" data-r="..."><td><code>*a</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Python has no other arguments here; na_action is explicit.</span><br><span class="small">Python: also accepted here: <code>na_action</code> (How studies with missing values are handled: &quot;na.omit&quot;, &quot;na.exclude&quot; (pads the result with missing values for the omitted studies), &quot;na.pass&quot; or &quot;na.fail&quot;. This replaces R&#x27;s global option getOption(&quot;na.action&quot;).)</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>Either a vector with the diagonal elements of the weight matrix or the entire weight matrix. When only the diagonal elements are returned, they are given in % (and they add up to 100%).</p><p>When the entire weight matrix is requested, this is always a diagonal matrix for objects of class <code>&quot;rma.uni&quot;</code>, <code>&quot;rma.mh&quot;</code>, <code>&quot;rma.peto&quot;</code>.</p><p>For <code>&quot;rma.mv&quot;</code>, the structure of the weight matrix depends on the model fitted (i.e., the random effects included and the variance-covariance matrix of the sampling errors) but is often more complex and not just diagonal.</p><p>For intercept-only <code>&quot;rma.mv&quot;</code> models, one can also take the sum over the rows in the weight matrix, which are actually the weights assigned to the estimates when estimating the model intercept. These weights can be obtained with <code>type=&quot;rowsum&quot;</code> (as with <code>type=&quot;diagonal&quot;</code>, they are also given in %). See here (<a href="https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models">https://www.metafor-project.org/doku.php/tips:weights_in_rma.mv_models</a>) for a discussion of this.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219–254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/weights.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, weights

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### extract the model fitting weights (in %)
print(weights(res))
### extract the weight matrix
print(np.round(np.asarray(weights(res, type="matrix"), dtype=float), 4))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

[ 3.36642046  4.81062111  2.79197411 11.23120343  9.06811406 12.48173125
  4.40081421 12.80196696  8.78482418  7.99192034 11.92384093  2.28358084
  8.06298812]
[[2.2916 0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     3.2747 0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     1.9006 0.     0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     7.6454 0.     0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     6.1729 0.     0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     8.4967 0.     0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     2.9958 0.     0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     8.7147 0.     0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     5.9801 0.
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     5.4403
  0.     0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  8.1169 0.     0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     1.5545 0.    ]
 [0.     0.     0.     0.     0.     0.     0.     0.     0.     0.
  0.     0.     5.4887]]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html#examples">the examples of the R help page <code>weights.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)&quot;, matched: 1103 of 1144 recorded R cases and the record lists gaps (see the gap line); for the group &quot;result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)&quot;, matched: 169 of 175 recorded R cases and the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni and rma_ls (fit, predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, sigma and others)</dd>
<dt>R reference cases</dt><dd>1144</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>1103 of the 1144 R cases matched, 41 did not; 32 of the 1144 are R errors, which Python also raised with the same text in 32; largest relative gap among passing value cases 3.3e-08 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>sigma() is missing for rma_uni and rma_ls (32 cases). Location-scale fits: se.alpha differs by 8e-7 relative (ML) and 2.5e-5 (REML) (4 cases). vcov(type obs or resid) under na.exclude returns fewer rows than R (2 cases). The na.action argument is accepted although R disregards it (3 cases, a implementation extension).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Names are compared only where the Python result carries names; 363 of the 1144 cases are not checked for names. </p>
<dl class="ev">
<dt>Group</dt><dd>result methods of rma_uni fits (predict, anova, confint, regtest, blup, residuals, rstandard, rstudent, hatvalues, fitted, vcov, weights, logLik, AIC, BIC, fitstats)</dd>
<dt>R reference cases</dt><dd>175</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>169 of the 175 R cases matched, 6 did not; 17 of the 175 are R errors, which Python also raised with the same text in 17; largest relative gap among passing value cases 6.1e-11 (kind A) (run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>6 case(s) did not match: 5 with type, length or names of a returned item differ; 1 with numeric difference beyond the tolerance; largest relative gap listed among them 3.6e-05; first ids predict/vcov, anova/X-contrast, anova/att-ls</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#methods">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.weights(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html"><code>weights.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/weights.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/weights.html"><code>weights</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/weights.rma.html"><code>weights.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/weights.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>weights.rma.glmm</code>, <code>weights.rma.mh</code>, <code>weights.rma.mv</code>, <code>weights.rma.peto</code>, <code>weights.rma.uni</code>.</p>
<p>R help page: <a href="topics/weights.rma.html"><code>weights.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
