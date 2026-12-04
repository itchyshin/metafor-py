```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `qqnorm_rma_glmm`

```{raw} html
<p class="rd-title sig-summary">Normal QQ Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.qqnorm_rma_glmm(y, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L821-L823">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html"><code>qqnorm.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``qqnorm.rma.glmm()`` -- not available in metafor: raises R&#x27;s error.</pre></details><h4 class="py-notes-h">Note</h4><p>The list is returned invisibly in R; here it is the return value.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>The envelope is not available in Python yet; use envelope=False.</li><li>If label=&quot;out&quot;, points falling outside of the confidence envelope will be labeled (only for rma_uni fits in R; not available yet here).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict) with the coordinates, plus the figure and axes when drawn.</p><h4 class="py-notes-h">Examples</h4><p>The R examples call qqnorm(res, grid=TRUE), which draws the envelope by default; those steps raise an error in Python, and each is followed by the same call with envelope=False.</p></div>
```

## Description

```{raw} html
<p>Function to create normal QQ plots for models fitted with rma_uni, rma_mh, and rma_peto.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.mh'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.peto'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.glmm'
qqnorm_rma_glmm(y, **kw)
# S3 method for class 'rma.mv'
qqnorm_rma_mv(y, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="y" data-r="y"><td><code>y</code></td><td><code>y</code></td><td><code>required</code></td><td>a fitted model from rma_uni, rma_mh, or rma_peto. The method is not (yet) implemented for models fitted with rma_glmm or rma_mv.</td></tr><tr data-args="" data-r="type"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>type</code></td><td><code>n/a</code></td><td>character string (either &quot;rstandard&quot; (default) or &quot;rstudent&quot;) to specify whether standardized residuals or studentized deleted residuals should be used in creating the plot. See &#x27;Details&#x27;.<br><span class="small">Python: For rma_mh and rma_peto fits only the standardized residuals are available yet.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>type</code>, default <code>&quot;rstandard&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pch"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>pch</code></td><td><code>n/a</code></td><td>plotting symbol to use for the points. By default, an open circle is used (symbol 21).<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>pch</code>, default <code>21</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="col"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>col</code></td><td><code>n/a</code></td><td>optional character string to specify the (border) color of the points.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>col</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="bg"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>bg</code></td><td><code>n/a</code></td><td>optional character string to specify the background color of open plot symbols.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>bg</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="grid"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>grid</code></td><td><code>n/a</code></td><td>logical to specify whether a grid should be added to the plot (the default is False). Can also be a color name.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>grid</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="envelope"><td><em>not available</em></td><td><code>envelope</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether a pseudo confidence envelope should be simulated and added to the plot. Can also be a color name. Only for rma_uni fits. See &#x27;Details&#x27;.<br><span class="small">Python: The pseudo confidence envelope is not available in Python yet. Because R&#x27;s default is envelope=TRUE, leaving envelope unset for an rma_uni fit raises an error; pass envelope=False.</span></td></tr><tr data-args="" data-r="level"><td><em>not available</em></td><td><code>level</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value between 0 and 100 to specify the level of the pseudo confidence envelope (see misc-options for details). The default is to take the value from the object.<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="bonferroni"><td><em>not available</em></td><td><code>bonferroni</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the bounds of the envelope should be Bonferroni corrected.<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="reps"><td><em>not available</em></td><td><code>reps</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value to specify the number of iterations for simulating the pseudo confidence envelope (the default is 1000).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="smooth"><td><em>not available</em></td><td><code>smooth</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the results from the simulation should be smoothed (the default is True).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="bass"><td><em>not available</em></td><td><code>bass</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value that controls the degree of smoothing (the default is 0).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="label"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>label</code></td><td><code>n/a</code></td><td>argument to control the labeling of the points (the default is False). See &#x27;Details&#x27;.<br><span class="small">Python: Label=&quot;out&quot; needs the envelope and therefore raises an error.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>label</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="offset"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>offset</code></td><td><code>n/a</code></td><td>argument to control the distance between the points and the corresponding labels.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>offset</code>, default <code>0.3</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pos"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>pos</code></td><td><code>n/a</code></td><td>argument to control the position of the labels.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>pos</code>, default <code>13</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lty"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>lty</code></td><td><code>n/a</code></td><td>optional argument to specify the line type for the diagonal line and the pseudo confidence envelope. If unspecified, the function sets this to [&quot;solid&quot;, &quot;dotted&quot;] by default.<br><span class="small">Python: Only for rma_uni fits.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>lty</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: The Python function has no catch-all argument; unknown keywords raise an error.</span><br><span class="small">Python: also accepted here: <code>draw</code> (If False, the plot is not drawn and only the coordinates are returned.); <code>ax</code> (A matplotlib Axes to draw into.)</span></td></tr><tr data-args="" data-r=""><td><code>seed</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>seed</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> If False, the plot is not drawn and only the coordinates are returned.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>_trace</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>_trace</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The plot shows the theoretical quantiles of a normal distribution on the horizontal axis against the observed quantiles for either the standardized residuals (type=&quot;rstandard&quot;, the default) or the externally standardized residuals (type=&quot;rstudent&quot;) on the vertical axis (see residuals for details on the definition of these residual types).</p><p>For reference, a line is added to the plot with a slope of 1, going through the (0,0) point.</p><p>For rma_uni fits, R can also add a pseudo confidence envelope to the plot. The envelope is created based on the quantiles of sets of pseudo residuals simulated from the given model (for details, see Cook &amp; Weisberg, 1982). The number of sets simulated can be controlled with the reps argument. When smooth=TRUE, the simulated bounds are smoothed with Friedman&#x27;s SuperSmoother. The bass argument can be set to a number between 0 and 10, with higher numbers indicating increasing smoothness. If bonferroni=TRUE, the envelope bounds are Bonferroni corrected, so that the envelope can be regarded as a confidence region for all k residuals simultaneously. The default however is bonferroni=FALSE, which makes the plot more sensitive to deviations from normality.</p><p>With the label argument, one can control whether points in the plot will be labeled (e.g., to identify outliers). If label=&quot;all&quot; (or label=True), all points in the plot will be labeled. If label=&quot;out&quot;, points falling outside of the confidence envelope will be labeled. Finally, one can also set this argument to a numeric value (between 1 and k), to specify how many of the most extreme points should be labeled (for example, with label=1 only the most extreme point is labeled, while with label=3, the most extreme, and the second and third most extreme points are labeled). With the offset argument, one can adjust the distance between the labels and the corresponding points. The pos argument is the position specifier for the labels (1, 2, 3, and 4, respectively indicate positions below, to the left of, above, and to the right of the points; 13 places the labels below the points for points that fall below the reference line and above otherwise; 24 places the labels to the left of the points for points that fall above the reference line and to the right otherwise).</p>
```

## Value

```{raw} html
<p>A list with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr></tbody></table><p>Note that the list is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Cook, R. D., &amp; Weisberg, S. (1982). Residuals and influence in regression. London: Chapman and Hall.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Wang, M. C., &amp; Bushman, B. J. (1998). Using the normal quantile plot to explore meta-analytic data sets. Psychological Methods, 3(1), 46-54. <a href="https://doi.org/10.1037/1082-989X.3.1.46">https://doi.org/10.1037/1082-989X.3.1.46</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li><li><a href="rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/qqnorm.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, qqnorm

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit random-effects model
res = rma("yi", "vi", data=dat)
### draw QQ plot
qqnorm(res, grid=True)   # R default envelope=TRUE (guarded: it raised NotImplementedInPort in earlier versions)
qqnorm(res, grid=True, envelope=False)
### fit mixed-effects model with absolute latitude as moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
### draw QQ plot
qqnorm(res, grid=True)   # R default envelope=TRUE (guarded: it raised NotImplementedInPort in earlier versions)
qqnorm(res, grid=True, envelope=False)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html#examples">the examples of the R help page <code>qqnorm.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name appears in test record of the newly translated groups (R-reference tests run for this site build): 1 line(s), but no row of those reports compares it with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.qqnorm_rma_glmm(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html"><code>qqnorm.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/qqnorm.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/qqnorm_rma_glmm.html"><code>qqnorm_rma_glmm</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/qqnorm.rma.html"><code>qqnorm.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>qqnorm.rma.glmm</code>.</p>
<p>R help page: <a href="topics/qqnorm.rma.html"><code>qqnorm.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>qqnorm.rma</code> under Plots / Figures).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
