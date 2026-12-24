```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcov_deltamethod`

```{raw} html
<p class="rd-title sig-summary">Extract the Estimates and Variance-Covariance Matrix from deltamethod Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcov_deltamethod(object, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L551-L555">Source on GitHub</a></p></div>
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
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>vcov.deltamethod (values and dimnames)</dd>
<dt>R reference cases</dt><dd>252</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>252 of the 252 R cases matched, 0 did not; 1 of the 252 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-deltamethod-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun, 6 December 2026: the first comparison gave 817 of 821 and the 5 December record 820 of 821; one fix was made (a call without fun now stops with R&#x27;s own message, &#x27;argument &quot;fun&quot; is missing, with no default&#x27;) and only the Python side was rerun against the same stored R results and the same tolerances: 821 of 821. Not blind: the failing case and R&#x27;s text were known before the fix. It shows that Python now gives R&#x27;s result for these cases, not an independent test. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#dm_vcov_deltamethod_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcov_deltamethod(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html"><code>methods.deltamethod</code></a> (<a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vcov.html"><code>vcov</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.deltamethod</code>.</p>
<p>R help page: <a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
