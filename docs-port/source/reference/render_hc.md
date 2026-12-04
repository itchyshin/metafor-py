```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_hc`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;hc.rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_hc(x, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py#L315-L329">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.hc.rma.uni.html"><code>print.hc.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.hc.rma.uni().</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>In Python, render_hc returns the text that R prints, as a string (print it with print()).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>R returns the data frame invisibly. In Python, render_hc returns the printed text as a string.</p></div>
```

## Description

```{raw} html
<p>Function to print the results of hc.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'hc.rma.uni'
render_hc(x, digits=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A result obtained with hc.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer to specify the number of decimal places to which the printed results should be rounded (the default is to take the value from the object).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Python does not take extra arguments here.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output is a table with two rows, the first (labeled rma) corresponding to the results based on the usual estimation method, the second (labeled hc) corresponding to the results based on the method by Henmi and Copas (2010). The table includes the following variables: the method used to estimate $\tau^2$ (always DL for hc); the estimated amount of heterogeneity; the pooled estimate; the corresponding standard error (missing when the transf argument has been used, in which case the column is dropped); the lower and upper confidence interval bounds.</p>
```

## Value

```{raw} html
<p>The function returns the data frame invisibly.</p>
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
<ul class="see-also"><li><a href="hc.html"><code>hc</code></a>: the Henmi and Copas approach to a random-effects meta-analysis</li></ul>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 60 of 61).</strong> This name&#x27;s group (9 exported names) passed a translation test: 61 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 60 passed, 1 skipped. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_hc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.hc.rma.uni.html"><code>print.hc.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.hc.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/rtext_hc.html"><code>rtext_hc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.hc.rma.uni.html"><code>print.hc.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.hc.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.hc.rma.uni</code>.</p>
<p>R help page: <a href="topics/print.hc.rma.uni.html"><code>print.hc.rma.uni</code></a> (translated for Python on this page). Also documented on: <a href="topics/hc.html"><code>hc</code></a>.</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.hc.rma.uni</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
