```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `cmicalc`

```{raw} html
<p class="rd-title sig-summary">Calculate the Bias Correction Factor for SMDs and Related Measures</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.cmicalc(mi, method=&quot;exact&quot;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L292-L299">Source on GitHub</a></p></div>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>cmicalc</dd>
<dt>R reference cases</dt><dd>9</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>9 of the 9 R cases matched, 0 did not; 1 of the 9 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_cmicalc">this group on the Verification page</a>.</p>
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
