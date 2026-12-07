---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `methods.anova.rma`

```{raw} html
<p class="rd-title">Methods for &#x27;anova.rma&#x27; Objects</p><p class="small">R help page <a href="methods.anova.rma.html"><code>methods.anova.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>as.data.frame.anova.rma</code>, <code>as.data.frame.list.anova.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../as_data_frame_anova.html"><code>as_data_frame_anova</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../as_data_frame_list_anova.html"><code>as_data_frame_list_anova</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../as_data_frame.html"><code>as_data_frame</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>A data frame (RFrame) with one row per test: for Wald tests of coefficients the columns are coefs, QM (or QS), df and pval (Fval, df1, df2, pval for t- and F-tests); for tests of linear combinations one row per combination; for likelihood ratio tests one row per model with the fit statistics, LRT and pval. as_data_frame(x) dispatches to the right method.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li><li><a href="../as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;anova.rma&quot; and &quot;list.anova.rma&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'anova.rma'
as_data_frame_anova(x)
# S3 method for class 'list.anova.rma'
as_data_frame_list_anova(x)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;anova.rma&quot; or &quot;list.anova.rma&quot;.<br><span class="small">Python: The result of anova(): a Wald test (btt, att, X or Z) or a likelihood ratio test of two models; or a list of such tests (anova with a list for btt or att).</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted.</span></td></tr></tbody></table>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.anova.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, anova
from metafor import as_data_frame

### copy data into 'dat'
dat = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)

### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ alloc + ablat", data=dat)

### test the allocation factor
sav = anova(res, btt="alloc")
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())   # Python: as.data.frame() is as_data_frame()

### test the contrast between levels random and systematic
sav = anova(res, X=[0, 1, -1, 0])
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())

### fit random-effects model
res0 = rma("yi", "vi", data=dat)

### LRT comparing the two models
sav = anova(res, res0, refit=True)
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (33 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.2850, p-val = 0.5260</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">  coefs       QM df      pval
1   2:3 1.285017  2 0.5259714</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">Hypothesis:                                     
1: allocrandom - allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.3260 0.3104 -1.0501 0.2937   

Test of Hypothesis:
QM(df = 1) = 1.1027, p-val = 0.2937</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">                                 hyp   estimate        se      zval      pval
1: allocrandom - allocsystematic = 0 -0.3259536 0.3104031 -1.050098 0.2936731</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">        df     AIC     BIC    AICc   logLik     LRT   pval       QE  tau^2 
Full     5 24.0269 26.8517 32.5984  -7.0135                 26.2034 0.0294 
Reduced  2 29.3302 30.4601 30.5302 -12.6651 11.3032 0.0102 152.2330 0.2800 
             R^2 
Full             
Reduced 89.4967% </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">        df      AIC      BIC     AICc     logLik      LRT       pval        QE
Full     5 24.02692 26.85167 32.59835  -7.013462       NA         NA  26.20344
Reduced  2 29.33015 30.46005 30.53015 -12.665076 11.30323 0.01019428 152.23301
             tau^2      R^2
Full    0.02941209       NA
Reduced 0.28002817 89.49674</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html#examples">the examples of the R help page <code>methods.anova.rma</code></a>.</p>
```
