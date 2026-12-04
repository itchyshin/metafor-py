```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_data_frame_vif`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;vif.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_data_frame_vif(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L471-L490">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html"><code>methods.vif.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.data.frame.vif.rma(): one row per (set of) coefficient(s); a dict(beta=, alpha=) of two frames for a
location-scale model with VIFs for both parts.</pre></details><h4 class="py-notes-h">Return value</h4><p>A data frame (RFrame) with one row per coefficient or set of coefficients and the columns spec (dropped when all specifications are numeric), coefs, m, vif and sif, plus prop when computed. For a location-scale model with VIFs for both parts, a dict(beta=..., alpha=...) of two data frames is returned. as_data_frame(x) dispatches to this method.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="vif.html"><code>vif</code></a>: variance inflation factors, to check for collinear moderators</li><li><a href="as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;vif.rma&quot;.<br><span class="small">Python: The result of vif().</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted.</span></td></tr></tbody></table>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


 ablat    year  allocrandom  allocsystematic 
1.7697  1.9148       2.0858           2.0193 

                coefs m      vif      sif
ablat               2 1 1.769732 1.330313
year                3 1 1.914820 1.383770
allocrandom         4 1 2.085765 1.444218
allocsystematic     5 1 2.019317 1.421027

   spec coefs m    vif    sif 
1 ablat     2 1 1.7697 1.3303 
2 alloc   4:5 2 1.2339 1.0540 
3  year     3 1 1.9148 1.3838 

   spec coefs m      vif      sif
1 ablat     2 1 1.769732 1.330313
2 alloc   4:5 2 1.233922 1.053955
3  year     3 1 1.914820 1.383770
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html#examples">the examples of the R help page <code>methods.vif.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (19 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_data_frame_vif(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html"><code>methods.vif.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.vif.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/as_data_frame_vif.html"><code>as_data_frame_vif</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.vif.rma.html"><code>methods.vif.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.data.frame.vif.rma</code>.</p>
<p>R help page: <a href="topics/methods.vif.rma.html"><code>methods.vif.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.vif.rma</code> under Other Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
