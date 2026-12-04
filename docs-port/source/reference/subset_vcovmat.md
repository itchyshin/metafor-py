```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `subset_vcovmat`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;vcovmat&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.subset_vcovmat(x, i=None, j=None, drop=True)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L243-L262">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html"><code>methods.vcovmat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``[.vcovmat``: matrix subsetting that keeps the &#x27;vcovmat&#x27; class while the result is still a matrix.
With drop=True a single row/column gives a named vector (:class:`NamedVec`) and a single cell a float.</pre></details><h4 class="py-notes-h">Return value</h4><p>format_vcovmat returns the printed text as a string; subset_vcovmat returns the selected part (a vcovmat matrix while the result is still a matrix).</p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section for this topic.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, the print method is the function format_vcovmat, which returns the text; print it with print(format_vcovmat(V)).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>The R print method is based on the code from print.table with some minor tweaks.</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;vcovmat&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'vcovmat'
format_vcovmat(x, digits=4, tol=None, zero=".", na="NA")
# S3 method for class 'vcovmat'
subset_vcovmat(x, i=None, j=None, drop=True)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;vcovmat&quot;.<br><span class="small">Python: A matrix made with as_vcovmat (or returned by vcalc, rcalc or vcov_mat); a plain 2-D array also works.</span></td></tr><tr data-args="" data-r="digits"><td><em>not an argument of subset_vcovmat</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is 4).<br><span class="small">Python: taken by <a href="format_vcovmat.html"><code>format_vcovmat</code></a> (<code>digits</code>, default <code>4</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="tol"><td><em>not an argument of subset_vcovmat</em></td><td><code>tol</code></td><td><code>n/a</code></td><td>numeric value giving the tolerance for values that will be considered to be zeros.<br><span class="small">Python: None means 10 times the machine epsilon, as in R.</span><br><span class="small">Python: taken by <a href="format_vcovmat.html"><code>format_vcovmat</code></a> (<code>tol</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="zero"><td><em>not an argument of subset_vcovmat</em></td><td><code>zero</code></td><td><code>n/a</code></td><td>character string to represent zero values.<br><span class="small">Python: taken by <a href="format_vcovmat.html"><code>format_vcovmat</code></a> (<code>zero</code>, default <code>&quot;.&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="na"><td><em>not an argument of subset_vcovmat</em></td><td><code>na</code></td><td><code>n/a</code></td><td>character string to represent missing values.<br><span class="small">Python: Differs from R, whose default is &quot;&quot; (missing values printed as blanks); pass na=&quot;&quot; to get R&#x27;s output.</span><br><span class="small">Python: taken by <a href="format_vcovmat.html"><code>format_vcovmat</code></a> (<code>na</code>, default <code>&quot;NA&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="i" data-r="i"><td><code>i</code></td><td><code>i</code></td><td><code>None</code></td><td>indices to select rows/columns.<br><span class="small">Python: 0-based integer positions, boolean masks, slices, or row/column names.</span></td></tr><tr data-args="j" data-r="j"><td><code>j</code></td><td><code>j</code></td><td><code>None</code></td><td>indices to select rows/columns.<br><span class="small">Python: 0-based integer positions, boolean masks, slices, or row/column names.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of subset_vcovmat</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Only the explicit arguments listed here are accepted.</span></td></tr><tr data-args="drop" data-r="..."><td><code>drop</code></td><td><code>...</code></td><td><code>True</code></td><td><strong>In R passed through <code>...</code> (as <code>drop</code>).</strong> subset_vcovmat: as in R&#x27;s matrix subsetting, a single row or column gives a named vector and a single cell a number; drop=False keeps a matrix.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>When printing a &quot;vcovmat&quot; object, values equal to zero are printed by default as a period. This makes it easier to see the structure of the variance-covariance matrix, which often has a block-diagonal structure. Values sufficiently close to zero are also treated as zero. This is controlled by the tol argument, which, if unspecified, is set by default to 10 times the machine epsilon.</p>
```

## Note

```{raw} html
<p>To turn a matrix x of class &quot;vcovmat&quot; into a regular matrix, use np.asarray(x).</p>
```

## Author

```{raw} html
<p>The <code>print</code> method is based on the code from <code>print.table</code> with some minor tweaks.</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="vcalc.html"><code>vcalc</code></a>: build a covariance matrix for dependent effect sizes</li><li><a href="rcalc.html"><code>rcalc</code></a>: covariance matrix of dependent correlation coefficients</li><li><a href="as_vcovmat.html"><code>as_vcovmat</code></a>: give a matrix the class of the covariance matrices that vcov returns</li><li><a href="vcov_mat.html"><code>vcov_mat</code></a>: covariance matrix of the coefficients, the observed outcomes, the fitted values or the residuals</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (19 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.subset_vcovmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html"><code>methods.vcovmat</code></a> (<a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/subset_vcovmat.html"><code>subset_vcovmat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.vcovmat.html"><code>methods.vcovmat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>[.vcovmat</code>.</p>
<p>R help page: <a href="topics/methods.vcovmat.html"><code>methods.vcovmat</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.vcovmat</code> under Other Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
