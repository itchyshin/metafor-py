```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_data_frame_list_anova`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;anova.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_data_frame_list_anova(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L374-L398">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html"><code>methods.anova.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.data.frame.list.anova.rma(): one row per test of anova(x, btt=&lt;list&gt;) / anova(x, att=&lt;list&gt;).</pre></details><h4 class="py-notes-h">Return value</h4><p>A data frame (RFrame) with one row per test: for Wald tests of coefficients the columns are coefs, QM (or QS), df and pval (Fval, df1, df2, pval for t- and F-tests); for tests of linear combinations one row per combination; for likelihood ratio tests one row per model with the fit statistics, LRT and pval. as_data_frame(x) dispatches to the right method.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li><li><a href="as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;anova.rma&quot; or &quot;list.anova.rma&quot;.<br><span class="small">Python: The result of anova(): a Wald test (btt, att, X or Z) or a likelihood ratio test of two models; or a list of such tests (anova with a list for btt or att).</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted.</span></td></tr></tbody></table>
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
<p class="small own-example">A short example that calls <code>as_data_frame_list_anova</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma, anova, as_data_frame_list_anova

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)

# two tests at once: the latitude coefficient, and the two allocation coefficients together
tst = anova(res, btt=[[2], [3, 4]])
print(as_data_frame_list_anova(tst).format())
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim

  coefs       QM df        pval
1     2 8.791003  1 0.003027198
2   3:4 1.285017  2 0.525971402
```

```{raw} html
<p class="small">The example of the help page <code>methods.anova.rma</code>, which this function shares with other functions:</p>
```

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
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.2850, p-val = 0.5260

  coefs       QM df      pval
1   2:3 1.285017  2 0.5259714

Hypothesis:                                     
1: allocrandom - allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.3260 0.3104 -1.0501 0.2937   

Test of Hypothesis:
QM(df = 1) = 1.1027, p-val = 0.2937

                                 hyp   estimate        se      zval      pval
1: allocrandom - allocsystematic = 0 -0.3259536 0.3104031 -1.050098 0.2936731

        df     AIC     BIC    AICc   logLik     LRT   pval       QE  tau^2 
Full     5 24.0269 26.8517 32.5984  -7.0135                 26.2034 0.0294 
Reduced  2 29.3302 30.4601 30.5302 -12.6651 11.3032 0.0102 152.2330 0.2800 
             R^2 
Full             
Reduced 89.4967% 

        df      AIC      BIC     AICc     logLik      LRT       pval        QE
Full     5 24.02692 26.85167 32.59835  -7.013462       NA         NA  26.20344
Reduced  2 29.33015 30.46005 30.53015 -12.665076 11.30323 0.01019428 152.23301
             tau^2      R^2
Full    0.02941209       NA
Reduced 0.28002817 89.49674
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html#examples">the examples of the R help page <code>methods.anova.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (19 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_data_frame_list_anova(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html"><code>methods.anova.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.anova.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/as_data_frame_list_anova.html"><code>as_data_frame_list_anova</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.anova.rma.html"><code>methods.anova.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.data.frame.list.anova.rma</code>.</p>
<p>R help page: <a href="topics/methods.anova.rma.html"><code>methods.anova.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.anova.rma</code> under Other Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
