```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_data_frame_list_confint`

```{raw} html
<p class="rd-title sig-summary">Methods for confint.rma Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_data_frame_list_confint(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L456-L464">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html"><code>methods.confint.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.data.frame.list.confint.rma(): rbind() of the tables of a list of confint.rma objects.</pre></details><h4 class="py-notes-h">Details</h4><p>The functions stack the tables of a confint() result into one table with columns estimate, ci.lb and ci.ub and one row per parameter (row names as in R).</p><h4 class="py-notes-h">Return value</h4><p>A table (2-D array with row and column names, comparable to an R data frame); None when no table is selected.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="confint.html"><code>confint</code></a>: confidence intervals for variance components and coefficients</li><li><a href="as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;confint.rma&quot; and &quot;list.confint.rma&quot; (the results of confint() on fitted models).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'confint.rma'
as_data_frame_confint(x, fixed=None, random=None)
# S3 method for class 'list.confint.rma'
as_data_frame_list_confint(x)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object returned by confint() for a fitted model (R class &quot;confint.rma&quot;) or a list of such objects, as returned by confint() for models with several variance components (R class &quot;list.confint.rma&quot;).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="" data-r=""><td><code>fixed</code><br><em>not an argument of as_data_frame_list_confint</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Include the table for the fixed effects (only for as_data_frame_confint).<br><span class="small">Python: taken by <a href="as_data_frame_confint.html"><code>as_data_frame_confint</code></a> (<code>fixed</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>random</code><br><em>not an argument of as_data_frame_list_confint</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Include the table for the variance components (only for as_data_frame_confint).<br><span class="small">Python: taken by <a href="as_data_frame_confint.html"><code>as_data_frame_confint</code></a> (<code>random</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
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
<p class="small own-example">A short example that calls <code>as_data_frame_list_confint</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, rma_mv, confint, as_data_frame_list_confint

# schools nested in districts: a model with two variance components
dat = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat)

# one confidence interval table per variance component, then all of them stacked into one matrix
ci = confint(res)
print(ci)
print(as_data_frame_list_confint(ci))   # rows: sigma^2.1, sigma.1, sigma^2.2, sigma.2
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


          estimate  ci.lb  ci.ub 
sigma^2.1   0.0651 0.0222 0.2072 
sigma.1     0.2551 0.1491 0.4552 

          estimate  ci.lb  ci.ub 
sigma^2.2   0.0327 0.0163 0.0628 
sigma.2     0.1809 0.1276 0.2507 

[[0.06506194 0.02223279 0.20724173]
 [0.25507243 0.14910664 0.4552381 ]
 [0.03273652 0.01627353 0.06282546]
 [0.18093235 0.12756774 0.25065007]]
```

```{raw} html
<p class="small">The example of the help page <code>methods.confint.rma</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.confint.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rma_mv, vcalc, confint
from metafor import as_data_frame
from metafor import confint_rma_mv

### copy data into 'dat'
dat = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)
### fit random-effects model
res = rma("yi", "vi", data=dat)

### get 95% CI for tau^2, tau, I^2, and H^2
sav = confint(res)
print(sav)
### turn object into a regular data frame
print(as_data_frame(sav))

### multivariate model (Berkey et al. 1998)
### copy data into 'dat'
dat = load_dataset("dat.berkey1998")
### construct the block diagonal var-cov matrix of the estimates based on variables v1i and v2i
V = vcalc(vi=1, cluster="author", rvars=["v1i", "v2i"], data=dat)
### fit multivariate model
res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
### get 95% CI for variance components and correlation
sav = confint_rma_mv(res)
print(sav)
### turn object into a regular data frame
print(as_data_frame(sav))
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 

[[ 0.31324333  0.11969531  1.11148626]
 [ 0.55968145  0.3459701   1.05427049]
 [92.22138607 81.91772272 97.67808961]
 [12.8557608   5.53027688 43.06798411]]

        estimate  ci.lb  ci.ub 
tau^2.1   0.0327 0.0095 0.2068 
tau.1     0.1807 0.0974 0.4547 

        estimate  ci.lb  ci.ub 
tau^2.2   0.0117 0.0001 0.1114 
tau.2     0.1083 0.0098 0.3338 

    estimate   ci.lb  ci.ub 
rho   0.6088 -0.5996 1.0000 

[[ 3.26513205e-02  9.48949768e-03  2.06777604e-01]
 [ 1.80696764e-01  9.74140528e-02  4.54728055e-01]
 [ 1.17330230e-02  9.59730957e-05  1.11442905e-01]
 [ 1.08319080e-01  9.79658592e-03  3.33830653e-01]
 [ 6.08798575e-01 -5.99643854e-01  1.00000000e+00]]
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html#examples">the examples of the R help page <code>methods.confint.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (19 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_data_frame_list_confint(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html"><code>methods.confint.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.confint.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/as_data_frame_list_confint.html"><code>as_data_frame_list_confint</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.confint.rma.html"><code>methods.confint.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.data.frame.list.confint.rma</code>.</p>
<p>R help page: <a href="topics/methods.confint.rma.html"><code>methods.confint.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.confint.rma</code> under Other Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
