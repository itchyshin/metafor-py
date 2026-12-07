---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `cmicalc`

```{raw} html
<p class="rd-title">Calculate the Bias Correction Factor for SMDs and Related Measures</p><p class="small">R help page <a href="cmicalc.html"><code>cmicalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>cmicalc</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../cmicalc.html"><code>cmicalc</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A numeric vector (numpy array) of the same length as mi.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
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
<ul class="see-also"><li><a href="../escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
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
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (141 lines, click to show)</summary><pre class="out">{&#x27;author&#x27;: 0       Blashki(75&amp;150)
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
Name: author, dtype: str, &#x27;Ne&#x27;: 0      13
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
Name: Ne, dtype: int64, &#x27;Me&#x27;: 0      6.40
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
Name: Me, dtype: float64, &#x27;Se&#x27;: 0      5.40
1      8.20
2      8.80
3      9.90
4     10.60
5     11.00
6     24.00
7      7.60
8      3.90
9      2.30
10     7.60
11     0.77
12     8.20
13     6.80
14     8.60
15    18.50
16     8.10
Name: Se, dtype: float64, &#x27;Nc&#x27;: 0     18
1     16
2      6
3      7
4     73
5     28
6     10
7     10
8     46
9     19
10    15
11    39
12    13
13    71
14    23
15    11
16    18
Name: Nc, dtype: int64, &#x27;Mc&#x27;: 0     11.40
1     19.00
2     23.00
3     20.00
4     18.70
5     14.50
6     53.20
7     10.00
8     -8.50
9     19.70
10    12.50
11     2.54
12    15.00
13    17.10
14    -8.30
15    74.30
16    10.00
Name: Mc, dtype: float64, &#x27;Sc&#x27;: 0      9.60
1      8.20
2      8.80
3     10.50
4     10.60
5     11.00
6     11.20
7      7.60
8      5.20
9      1.30
10     7.60
11     0.77
12     8.20
13     7.20
14     6.00
15    18.50
16     9.70
Name: Sc, dtype: float64, &#x27;measure&#x27;: 0                        HRSD-17
1                        HRSD-21
2                        HRSD-24
3                            BDI
4                          MADRS
5         ad hoc physician scale
6                           HRSD
7                        HRSD-17
8                        HRSD-17
9                           HRSD
10                       HRSD-17
11    Physician Depression Scale
12                       HRSD-21
13                         MADRS
14                         MADRS
15                Wechsler scale
16                       HRSD-17
Name: measure, dtype: str, &#x27;mi&#x27;: array([ 29.,  31.,  14.,  12., 144.,  52.,  25.,  19., 149.,  39.,  26.,
        66.,  24., 147.,  44.,  20.,  27.]), &#x27;cmi&#x27;: array([0.97387498, 0.9755765 , 0.94528773, 0.93594182, 0.99478109,
       0.98549553, 0.96964558, 0.95991035, 0.99495657, 0.98062424,
       0.97082632, 0.9885859 , 0.96836523, 0.99488781, 0.98284074,
       0.96194453, 0.97191864])}</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/cmicalc.html#examples">the examples of the R help page <code>cmicalc</code></a>.</p>
```
