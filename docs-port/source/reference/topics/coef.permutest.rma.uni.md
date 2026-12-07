---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `coef.permutest.rma.uni`

```{raw} html
<p class="rd-title">Extract the Model Coefficient Table from &#x27;permutest.rma.uni&#x27; Objects</p><p class="small">R help page <a href="coef.permutest.rma.uni.html"><code>coef.permutest.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/coef.permutest.rma.uni.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>coef.permutest.rma.uni</code>.</p><p class="note">No exported Python function is documented on this help page.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Note</h4><p>When the model was fitted with test=&quot;t&quot;, test=&quot;knha&quot;, test=&quot;hksj&quot;, or test=&quot;adhoc&quot;, then zval is called tval in the data frame that is returned by the R function (in Python the field is still zval, and the test field of the result tells which statistic it is).</p><h4 class="py-notes-h">Value: the Python result</h4><p>In R, a data frame with the elements below. In Python the same values are attributes of the PermutestRmaUni object returned by permutest().</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to extract the estimated model coefficients, corresponding standard errors, test statistics, p-values (based on the permutation tests), and confidence interval bounds from the results of permutest() (R class &quot;permutest.rma.uni&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'permutest.rma.uni'
coef(x, type=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not available</em></td><td><code>object</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> the result of permutest() (R class &quot;permutest.rma.uni&quot;).<br><span class="small">Python: coef() does not accept permutest() results in Python yet; read the fields of the result directly.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No method exists yet.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>A data frame with the following elements:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>beta</code></td><td><code>estimate</code></td><td>estimated model coefficient(s).</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard error(s).</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>corresponding test statistic(s).</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>p-value(s) based on the permutation test(s).</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the (permutation-based) confidence interval(s).</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the (permutation-based) confidence interval(s).</td></tr></tbody></table><p>When the model was fitted with <code>test=&quot;t&quot;</code>, <code>test=&quot;knha&quot;</code>, <code>test=&quot;hksj&quot;</code>, or <code>test=&quot;adhoc&quot;</code>, then <code>zval</code> is called <code>tval</code> in the data frame that is returned by the function.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../permutest.html"><code>permutest</code></a>: permutation tests of the model coefficients</li><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../coef.html"><code>coef</code></a>: the estimated model coefficients</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/coef.permutest.rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, permutest, coef
import numpy as np
from metafor import escalc, rma

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)

### carry out permutation test
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
rng = np.random.default_rng(1234)  # R: set.seed(1234)
sav = permutest(res, rng=rng)
print(coef(sav).to_pandas())
# ---- end of the part not run by default ----
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (4 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(coef(sav).to_pandas())</code></p><pre class="out">         estimate         se      zval   pval      ci.lb      ci.ub
intrcpt -3.545505  29.095880 -0.121856  0.915 -60.572382  53.481371
ablat   -0.028011   0.010234 -2.737069  0.016  -0.048070  -0.007953
year     0.001908   0.014684  0.129909  0.915  -0.026872   0.030687</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/coef.permutest.rma.uni.html#examples">the examples of the R help page <code>coef.permutest.rma.uni</code></a>.</p>
```
