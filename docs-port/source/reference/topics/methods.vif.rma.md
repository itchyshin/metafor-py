---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `methods.vif.rma`

```{raw} html
<p class="rd-title">Methods for &#x27;vif.rma&#x27; Objects</p><p class="small">R help page <a href="methods.vif.rma.html"><code>methods.vif.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>as.data.frame.vif.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../as_data_frame_vif.html"><code>as_data_frame_vif</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../as_data_frame.html"><code>as_data_frame</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="methods.anova.rma.html"><code>methods.anova.rma</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>A data frame (RFrame) with one row per coefficient or set of coefficients and the columns spec (dropped when all specifications are numeric), coefs, m, vif and sif, plus prop when computed. For a location-scale model with VIFs for both parts, a dict(beta=..., alpha=...) of two data frames is returned. as_data_frame(x) dispatches to this method.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../vif.html"><code>vif</code></a>: variance inflation factors, to check for collinear moderators</li><li><a href="../as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;vif.rma&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'vif.rma'
as_data_frame_vif(x)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;vif.rma&quot;.<br><span class="small">Python: The result of vif().</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted.</span></td></tr></tbody></table>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.vif.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, vif
from metafor import as_data_frame_vif

### copy data into 'dat'
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ ablat + year + alloc", data=dat)

### get variance inflation factors for all individual coefficients
sav = vif(res)
print(sav)
### turn object into a regular data frame
print(as_data_frame_vif(sav).format())

### get VIFs for ablat and year and the generalized VIF for alloc
sav = vif(res, btt=["ablat", "alloc", "year"])
print(sav)
### turn object into a regular data frame
print(as_data_frame_vif(sav).format())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (19 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out"> ablat    year  allocrandom  allocsystematic 
1.7697  1.9148       2.0858           2.0193 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame_vif(sav).format())</code></p><pre class="out">                coefs m      vif      sif
ablat               2 1 1.769732 1.330313
year                3 1 1.914820 1.383770
allocrandom         4 1 2.085765 1.444218
allocsystematic     5 1 2.019317 1.421027</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">   spec coefs m    vif    sif 
1 ablat     2 1 1.7697 1.3303 
2 alloc   4:5 2 1.2339 1.0540 
3  year     3 1 1.9148 1.3838 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame_vif(sav).format())</code></p><pre class="out">   spec coefs m      vif      sif
1 ablat     2 1 1.769732 1.330313
2 alloc   4:5 2 1.233922 1.053955
3  year     3 1 1.914820 1.383770</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html#examples">the examples of the R help page <code>methods.vif.rma</code></a>.</p>
```
