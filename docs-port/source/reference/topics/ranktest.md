---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `ranktest`

```{raw} html
<p class="rd-title">Rank Correlation Test for Funnel Plot Asymmetry</p><p class="small">R help page <a href="ranktest.html"><code>ranktest</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/ranktest.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>ranktest</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../ranktest.html"><code>ranktest</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class &quot;ranktest&quot; (a result object with attributes). The results are formatted and printed with render_ranktest.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated to Python.</p></div>
```

## Description

```{raw} html
<p>Function to carry out the rank correlation test for funnel plot asymmetry.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

ranktest(x, vi=None, sei=None, digits=None, data=None, subset=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector with the effect size estimates or an object of class &quot;rma&quot;.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>vector with the corresponding sampling variances. Ignored if x is an object of class &quot;rma&quot;.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="subset" data-r="subset"><td><code>subset</code></td><td><code>subset</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional (logical or numeric) vector to specify the subset of studies that should be included in the test. Ignored if x is an object of class &quot;rma&quot;.<br><span class="small">Python: Not available in Python yet: select the studies before the call (e.g., ranktest(yi[mask], vi[mask])).</span></td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional data frame containing the variables given to the arguments above.<br><span class="small">Python: Not available in Python yet: pass the columns themselves (e.g., ranktest(dat[&quot;yi&quot;], dat[&quot;vi&quot;])).</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Recognised: exact (see below).</span><br><span class="small">Python: also accepted here: <code>exact</code> (Use the exact p-value of Kendall&#x27;s test when there are no ties (R reads this option from ...).)</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function carries out the rank correlation test as described by Begg and Mazumdar (1994). The test can be used to examine whether the effect size estimates and the corresponding sampling variances are correlated. A high correlation would indicate that the funnel plot is asymmetric, which may be a result of publication bias.</p><p>Via argument x, one can either pass a vector with the effect size estimates to the function (and then the corresponding sampling variances via vi or the standard errors via sei) or an object of class &quot;rma&quot;. When passing a model object to argument x, the model must be a model without moderators (i.e., either an equal- or a random-effects model).</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;ranktest&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>tau</code></td><td><code>tau</code></td><td>the estimated value of Kendall&#x27;s tau rank correlation coefficient.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>the corresponding p-value for the test that the true tau value is equal to zero.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function.</p>
```

## Note

```{raw} html
<p>The method does not depend on the model fitted. Therefore, regardless of the model passed to the function, the results of the rank test will always be the same. See regtest for tests of funnel plot asymmetry that are based on regression models and model dependent.</p><p>The function computes Kendall&#x27;s rank correlation test (as R&#x27;s cor.test with method=&quot;kendall&quot;). If possible, an exact p-value is provided; otherwise, a large-sample approximation is used.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Begg, C. B., &amp; Mazumdar, M. (1994). Operating characteristics of a rank correlation test for publication bias. Biometrics, 50(4), 1088--1101. <a href="https://doi.org/10.2307/2533446">https://doi.org/10.2307/2533446</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../regtest.html"><code>regtest</code></a>: regression test for funnel plot asymmetry</li><li><a href="../trimfill.html"><code>trimfill</code></a>: trim and fill method to estimate the number of missing studies</li><li><a href="../tes.html"><code>tes</code></a>: test of excess significance</li><li><a href="../fsn.html"><code>fsn</code></a>: fail-safe N: how many unpublished null results would overturn the finding</li><li><a href="../selmodel.html"><code>selmodel</code></a>: fit a selection model that allows for publication bias</li><li><a href="../render_ranktest.html"><code>render_ranktest</code></a>: the printed text of a rank correlation test</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/ranktest.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, ranktest

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit random-effects model
res = rma("yi", "vi", data=dat)
### carry out the rank correlation test
print(ranktest(res))
### pass the estimates and sampling variances directly
### can also pass the effect size estimates and corresponding sampling variances to the function
print(ranktest(dat["yi"], dat["vi"]))   # the package has no data= lookup of names here
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (9 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(ranktest(res))</code></p><pre class="out">Rank Correlation Test for Funnel Plot Asymmetry

Kendall&#x27;s tau = 0.0256, p = 0.9524</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(ranktest(dat[&quot;yi&quot;], dat[&quot;vi&quot;]))</code></p><pre class="out">Rank Correlation Test for Funnel Plot Asymmetry

Kendall&#x27;s tau = 0.0256, p = 0.9524</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/ranktest.html#examples">the examples of the R help page <code>ranktest</code></a>.</p>
```
