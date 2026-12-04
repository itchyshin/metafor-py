```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_gosh`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;gosh.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_gosh(x, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L232-L257">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.gosh.rma.html"><code>print.gosh.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.gosh.rma().</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>In Python, render_gosh returns the text that R prints, as a string.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>R prints the output and does not return an object. In Python, render_gosh returns the printed text as a string.</p></div>
```

## Description

```{raw} html
<p>Function to print the results of gosh.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'gosh.rma'
render_gosh(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A result obtained with gosh.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Python does not take extra arguments here.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output shows how many model fits were attempted, how many succeeded, and summary statistics (i.e., the mean, minimum, first quartile, median, third quartile, and maximum) for the various measures of (residual) heterogeneity and the model coefficient(s) computed across all of the subsets.</p>
```

## Value

```{raw} html
<p>The function does not return an object.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="gosh.html"><code>gosh</code></a>: fit the model to all (or many) subsets of the studies</li><li><a href="plot_gosh.html"><code>plot_gosh</code></a>: plot the results of the subset fits</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (5 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_gosh(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.gosh.rma.html"><code>print.gosh.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.gosh.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_gosh.html"><code>rtext_gosh</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.gosh.rma.html"><code>print.gosh.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.gosh.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.gosh.rma</code>.</p>
<p>R help page: <a href="topics/print.gosh.rma.html"><code>print.gosh.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.gosh.rma</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
