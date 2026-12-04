```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `simulate`

```{raw} html
<p class="rd-title sig-summary">Simulate Method for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.simulate(object, *args, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L326-L328">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/simulate.rma.html"><code>simulate.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: simulate() for fitted rma models (simulate.rma).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>An RDataFrame with nsim columns (sim_1, sim_2, ...) with the simulated estimates and row names from the study labels. The data frame comes with an attribute &quot;seed&quot; (in attrs[&quot;seed&quot;]). If argument seed is None, the attribute holds the generator state before the simulation was started; otherwise it is the value of the seed argument.</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to simulate estimates based on fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
simulate_rma(x, nsim=1, seed=None, olim=None, na_action=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model (R class &quot;rma&quot;).</td></tr><tr data-args="" data-r="nsim"><td><em>not an argument of simulate</em></td><td><code>nsim</code></td><td><code>n/a</code></td><td>number of response vectors to simulate (defaults to 1).<br><span class="small">Python: taken by <a href="simulate_rma.html"><code>simulate_rma</code></a> (<code>nsim</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="seed"><td><em>not an argument of simulate</em></td><td><code>seed</code></td><td><code>n/a</code></td><td>either None or an integer that will be used to seed the random number generator before simulating the response vectors. The generator is the same Mersenne-Twister stream as R&#x27;s, so set seeds reproduce R&#x27;s values. If set, the value is saved with the returned value and the previous generator state is restored afterwards. The default, None, does not change the random generator state, and the state used is returned instead; see &#x27;Value&#x27;.<br><span class="small">Python: taken by <a href="simulate_rma.html"><code>simulate_rma</code></a> (<code>seed</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="olim"><td><em>not an argument of simulate</em></td><td><code>olim</code></td><td><code>n/a</code></td><td>argument to specify observation limits for the simulated values (a pair of numbers). If unspecified, no limits are used.<br><span class="small">Python: taken by <a href="simulate_rma.html"><code>simulate_rma</code></a> (<code>olim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. withvb=True (as in R&#x27;s hidden option) adds the uncertainty in the fixed effects; na_action (default &quot;na.omit&quot;) controls rows for studies with missing values.</td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of simulate</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="simulate_rma.html"><code>simulate_rma</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model specified via x must be a model fitted with either the rma_uni() or rma_mv() functions.</p>
```

## Value

```{raw} html
<p>A data frame with <code>nsim</code> columns with the simulated estimates.</p><p>The data frame comes with an attribute <code>&quot;seed&quot;</code>. If argument <code>seed</code> is <code>NULL</code>, the attribute is the value of <code>.Random.seed</code> before the simulation was started; otherwise it is the value of the <code>seed</code> argument with a <code>&quot;kind&quot;</code> attribute with value <code>as.list(RNGkind())</code>.</p>
```

## Note

```{raw} html
<p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits when simulating the values (i.e., the simulated values cannot exceed those limits then).</p>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/simulate.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma
from metafor import simulate_rma

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
print(dat)
### fit random-effects model
res = rma("yi", "vi", data=dat)
print(res)

### simulate 5 sets of new estimates based on the fitted model (Python uses R-compatible RNG via seed=)
### simulate 5 sets of new estimates based on the fitted model
newdat = simulate_rma(res, nsim=5, seed=1234)
print(newdat.to_pandas())
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson & Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart & Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein & Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee & Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock & Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi 
1  -0.8893 0.3256 
2  -1.5854 0.1946 
3  -1.3481 0.4154 
4  -1.4416 0.0200 
5  -0.2175 0.0512 
6  -0.7861 0.0069 
7  -1.6209 0.2230 
8   0.0120 0.0040 
9  -0.4694 0.0564 
10 -1.3713 0.0730 
11 -0.3394 0.0124 
12  0.4459 0.5325 
13 -0.0173 0.0714 


Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  <.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

       sim_1     sim_2     sim_3     sim_4     sim_5
1  -1.679300 -0.663013 -0.255149 -1.086909 -1.600831
2  -0.516831 -0.030780 -1.444008  0.318405 -1.437813
3   0.211133 -0.808671 -0.727454 -1.626712 -0.853078
4  -2.068659 -1.009528 -1.254838 -1.208318 -0.389491
5  -0.455470 -1.264621 -0.049075 -0.883944  0.280255
6  -0.428197 -1.188218 -0.983631 -1.277147 -1.152109
7  -1.135413  1.054579 -1.234054 -1.423774  0.461472
8  -1.022401 -0.639013 -0.996846 -1.338184 -1.366621
9  -1.057725 -1.012875 -1.705039 -1.475754 -0.315319
10 -1.267695 -0.988335 -1.440213 -1.040094  0.869678
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/simulate.rma.html#examples">the examples of the R help page <code>simulate.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name appears in project notes (rma.glmm and utilities comparison record): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.simulate(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/simulate.rma.html"><code>simulate.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/simulate.rma.html"><code>simulate.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/simulate.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>simulate.rma</code>.</p>
<p>R help page: <a href="topics/simulate.rma.html"><code>simulate.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#inference-methods">Inference Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
