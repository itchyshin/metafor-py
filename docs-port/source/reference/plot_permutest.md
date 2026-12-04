```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_permutest`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;permutest.rma.uni&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_permutest(</span><span class="sig-l">    x, beta=None, alpha=None, QM=False, QS=False, breaks=&quot;Scott&quot;, freq=False,</span><span class="sig-l">    col=None, border=None, col_out=None, col_ref=None, col_density=None,</span><span class="sig-l">    trim=0, adjust=1, lwd=(2, 0, 0, 4), legend=False, draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L387-L620">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html"><code>plot.permutest.rma.uni</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Plot the permutation distributions of the test statistics (or coefficients) from :func:`permutest`.

R: ``plot.permutest.rma.uni()``.  A histogram of each permutation distribution is drawn, the bars beyond the
observed value (as defined by ``alternative`` / ``p2defn`` of the permutation test) are shaded, the observed
value is marked by a dashed line, and the theoretical null density (``lwd[1]``) and a kernel density estimate
of the permutation distribution (``lwd[2]``) can be superimposed.

Parameters
----------
x : PermutestRmaUni or PermutestRmaLs
    Result of ``permutest()`` / ``permutest_ls()``.
beta, alpha : int, str, list or None
    Location (scale) coefficients whose permutation distributions are shown (R&#x27;s ``beta`` / ``alpha``;
    None = R&#x27;s missing argument, ``np.nan`` = R&#x27;s NA, which shows none).
QM, QS : bool
    Also show the omnibus test(s) of the location (scale) coefficients.
breaks : str, int or sequence
    Passed to R&#x27;s ``hist()`` (&quot;Scott&quot; by default).
freq : bool
    Counts instead of densities (the density curves are then not drawn).
col, border, col_out, col_ref, col_density : str or None
    Colours of the bars, their borders, the shaded tail(s), the null density and the kernel density.
trim : float
    Fraction (&lt; 0.5) of the permutation distribution trimmed in the tails before drawing the histogram.
adjust : float
    Bandwidth adjustment of the kernel density estimate.
lwd : sequence
    Widths of the observed-value line, the null density, the kernel density and the line at zero.
legend : bool, str or dict
    Add a legend (position string, or a dict with R&#x27;s ``x``, ``y``, ``inset``, ``cex``).
draw : bool
    Render with matplotlib.
**ddd
    R&#x27;s ``...``: ``alternative``, ``p2defn``, ``stat`` (override the values stored in ``x``) and further
    graphical arguments passed to the recorded calls.

Returns
-------
dictionary of plot data
    ``trace`` (the recorded graphics calls), ``usr``, and ``fig`` / ``ax`` when drawn.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with trace (the recorded drawing instructions), usr and, when drawn, fig and ax. R draws the plot and returns nothing useful.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to plot the results of permutest (R class &quot;permutest.rma.uni&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'permutest.rma.uni'
plot_permutest(
    x, beta=None, alpha=None, QM=False, QS=False, breaks="Scott", freq=False,
    col=None, border=None, col_out=None, col_ref=None, col_density=None,
    trim=0, adjust=1, lwd=(2, 0, 0, 4), legend=False, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>The result of permutest (PermutestRmaUni or PermutestRmaLs).</td></tr><tr data-args="beta" data-r="beta"><td><code>beta</code></td><td><code>beta</code></td><td><code>None</code></td><td>Optional vector of indices to specify which (location) coefficients should be plotted. None means R&#x27;s missing argument (the default selection); np.nan means R&#x27;s NA, which shows none.</td></tr><tr data-args="alpha" data-r="alpha"><td><code>alpha</code></td><td><code>alpha</code></td><td><code>None</code></td><td>Optional vector of indices to specify which scale coefficients should be plotted. Only relevant for location-scale models.</td></tr><tr data-args="QM" data-r="QM"><td><code>QM</code></td><td><code>QM</code></td><td><code>False</code></td><td>Logical: whether the permutation distribution of the omnibus test of the (location) coefficients should be plotted.</td></tr><tr data-args="QS" data-r="QS"><td><code>QS</code></td><td><code>QS</code></td><td><code>False</code></td><td>Logical: whether the permutation distribution of the omnibus test of the scale coefficients should be plotted. Only relevant for location-scale models.</td></tr><tr data-args="breaks" data-r="breaks"><td><code>breaks</code></td><td><code>breaks</code></td><td><code>&quot;Scott&quot;</code></td><td>Argument passed on to the histogram routine to set (the method for determining) the (number of) breakpoints (a method name, a number or a sequence of breakpoints, as in R&#x27;s hist).</td></tr><tr data-args="freq" data-r="freq"><td><code>freq</code></td><td><code>freq</code></td><td><code>False</code></td><td>Logical: whether frequencies or probability densities should be plotted (the default is to plot densities; with frequencies the density curves are not drawn).</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>Optional colour of the histogram bars.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>Optional colour of the borders around the bars.</td></tr><tr data-args="col_out" data-r="col.out"><td><code>col_out</code></td><td><code>col.out</code></td><td><code>None</code></td><td>Optional colour of the bars that are more extreme than the observed test statistic (the default is a semi-transparent shade of red).</td></tr><tr data-args="col_ref" data-r="col.ref"><td><code>col_ref</code></td><td><code>col.ref</code></td><td><code>None</code></td><td>Optional colour of the theoretical reference/null distribution that is superimposed on top of the histogram (the default is a dark shade of gray).</td></tr><tr data-args="col_density" data-r="col.density"><td><code>col_density</code></td><td><code>col.density</code></td><td><code>None</code></td><td>Optional colour of the kernel density estimate of the permutation distribution that is superimposed on top of the histogram (the default is blue).</td></tr><tr data-args="trim" data-r="trim"><td><code>trim</code></td><td><code>trim</code></td><td><code>0</code></td><td>The fraction (up to 0.5) of observations to be trimmed from the tails of each permutation distribution before its histogram is plotted.</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>1</code></td><td>Numeric value for adjusting the bandwidth of the kernel density estimate (as the adjust argument of R&#x27;s density).</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>(2, 0, 0, 4)</code></td><td>Numeric vector to specify the width of the vertical lines corresponding to the value of the observed test statistic, of the theoretical reference/null distribution, of the density estimate, and of the vertical line at 0 (note: by default, the theoretical reference/null distribution and the density estimate both have a line width of 0 and are therefore not plotted).</td></tr><tr data-args="legend" data-r="legend"><td><code>legend</code></td><td><code>legend</code></td><td><code>False</code></td><td>Logical: whether a legend should be added to the plot. Can also be a position keyword or a dict with elements x, y, inset and cex. See Details.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments: alternative, p2defn and stat (override the values stored in x) and further graphical arguments (e.g., xlim).</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the plot with matplotlib. With False, only the recorded drawing instructions are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function plots the permutation distribution of each model coefficient as a histogram.</p><p>For models with moderators, one can choose via argument beta which coefficients to plot (by default, all permutation distributions except that of the intercept are plotted). One can also choose to plot the permutation distribution of the omnibus test of the model coefficients (by setting QM=True).</p><p>Arguments breaks, freq, col and border are used for drawing the histogram (as in R&#x27;s hist function).</p><p>Argument trim can be used to trim away a certain fraction of observations from the tails of each permutation distribution before its histogram is plotted. By setting this to a value above 0, one can quickly remove some of the extreme values that might lead to the bulk of the distribution getting squished together at the center (typically, a small value such as trim=0.01 is sufficient for this purpose).</p><p>The observed test statistic is indicated as a vertical dashed line (in both tails for a two-sided test).</p><p>Argument col_out is used to specify the colour for the bars in the histogram that are more extreme than the observed test statistic. The p-value of a permutation test corresponds to the area of these bars.</p><p>One can superimpose the theoretical reference/null distribution on top of the histogram (i.e., the distribution as assumed by the model). The p-value for the standard (i.e., non-permutation) test is the area that is more extreme than the observed test statistic under this reference/null distribution.</p><p>A kernel density estimate of the permutation distribution can also be superimposed on top of the histogram (as a smoothed representation of the permutation distribution).</p><p>Note that the theoretical reference/null distribution and the kernel density estimate of the permutation distribution are only shown when setting the line width for these elements greater than 0 via the lwd argument (e.g., lwd=(2, 2, 2, 4)).</p><p>By setting the legend argument to True, a legend is added to the plot. One can also use a keyword for this argument to specify the position of the legend (e.g., legend=&quot;topright&quot;). Finally, this argument can also be a dict, with elements x, y, inset and cex, which control the position and size of the legend even more (elements not specified are set to defaults).</p><p>For location-scale models, one can also use arguments alpha and QS to specify which scale coefficients to plot and whether to also plot the permutation distribution of the omnibus test of the scale coefficients (by setting QS=True).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="permutest.html"><code>permutest</code></a>: permutation tests of the model coefficients</li><li><a href="permutest_ls.html"><code>permutest_ls</code></a>: permutation tests for location-scale models</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.permutest.rma.uni.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, permutest, render_permutest, plot
import numpy as np
from metafor import escalc, rma

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### random-effects model
res = rma("yi", "vi", data=dat)
print(res)

# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### permutation test (exact)
permres = permutest(res, exact=True)
print(render_permutest(permres))

### plot of the permutation distribution
### dashed horizontal line: the observed value of the test statistic (in both tails)
### black curve: standard normal density (theoretical reference/null distribution)
### blue curve: kernel density estimate of the permutation distribution
plot(permres, lwd=[2, 3, 3, 4])

### mixed-effects model with two moderators (absolute latitude and publication year)
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
print(res)

### permutation test (approximate)
rng = np.random.default_rng(1234)  # R: set.seed(1234)
permres = permutest(res, iter=10000, rng=rng)
print(render_permutest(permres))

### plot of the permutation distribution for absolute latitude
### note: the tail area under the permutation distribution is larger
### than under a standard normal density (hence, the larger p-value)
plot(permres, beta=2, lwd=[2, 3, 3, 4], xlim=[-5, 5])
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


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


Model Results:

estimate      se     zval    pval¹    ci.lb    ci.ub     
 -0.7145  0.1798  -3.9744  0.0015   -1.0669  -0.3622  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) p-value based on permutation testing



Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Test of Moderators (coefficients 2:3):¹
QM(df = 2) = 12.2043, p-val = 0.0247
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html#examples">the examples of the R help page <code>plot.permutest.rma.uni</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_permutest(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html"><code>plot.permutest.rma.uni</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.permutest.rma.uni.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_permutest.html"><code>plot_permutest</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.permutest.rma.uni.html"><code>plot.permutest.rma.uni</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.permutest.rma.uni</code>.</p>
<p>R help page: <a href="topics/plot.permutest.rma.uni.html"><code>plot.permutest.rma.uni</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>plot.permutest.rma.uni</code> under Plots / Figures).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
