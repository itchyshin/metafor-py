```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `radial`

```{raw} html
<p class="rd-title sig-summary">Radial Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.radial(</span><span class="sig-l">    x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None,</span><span class="sig-l">    aty=None, steps=7, level=None, digits=2, transf=None, targs=None, pch=21,</span><span class="sig-l">    col=None, bg=None, back=None, arc_res=100, cex=None, cex_lab=None,</span><span class="sig-l">    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/radial_plot.py#L18-L197">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/radial.html"><code>radial</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/radial.html">plot page <code>radial</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: radial() / radial.rma().  Returns a dictionary of plot data (x, y, ids, slab, trace, fig, ax, usr).</pre></details><h4 class="py-notes-h">Note</h4><p>In Python, <code>radial</code> is not available for <code>rma_mv</code> fits (R also stops for these objects).</p><h4 class="py-notes-h">Value: the Python result</h4><p>A <code>dictionary of plot data</code> object (a dict-like container) with the components below. In addition it holds <code>trace</code> (the recorded drawing steps), <code>usr</code> (the plot region), and <code>fig</code> and <code>ax</code> (the matplotlib figure and axes when <code>draw=True</code>, otherwise None). In R, the data frame is returned invisibly.</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: log risk ratios for the BCG vaccine data, a radial plot of an equal-effects model, the log risk ratio of the 4th study (the slope of the line from (0,0) through that point), a radial plot of the random-effects model, the centered version (<code>center=True</code>), and risk ratios on the y-axis arc (<code>transf=np.exp</code>). R&#x27;s <code>abline()</code> call has no counterpart in the script.</p></div>
```

## Description

```{raw} html
<p>Function to create radial plots for fitted meta-analytic models (R: objects of class <code>&quot;rma&quot;</code>).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

radial(
    x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None,
    aty=None, steps=7, level=None, digits=2, transf=None, targs=None, pch=21,
    col=None, bg=None, back=None, arc_res=100, cex=None, cex_lab=None,
    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0
)
# S3 method for class 'rma'
radial(
    x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None,
    aty=None, steps=7, level=None, digits=2, transf=None, targs=None, pch=21,
    col=None, bg=None, back=None, arc_res=100, cex=None, cex_lab=None,
    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model object.<br><span class="small">Python: A fit from <code>rma</code> / <code>rma_uni</code>, <code>rma_mh</code> or <code>rma_peto</code>. Fits from <code>rma_mv</code> and location-scale models are not accepted.</span></td></tr><tr data-args="center" data-r="center"><td><code>center</code></td><td><code>center</code></td><td><code>False</code></td><td>logical to specify whether the plot should be centered horizontally at the pooled estimate (the default is <code>False</code>).</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.<br><span class="small">Python: A pair of numbers.</span></td></tr><tr data-args="zlim" data-r="zlim"><td><code>zlim</code></td><td><code>zlim</code></td><td><code>None</code></td><td>z-axis limits. If unspecified, the function sets the z-axis limits to some sensible values (note that the z-axis limits are the actual vertical limit of the plotting region).</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="zlab" data-r="zlab"><td><code>zlab</code></td><td><code>zlab</code></td><td><code>None</code></td><td>title for the z-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="atz" data-r="atz"><td><code>atz</code></td><td><code>atz</code></td><td><code>None</code></td><td>position for the z-axis tick marks and labels. If unspecified, these values are set by the function.</td></tr><tr data-args="aty" data-r="aty"><td><code>aty</code></td><td><code>aty</code></td><td><code>None</code></td><td>position for the y-axis tick marks and labels. If unspecified, these values are set by the function.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>7</code></td><td>the number of tick marks for the y-axis (the default is 7). Ignored when argument <code>aty</code> is used.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the level of the z-axis error region. The default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>2</code></td><td>integer to specify the number of decimal places to which the tick mark labels of the y-axis should be rounded (the default is 2).</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>argument to specify a function to transform the y-axis labels (e.g., <code>transf=np.exp</code>; see also <code>transf</code>). If unspecified, no transformation is used.<br><span class="small">Python: A function applied to each label value.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via <code>transf</code>.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>21</code></td><td>plotting symbol. By default, an open circle is used.<br><span class="small">Python: R&#x27;s symbol codes are used and translated to marker shapes when drawing.</span></td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>character string to specify the (border) color of the points.<br><span class="small">Python: The default is black.</span></td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>character string to specify the background color of open plot symbols.<br><span class="small">Python: The default is a shade of gray.</span></td></tr><tr data-args="back" data-r="back"><td><code>back</code></td><td><code>back</code></td><td><code>None</code></td><td>character string to specify the background color of the z-axis error region. If unspecified, a shade of gray is used. Set to <code>NA</code> to suppress shading of the region.</td></tr><tr data-args="arc_res" data-r="arc.res"><td><code>arc_res</code></td><td><code>arc.res</code></td><td><code>100</code></td><td>integer to specify the number of line segments (i.e., the resolution) when drawing the y-axis and confidence interval arcs (the default is 100).</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>symbol expansion factor.</td></tr><tr data-args="cex_lab" data-r="cex.lab"><td><code>cex_lab</code></td><td><code>cex.lab</code></td><td><code>None</code></td><td>character expansion factor for axis labels.</td></tr><tr data-args="cex_axis" data-r="cex.axis"><td><code>cex_axis</code></td><td><code>cex.axis</code></td><td><code>None</code></td><td>character expansion factor for axis annotations.</td></tr><tr data-args="" data-r="..."><td><em>not an argument of radial</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: There are no further graphical arguments; the arguments of the Python function only are listed below.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to draw the plot with matplotlib. With <code>draw=False</code>, only the coordinates and the recorded drawing steps are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into. If None, a new figure is created.</td></tr><tr data-args="_trace" data-r=""><td><code>_trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="par_cex" data-r=""><td><code>par_cex</code></td><td><em>not in R</em></td><td><code>1.0</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>Radial plots (also sometimes called Galbraith plots) were introduced by Galbraith (1988a, 1988b, 1994) as a way to plot estimates with different precisions. In meta-analyses, they are an interesting alternative to forest plots, especially when the number of effect size estimates is large (in which case the forest plot would be very large).</p><p>For an equal-effects model, the plot shows the inverse of the standard errors on the horizontal axis (i.e., $1/\sqrt{v_i}$, where $v_i$ is the sampling variance of the estimates) against the effect size estimates standardized by their corresponding standard errors on the vertical axis (i.e., $y_i/\sqrt{v_i}$). Since the vertical axis corresponds to standardized values, it is referred to as the z-axis within this function. On the right hand side of the plot, an arc is drawn (referred to as the y-axis within this function) corresponding to the estimates. A line projected from (0,0) through a particular point within the plot onto this arc indicates the value of the estimate for that point.</p><p>For a random-effects model, the function uses $1/\sqrt{v_i + \tau^2}$ for the horizontal axis, where $\tau^2$ is the amount of heterogeneity as estimated based on the model. For the z-axis, $y_i/\sqrt{v_i + \tau^2}$ is used to compute standardized values of the effect size estimates.</p><p>The second (inner/smaller) arc that is drawn on the right hand side indicates the pooled estimate (in the middle of the arc) and the corresponding confidence interval (at the ends of the arc).</p><p>The shaded region in the plot is the z-axis error region. For <code>level=95</code> (or if this was the <code>level</code> value when the model was fitted), this corresponds to z-axis values equal to $\pm 1.96$. Under the assumptions of the equal/random-effects models, approximately 95% of the points should fall within this region.</p><p>When <code>center=True</code>, the values on the y-axis are centered around the pooled estimate. As a result, the plot is centered horizontally at the pooled estimate.</p><p>If the z-axis label on the left is too close to the actual z-axis and/or the arc on the right is clipped, then this can be solved by increasing the margins on the right and/or left of the plot.</p><p>Note that radial plots cannot be drawn for models that contain moderators.</p>
```

## Value

```{raw} html
<p>A data frame with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>ids</code></td><td><code>ids</code></td><td>the study id numbers.</td></tr><tr><td><code>slab</code></td><td><code>slab</code></td><td>the study labels.</td></tr></tbody></table><p>Note that the data frame is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Galbraith, R. F. (1988a). Graphical display of estimates having differing standard errors. Technometrics, 30(3), 271-281. <a href="https://doi.org/10.1080/00401706.1988.10488400">https://doi.org/10.1080/00401706.1988.10488400</a></li><li>Galbraith, R. F. (1988b). A note on graphical presentation of estimated odds ratios from several clinical trials. Statistics in Medicine, 7(8), 889-894. <a href="https://doi.org/10.1002/sim.4780070807">https://doi.org/10.1002/sim.4780070807</a></li><li>Galbraith, R. F (1994). Some applications of radial plots. Journal of the American Statistical Association, 89(428), 1232-1242. <a href="https://doi.org/10.1080/01621459.1994.10476864">https://doi.org/10.1080/01621459.1994.10476864</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/radial.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, radial

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
print(dat)

### fit equal-effects model
res = rma("yi", "vi", data=dat, method="EE")
### draw radial plot
radial(res)
### abline(a=0, b=dat$yi[4], lty="dotted") adds a line to the R base-graphics device: no counterpart here
### the line from (0,0) with a slope equal to the log risk ratio from the 4th study
### points to the corresponding effect size estimate on the arc (i.e., -1.44)
print(np.asarray(dat["yi"], dtype=float)[3])

### random-effects model
### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
### draw radial plot
radial(res)
### center the values around the pooled estimate
radial(res, center=True)
### show risk ratio values on the y-axis arc
radial(res, transf=np.exp)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (31 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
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
13 -0.0173 0.0714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.asarray(dat[&quot;yi&quot;], dtype=float)[3])</code></p><pre class="out">-1.4415511900213054</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/radial.html#examples">the examples of the R help page <code>radial</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;radial&quot;, matched: 17 of 17 recorded R cases and the record lists gaps (see the gap line); for the group &quot;radial (returned plot data on every model class, edge inputs and named arguments)&quot;, matched: 67 of 99 recorded R cases and the record lists gaps (see the gap line); for the group &quot;na.action paths (exclude, pass, fail, invalid option) in radial&quot;, matched: 2 of 2 recorded R cases; for the group &quot;radial (one non-default value for each of the 22 formal arguments of R&#x27;s radial.rma; each argument tried once on small data)&quot;, matched: 21 of 21 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>radial</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 3 of the 17 are R errors, which Python also raised with the same text in 3 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run. A second comparison with R (coverage tests of 4 December 2026) records differences that are not among these cases: radial(level=99, digits=2, arc_res=50): the arc has 12 points in Python, 13 in R; radial(lcol=...): Python has no lcol argument</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. </p>
<dl class="ev">
<dt>Group</dt><dd>radial (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>99</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>67 of the 99 compared R cases matched, 32 did not; 24 of the 99 are R errors, which Python also raised with the same text in 23; largest relative gap among passing value cases 1.3e-07 (run on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); post-fix rerun of an earlier comparison of the same cases (984 of 1241 first, 1051 of 1241 after); not blind to fixes made before the run)</dd>
<dt>Unmatched, measured gap</dt><dd>32 case(s) did not match. 18 case(s) (named/radial/level99-digits2-arcres50/u13_DL, named/radial/level99-digits2L-arcres50L/u13_DL, named/radial/level99-digits2-arcres50/u13_FE and 15 more of the same kind): implementation difference: arc points: R uses seq(ci.lb, ci.ub, length.out = arc.res/4) and a fractional length.out is rounded up (50/4 = 12.5 -&gt; 13 points; 10/4 = 2.5 -&gt; 3); <code>metafor</code> for Python has 12 and 2; 5 case(s) (grid/gl13/radial, grid/gl13/radial-center, grid/gl13/radial-transf, named/radial/level99-digits2-arcres50/gl13, named/radial/level99-digits2L-arcres50L/gl13): R numerical noise on an rma_glmm fit: under a change of 1e-12 in one input R&#x27;s own value moves by more than the gap to Python; 5 case(s) (grid/glNA/radial, grid/glZ/radial, grid/glZZ/radial, na/glNA/exclude/radial, na/glNA/pass/radial): undecided (not set aside, counted as unmatched): an rma_glmm (UM.FS) number differs by more than the kind B tolerance; R&#x27;s own value moves by a share of the gap (0.07 to 0.9) under a change of 1e-12 in one input, short of the rule; 3 case(s) (named/radial/lcol/u13_DL, named/radial/lcol/mh13_OR, named/radial/lcol/pe13): implementation difference: <code>metafor</code> for Python&#x27;s radial() has no lcol; R takes it through &#x27;...&#x27; and completes with &#x27;not a graphical parameter&#x27; warnings; 1 case(s) (grid/lsTIE/radial): implementation difference: text difference at the fit: rma(yi, vi, scale = ~ x1) on the tied data stops on both sides, R with &quot;No missing values allowed in &#x27;alpha.init&#x27;.&quot;, <code>metafor</code> for Python with another message</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output is identical to the first run for all 1241 cases, and no implementation source file changed between the two runs. The 190 unmatched cases are 117 differences of the package (the same 117 as in the first comparison), 34 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. 406 arguments that are R expressions or functions were not compared. 22 error cases stop on both sides with different text, and they are counted as unmatched. Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); the rerun (1051 of 1241) was not checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; of the 117 differences of the package, 51 are a strict-argument design difference (an unknown argument and a na.action argument, which R ignores) and 11 are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. 30,030 numbers were compared in these cases. Post-fix rerun, not blind: the first comparison of the whole set matched 984 of 1241 cases; after the repair of three faults of the comparison script <code>metafor</code> for Python was run again and 1051 of 1241 matched. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid option) in radial</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 7 per-function groups that replace the group &quot;na.action paths in the plot functions&quot; (22 of 22 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>radial (one non-default value for each of the 22 formal arguments of R&#x27;s radial.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>21</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>21 of the 21 argument rows matched, 0 did not; previous run 20 of 21; the 1 unknown-argument rows of the open decision are left out of this count (counted as not matched: 21 of 22) (second run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job); the first run is not used (its comparison script had a recording fault and was changed); the rules for this run were written before it, but their author had seen the first run&#x27;s results, so this run is not blind to them; post-fix rerun the same day of the Python side only against the same stored R results, tolerances and comparison script, not blind to the fixes)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run of the same design matched 694 of the 789 argument rows (68 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results, tolerances and comparison script, and 701 matched (61 differed, 13 rejected, 9 where R also stops, 5 not run). 11 rows changed from differs to matches (7 argument rows: radial arc.res, three anova.rma rows, cumul.rma.peto x, and the digits of permutest.rma.uni and permutest.rma.ls; and 4 default-call rows of anova.rma) and no row changed in the other direction (regressions: none). No row is classed as a difference of the package any more (7 in the previous run), but the classes of the 74 rows that still differ or are rejected were made by the comparison itself, are not agreement with R, and the unchanged rows keep the previous classification. What a match shows: in 572 of the 701 matches R&#x27;s own result changes with the argument; in 96 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows (R noise, R unstable, rounding-size, optimiser end point, owner decision, no R reference) were named after the comparison, from rules written before it for four of them; none of those rows is counted as a match. Of the 45 rows classed as R numerical noise, 40 meet the noise rule themselves and 5 (rma.glmm) inherit the class from the default call; only the 40 count as noise here. R also stops in 9 rows (7 are confint for a model class for which R has no method, and both sides stop with the same message); they are counted as not matched here and are not differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. Independent check, with caveats: the verifier&#x27;s own comparator reproduces every row, old and new (887 rows run), found no loosening, and found the package source unchanged during the run; the review of the source changes was partial (about 70 changed source files from several sessions). The 789 arguments include the 5 rows not run; the 887 rows run are the 784 argument rows run and the 103 default-call rows. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version; many source files differed from the last saved state), so the counts are not tied to a release. Of the 21 matches, R&#x27;s own result changes with the argument in 21, and in 0 it does not (the row shows only that Python accepts the argument). </p>
<div class="notice" id="open-decision-argsweep_radial_fresh"><p><strong>Open decision.</strong> A call with an unknown extra argument (an argument named zzz) is rejected by Python with an error, where R ignores it with a warning or hands it on to its graphics. 1 rows of this kind belong to this name: radial.rma (radial() got an unexpected keyword argument &#x27;zzz&#x27;). They are counted in neither direction in this group&#x27;s label, which is read on the other 21 rows. Left out, the group reads 21 of 21; counted as not matched, it would read 21 of 22. Other functions accept an unknown argument, and their rows match, so Python is not consistent here. See <a href="../verification.html#open-decision">the open decision on the Verification page</a>.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#plots_radial">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.radial(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/radial.html"><code>radial</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/radial.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/radial.html"><code>radial</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/radial.html"><code>radial</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/radial.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>radial</code>, <code>radial.rma</code>.</p>
<p>R help page: <a href="topics/radial.html"><code>radial</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
