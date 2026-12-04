---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `print.anova.rma`

```{raw} html
<p class="rd-title">Print Methods for &#x27;anova.rma&#x27; and &#x27;list.anova.rma&#x27; Objects</p><p class="small">R help page <a href="print.anova.rma.html"><code>print.anova.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.anova.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>print.anova.rma</code>, <code>print.list.anova.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../format_list_anova.html"><code>format_list_anova</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../print_list_anova.html"><code>print_list_anova</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The print functions write the text and return None; the format functions return it as a string.</p></div>
```

## Description

```{raw} html
<p>Functions to print the results of anova (R classes &quot;anova.rma&quot; and &quot;list.anova.rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'anova.rma'
x.print(digits=None, file=None, **kw)
# S3 method for class 'list.anova.rma'
print_list_anova(x, digits=None, file=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>The result of anova: a single test (R class &quot;anova.rma&quot;, a ListRma object here) or a list of tests (R class &quot;list.anova.rma&quot;).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer: number of decimal places to which the printed results are rounded (the default is to take the value from the object).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> File-like object to write to (default: standard output).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>For a Wald-type test of one or multiple model coefficients, the output includes the test statistic (either a chi-square or F-value) and the corresponding p-value.</p><p>When testing one or multiple contrasts, the output includes the estimated value of the contrast, its standard error, test statistic (either a z- or a t-value), and the corresponding p-value.</p><p>When comparing two model objects, the output includes:</p><p>the number of parameters in the full and the reduced model.</p><p>the AIC, BIC, AICc, and log-likelihood of the full and the reduced model.</p><p>the value of the likelihood ratio test statistic.</p><p>the corresponding p-value.</p><p>the test statistic of the test for (residual) heterogeneity for the full and the reduced model.</p><p>the estimate of $\tau^2$ from the full and the reduced model. Suppressed for equal-effects models.</p><p>amount (in percent) of heterogeneity in the reduced model that is accounted for in the full model (missing for rma_mv fits). This can be regarded as a pseudo $R^2$ statistic (Raudenbush, 2009). Note that the value may not be very accurate unless $k$ is large (López-López et al., 2014).</p><p>The last two items are not provided when comparing rma_mv models.</p>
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
<ul class="refs"><li>López-López, J. A., Marín-Martínez, F., Sánchez-Meca, J., Van den Noortgate, W., &amp; Viechtbauer, W. (2014). Estimation of the predictive power of the model in mixed-effects meta-regression: A simulation study. British Journal of Mathematical and Statistical Psychology, 67(1), 30--48. <a href="https://doi.org/10.1111/bmsp.12002">https://doi.org/10.1111/bmsp.12002</a></li><li>Raudenbush, S. W. (2009). Analyzing effect sizes: Random effects models. In H. Cooper, L. V. Hedges, &amp; J. C. Valentine (Eds.), The handbook of research synthesis and meta-analysis (2nd ed., pp. 295--315). New York: Russell Sage Foundation.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li></ul>
```
