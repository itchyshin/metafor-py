```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `cmicalc`

```{raw} html
<p class="rd-title sig-summary">Calculate the Bias Correction Factor for SMDs and Related Measures</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.cmicalc(mi, method=&quot;exact&quot;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L291-L298">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html"><code>cmicalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Small-sample bias correction factor (R: cmicalc()).

``method``: ``&quot;exact&quot;`` (gamma-function form), ``&quot;approx&quot;`` (``1 - 3/(4*mi - 1)``), partial matches of
these, or ``True`` / ``False`` (exact / no correction, i.e. 1). Values ``mi &lt;= 1`` give NaN (R: NA).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A numeric vector (numpy array) of the same length as mi.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to calculate the bias correction factor for standardized mean differences and related measures.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

cmicalc(mi, method="exact")
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="mi" data-r="mi"><td><code>mi</code></td><td><code>mi</code></td><td><code>required</code></td><td>Numeric vector (array_like).</td></tr><tr data-args="method" data-r="method"><td><code>method</code></td><td><code>method</code></td><td><code>&quot;exact&quot;</code></td><td>String to specify whether the exact (&quot;exact&quot;) or the approximate (&quot;approx&quot;) formula should be used.<br><span class="small">Python: True / False are also accepted (exact formula / no correction, which gives 1).</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Standardized mean differences (Cohen&#x27;s d values) have a slight positive bias (they tend to be too large on average). Hedges (1981) derived the bias correction factor that makes standardized mean differences unbiased (giving what is commonly called Hedges&#x27; g values).</p><p>The function computes the bias correction factor, using $m_i$ as input. For standardized mean differences, $m_i = n_{1i} + n_{2i} - 2$, where $n_{1i}$ and $n_{2i}$ are the numbers of subjects in the two groups. The same correction factor can be used for various related measures, such as standardized mean changes, except that $m_i$ may need to be computed differently.</p><p>By default (method=&quot;exact&quot;), the exact formula is used (equation 6e in Hedges, 1981): $c(m_i) = \Gamma(m_i/2) / (\sqrt{m_i/2}\,\Gamma((m_i-1)/2))$. With method=&quot;approx&quot;, the (very accurate) approximation $c(m_i) = 1 - 3/(4m_i - 1)$ is used instead (first equation on page 114 in Hedges, 1981). Values $m_i \le 1$ give NaN.</p>
```

## Value

```{raw} html
<p>A numeric vector of length equal to the length of <code>mi</code>.</p>
```

## Note

```{raw} html
<p>The notation $c(m_i)$ follows Hedges (1981). Later publications often denote the bias correction factor $J$ or $J(m_i)$.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Hedges, L. V. (1981). Distribution theory for Glass&#x27;s estimator of effect size and related estimators. Journal of Educational Statistics, 6(2), 107-128. <a href="https://doi.org/10.3102/10769986006002107">https://doi.org/10.3102/10769986006002107</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/cmicalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import cmicalc

### copy dataset to dat
dat = dict(load_dataset("dat.furukawa2003"))

### calculate the bias correction factor for each study
dat["mi"] = np.asarray(dat["Ne"], float) + np.asarray(dat["Nc"], float) - 2
dat["cmi"] = cmicalc(dat["mi"])
print(dat)
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim

{'author': 0       Blashki(75&150)
1        Hormazabal(86)
2      Jacobson(75-100)
3           Jenkins(75)
4        Lecrubier(100)
5           Murphy(100)
6             Nandi(97)
7         Petracca(100)
8          Philipp(100)
9         Rampello(100)
10          Reifler(83)
11          Rickels(70)
12        Robertson(75)
13         Rouillon(98)
14              Tan(70)
15    Tetreault(50-100)
16         Thompson(75)
Name: author, dtype: str, 'Ne': 0      13
1      17
2      10
3       7
4      73
5      26
6      17
7      11
8     105
9      22
10     13
11     29
12     13
13     78
14     23
15     11
16     11
Name: Ne, dtype: int64, 'Me': 0      6.40
1     11.00
2     17.50
3     12.30
4     15.70
5      8.50
6     25.50
7      6.20
8     -8.10
9     13.40
10    12.50
11     1.99
12    11.00
13    15.80
14    -8.50
15    51.90
16     8.00
Name: Me, dtype: float64, 'Se': 0      5.40
1      8.20
2      8.80
3      9.90
4     10.60
5     11.00
6     24.00
7      7.60
8      3.90
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html#examples">the examples of the R help page <code>cmicalc</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-tr"><p><strong>Checked against R (translation test, 1 of 1).</strong> This name&#x27;s group (4 exported names) passed a translation test: 1 tests, each comparing the Python result with a stored R <code>metafor</code> 5.3-4 output file on simulated data; 1 passed. The tests were run once for this documentation build (the test record gives the command); the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. None of the project&#x27;s recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.cmicalc(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html"><code>cmicalc</code></a> (<a href="https://wviechtb.github.io/metafor/reference/cmicalc.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/cmicalc.html"><code>cmicalc</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/cmicalc.html"><code>cmicalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>cmicalc</code>.</p>
<p>R help page: <a href="topics/cmicalc.html"><code>cmicalc</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
