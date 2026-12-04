```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcov_deltamethod`

```{raw} html
<p class="rd-title sig-summary">Extract the Estimates and Variance-Covariance Matrix from deltamethod Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcov_deltamethod(object, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L540-L544">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html"><code>methods.deltamethod</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: vcov.deltamethod(): var-cov matrix of the transformed coefficients (names when fun returned names).</pre></details><h4 class="py-notes-h">Examples</h4><p>This page has no examples; see examples/rd/deltamethod.py.</p><h4 class="py-notes-h">Value: the Python result</h4><p>Either a vector with the transformed estimates (a NamedVec, named by the row names of the results table) or a variance-covariance matrix (with row and column names when fun returned names).</p></div>
```

## Description

```{raw} html
<p>Methods for objects returned by deltamethod (R class &quot;deltamethod&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'deltamethod'
coef_deltamethod(object, **ddd)
# S3 method for class 'deltamethod'
vcov_deltamethod(object, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>an object returned by deltamethod (R class &quot;deltamethod&quot;).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored, as in R.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The coef function extracts the transformed estimates from deltamethod objects. The vcov function extracts the corresponding variance-covariance matrix.</p>
```

## Value

```{raw} html
<p>Either a vector with the transformed estimates or a variance-covariance matrix.</p>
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
<ul class="see-also"><li><a href="deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong). Its group was also run in a translation test (4 tests, each against a stored R <code>metafor</code> 5.3-4 output file on simulated data; in the run for this documentation build 2 passed, 2 failed). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcov_deltamethod(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html"><code>methods.deltamethod</code></a> (<a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vcov.html"><code>vcov</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.deltamethod</code>.</p>
<p>R help page: <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.deltamethod</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
