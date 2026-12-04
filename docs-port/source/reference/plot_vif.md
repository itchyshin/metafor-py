```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_vif`

```{raw} html
<p class="rd-title sig-summary">Plot Method for &#x27;vif.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.plot_vif(</span><span class="sig-l">    x, breaks=&quot;Scott&quot;, freq=False, col=None, border=None, col_out=None,</span><span class="sig-l">    col_density=None, trim=0, adjust=1, lwd=(2, 0), draw=True, ax=None, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L625-L743">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html"><code>plot.vif.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Plot the distributions of the simulated VIFs from :func:`vif` (``sim=True``).

R: ``plot.vif.rma()``.  One histogram per (G)VIF of the values obtained when the moderators are randomly
permuted, with the bars at or beyond the observed (G)VIF shaded and the observed value marked by a dashed line
(``lwd[0]``; an arrow when it lies beyond the x-axis limit); ``lwd[1] &gt; 0`` adds a kernel density estimate.

Parameters
----------
x : vif result
    Object of class &quot;vif.rma&quot; holding ``vifs``, ``vif`` (with ``m``), ``names`` and the simulation matrix
    ``sim`` (one column per (G)VIF); for location-scale models, ``beta`` and ``alpha`` parts.
breaks, freq, col, border, col_out, col_density, trim, adjust, lwd :
    As for :func:`plot_permutest` (``lwd`` = widths of the observed-value line and of the density curve).
draw : bool
    Render with matplotlib.
**ddd
    R&#x27;s ``...`` (``mainadd``, ``setmfrow``, ``tail``; other graphical arguments are recorded).

Returns
-------
dictionary of plot data
    ``trace``, ``usr``, and ``fig`` / ``ax`` when drawn.</pre></details><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with the plot records (trace), the plot limits (usr), and fig / ax when drawn. (R returns nothing.)</p></div>
```

## Description

```{raw} html
<p>Plot method for the results of vif (R class &quot;vif.rma&quot;) with simulated distributions.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'vif.rma'
plot_vif(
    x, breaks="Scott", freq=False, col=None, border=None, col_out=None,
    col_density=None, trim=0, adjust=1, lwd=(2, 0), draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;vif.rma&quot; obtained with vif (with sim=TRUE in R).<br><span class="small">Python: vif(sim=True) is not available in Python yet, so the simulated distributions must come from elsewhere (for example an object exported from R).</span></td></tr><tr data-args="breaks" data-r="breaks"><td><code>breaks</code></td><td><code>breaks</code></td><td><code>&quot;Scott&quot;</code></td><td>the method for determining (or the number of, or the vector of) breakpoints of the histograms, as for R&#x27;s hist.</td></tr><tr data-args="freq" data-r="freq"><td><code>freq</code></td><td><code>freq</code></td><td><code>False</code></td><td>logical to specify whether frequencies (if true) or probability densities should be plotted.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the histogram bars.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional character string to specify the color of the borders around the bars.</td></tr><tr data-args="col_out" data-r="col.out"><td><code>col_out</code></td><td><code>col.out</code></td><td><code>None</code></td><td>optional character string to specify the color of the bars that are more extreme than the observed (G)VIF value (the default is a semi-transparent shade of red).</td></tr><tr data-args="col_density" data-r="col.density"><td><code>col_density</code></td><td><code>col.density</code></td><td><code>None</code></td><td>optional character string to specify the color of the kernel density estimate of the distribution that is superimposed on top of the histogram (the default is blue).</td></tr><tr data-args="trim" data-r="trim"><td><code>trim</code></td><td><code>trim</code></td><td><code>0</code></td><td>the fraction (up to 0.5) of observations to be trimmed from the upper tail of each distribution before its histogram is plotted.</td></tr><tr data-args="adjust" data-r="adjust"><td><code>adjust</code></td><td><code>adjust</code></td><td><code>1</code></td><td>numeric value for adjusting the bandwidth of the kernel density estimate (as for R&#x27;s density).</td></tr><tr data-args="lwd" data-r="lwd"><td><code>lwd</code></td><td><code>lwd</code></td><td><code>(2, 0)</code></td><td>numeric vector to specify the width of the vertical lines corresponding to the value of the observed (G)VIFs and of the density estimate (note: by default, the density estimate has a line width of 0 and is therefore not plotted).</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments (mainadd, setmfrow, tail; other graphical arguments are recorded).</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the plot with matplotlib.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing matplotlib Axes to draw on.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function plots the distribution of each (G)VIF as simulated under independence as a histogram.</p><p>Arguments breaks, freq, col, and border are used as in R&#x27;s hist function for the plotting.</p><p>Argument trim can be used to trim away a certain fraction of observations from the upper tail of each distribution before its histogram is plotted. By setting this to a value above 0, one can quickly remove some of the extreme values that might lead to the bulk of the distribution getting squished together at the left (typically, a small value such as trim=0.01 is sufficient for this purpose).</p><p>The observed (G)VIF value is indicated as a vertical dashed line. If the observed value exceeds the upper plot limit, then this is indicated by an arrow pointing to the line.</p><p>Argument col_out is used to specify the color for the bars in the histogram that are more extreme than the observed (G)VIF value.</p><p>A kernel density estimate of the distribution can be superimposed on top of the histogram (as a smoothed representation of the distribution). Note that the kernel density estimate of the distribution is only shown when setting the line width for this element greater than 0 via the lwd argument (e.g., lwd=(2, 2)).</p>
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
<ul class="see-also"><li><a href="vif.html"><code>vif</code></a>: variance inflation factors, to check for collinear moderators</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/plot.vif.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, vif, plot
import numpy as np
from metafor import rma

### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ length + wic + feedback + info + pers + imag + meta", data=dat)

### use the simulation approach to analyze the size of the VIFs
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
vifs = vif(res, sim=True, seed=1234)
print(vifs)

### plot the simulated distributions of the VIFs
plot(vifs)

### add densities, trim away some extremes, and set break points
plot(vifs, lwd=[2, 2], trim=0.01, breaks=np.arange(1, 2.2 + 1e-9, 0.05), adjust=1.5)
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


             vif  prop 
length    1.5371  0.95 
wic       1.3860  0.86 
feedback  1.6490  0.98 
info      1.8340  0.98 
pers      5.6780  1.00 
imag      1.1554  0.47 
meta      4.5333  1.00
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html#examples">the examples of the R help page <code>plot.vif.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.plot_vif(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html"><code>plot.vif.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/plot.vif.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/plot_vif.html"><code>plot_vif</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/plot.vif.rma.html"><code>plot.vif.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>plot.vif.rma</code>.</p>
<p>R help page: <a href="topics/plot.vif.rma.html"><code>plot.vif.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>plot.vif.rma</code> under Plots / Figures).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
