```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `radial`

```{raw} html
<p class="rd-title sig-summary">Radial Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.radial(</span><span class="sig-l">    x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None,</span><span class="sig-l">    aty=None, steps=7, level=None, digits=2, transf=None, targs=None, pch=21,</span><span class="sig-l">    col=None, bg=None, back=None, arc_res=100, cex=None, cex_lab=None,</span><span class="sig-l">    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/radial_plot.py#L19-L202">Source on GitHub</a></p></div>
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
    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0, **ddd
)
# S3 method for class 'rma'
radial(
    x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None,
    aty=None, steps=7, level=None, digits=2, transf=None, targs=None, pch=21,
    col=None, bg=None, back=None, arc_res=100, cex=None, cex_lab=None,
    cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model object.<br><span class="small">Python: A fit from <code>rma</code> / <code>rma_uni</code>, <code>rma_mh</code> or <code>rma_peto</code>. Fits from <code>rma_mv</code> and location-scale models are not accepted.</span></td></tr><tr data-args="center" data-r="center"><td><code>center</code></td><td><code>center</code></td><td><code>False</code></td><td>logical to specify whether the plot should be centered horizontally at the pooled estimate (the default is <code>False</code>).</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.<br><span class="small">Python: A pair of numbers.</span></td></tr><tr data-args="zlim" data-r="zlim"><td><code>zlim</code></td><td><code>zlim</code></td><td><code>None</code></td><td>z-axis limits. If unspecified, the function sets the z-axis limits to some sensible values (note that the z-axis limits are the actual vertical limit of the plotting region).</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="zlab" data-r="zlab"><td><code>zlab</code></td><td><code>zlab</code></td><td><code>None</code></td><td>title for the z-axis. If unspecified, the function sets an appropriate axis title.</td></tr><tr data-args="atz" data-r="atz"><td><code>atz</code></td><td><code>atz</code></td><td><code>None</code></td><td>position for the z-axis tick marks and labels. If unspecified, these values are set by the function.</td></tr><tr data-args="aty" data-r="aty"><td><code>aty</code></td><td><code>aty</code></td><td><code>None</code></td><td>position for the y-axis tick marks and labels. If unspecified, these values are set by the function.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>7</code></td><td>the number of tick marks for the y-axis (the default is 7). Ignored when argument <code>aty</code> is used.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the level of the z-axis error region. The default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>2</code></td><td>integer to specify the number of decimal places to which the tick mark labels of the y-axis should be rounded (the default is 2).</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>argument to specify a function to transform the y-axis labels (e.g., <code>transf=np.exp</code>; see also <code>transf</code>). If unspecified, no transformation is used.<br><span class="small">Python: A function applied to each label value.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via <code>transf</code>.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>21</code></td><td>plotting symbol. By default, an open circle is used.<br><span class="small">Python: R&#x27;s symbol codes are used and translated to marker shapes when drawing.</span></td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>character string to specify the (border) color of the points.<br><span class="small">Python: The default is black.</span></td></tr><tr data-args="bg" data-r="bg"><td><code>bg</code></td><td><code>bg</code></td><td><code>None</code></td><td>character string to specify the background color of open plot symbols.<br><span class="small">Python: The default is a shade of gray.</span></td></tr><tr data-args="back" data-r="back"><td><code>back</code></td><td><code>back</code></td><td><code>None</code></td><td>character string to specify the background color of the z-axis error region. If unspecified, a shade of gray is used. Set to <code>NA</code> to suppress shading of the region.</td></tr><tr data-args="arc_res" data-r="arc.res"><td><code>arc_res</code></td><td><code>arc.res</code></td><td><code>100</code></td><td>integer to specify the number of line segments (i.e., the resolution) when drawing the y-axis and confidence interval arcs (the default is 100).</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>symbol expansion factor.</td></tr><tr data-args="cex_lab" data-r="cex.lab"><td><code>cex_lab</code></td><td><code>cex.lab</code></td><td><code>None</code></td><td>character expansion factor for axis labels.</td></tr><tr data-args="cex_axis" data-r="cex.axis"><td><code>cex_axis</code></td><td><code>cex.axis</code></td><td><code>None</code></td><td>character expansion factor for axis annotations.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: There are no further graphical arguments; the arguments of the Python function only are listed below.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to draw the plot with matplotlib. With <code>draw=False</code>, only the coordinates and the recorded drawing steps are returned.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into. If None, a new figure is created.</td></tr><tr data-args="_trace" data-r=""><td><code>_trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="par_cex" data-r=""><td><code>par_cex</code></td><td><em>not in R</em></td><td><code>1.0</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>radial</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 3 of the 17 are R errors, which Python also raised with the same text in 3 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Figures are compared as recorded graphics calls (coordinates, limits, labels, colours, usr) and return values, never as pixels. R labels given as expression() are compared only when <code>metafor</code> for Python records the same deparsed text. Not covered: llplot, addpoly, gosh, profile and permutest plots, plot.vif, plots of rma.mv, rma.glmm, rma.ls and selmodel fits, factor moderators in regplot. Rerun on 11 December 2026 on the current source against fresh R 5.3-4 (comparison folder py-qqnorm-radial-r15): radial 89 of 99 cases matched; all 83 of 83 cases without an rma_glmm fit matched, including radial(level = 99, digits = 2, arc_res = 50), so the 12-against-13 arc points that the coverage tests of 4 December 2026 recorded are not found in this rerun. The unmatched cases are rma_glmm (UM.FS) fits, listed in the group &#x27;radial (returned plot data ...)&#x27;. </p>
<dl class="ev">
<dt>Group</dt><dd>na.action paths (exclude, pass, fail, invalid option) in radial</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 0 of the 2 are R errors, which Python also raised with the same text in 0 (run on 3 and 4 December 2026 (re-run after fixes), with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plots-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One of the 7 per-function groups that replace the group &quot;na.action paths in the plot functions&quot; (22 of 22 cases in all): each case is counted for the function its R call ends in. </p>
<dl class="ev">
<dt>Group</dt><dd>radial (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>99</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>99 of the 99 compared R cases matched, 0 did not; 24 of the 99 are R errors, which Python also raised with the same text in 24; largest relative gap among passing value cases 2.0e-15; first comparison 67 of 99 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pl); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the first comparison matched 67 of 99; the previous rerun matched 67 of 99; the rerun of 7 December matched 85 of 99; the rerun of 13 December matched 89 of 99; the rerun of 15 December matched 99 of 99; the rerun of 17 December matched 99 of 99; the post-fix rerun matched 99 of 99. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 31,942 numbers were compared in these cases. Run again on 11 December 2026 on the source of that day against fresh R 5.3-4 (comparison folder py-qqnorm-radial-r15, same cases and tolerances): 89 of 99 matched then. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (addpoly/u13_DL/default-preddist-draws-dist, gosh/all/k6/u6_DL_m, gosh/all/k7/u7_DL_m, gosh/all/k8/u8_DL_m, gosh/all/k9/u9_DL_m, plotgosh/g7_DL_m/het-QE) and 1 to not matched (addpoly/u13_DL/rma-predstyle-shade-knha); the comparison as a whole now matches 1221 of its 1241 compared cases (1216 of 1241 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched (addpoly/u13_DL/rma-predstyle-shade-knha) and none to not matched; the comparison as a whole now matches 1222 of its 1241 compared cases (1221 of 1241 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>radial (one non-default value for each of the 22 formal arguments of R&#x27;s radial.rma; each argument tried once on small data)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 argument rows matched, 0 did not; previous run 21 of 21 (first used run of this design on 6 December 2026 (R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; its rules were written after an earlier, unused run had been seen); post-fix reruns of the Python side only on 6 and 7 December 2026 against the same stored R results and tolerances; post-fix rerun, not blind; on 8 December 2026 the counting of rows where both stop with the same message was repaired with the results already seen (not blind); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-funnel-profile-r2-12dec/argsweep); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/aw); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/aw); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/aw))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One row for each formal argument, with one non-default value, run in R and in Python on small data sets (bcg, normand1999, hart1999, mcdaniel1994, konstantopoulos2011, berkey1998); 48 R functions and methods, 789 arguments in all. A row matches when the result agrees at the tolerance of its kind (numbers at relative 1e-10 or 1e-6; printed text line by line; plot calls as recorded drawing calls). Post-fix rerun, not blind: the previous run matched 701 argument rows (61 differed, 13 were rejected by the package, 9 where R also stops, 5 not run); after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 713 matched (62 differed, 0 rejected, 9 where R also stops, 5 not run). The package now accepts an unknown extra argument with a warning, where it raised an error before: 13 such rows now match and 0 plot rows now differ; 1 rows changed from matched to not matched. 2 rows are classed as differences of the package, all of one kind: Python plots do not forward graphics arguments to the drawing calls, as R does. What a match shows: in 577 of the 713 matches R&#x27;s own result changes with the argument; in 103 it does not (so the row shows only that Python accepts the argument), and in 33 print rows this is not measured. Each argument was tried with one value, and a value that matches is not shown to match for all values. The classes of the differing rows were named by the comparison itself; none of those rows is counted as a match. Of the 28 rows classed as R numerical noise, 23 meet the noise rule themselves and 5 inherit the class from the default call; only the 23 count as noise here. R also stops in 9 rows. In 8 of them Python stops with the same message, and they count as matched in the groups by name, as in the other comparisons (the counting was repaired on 8 December 2026 after the results were seen, so this is not blind; the previous-run counts of a group are recounted the same way); the other 1 count as not matched and are not shown to be differences from R. 5 rows were not run (the cl argument needs a cluster object) and are listed as a gap. The 103 calls with default arguments are counted apart: 89 match, 12 differ and 2 are rows where R also stops. The two robust(clubSandwich = TRUE) rows have no R result because the package is missing from the R library used. The reruns of 7 December have not been independently verified (an independent check covered the run of 6 December). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy as it stood on 7 December 2026 (not a released version). Of the 22 matched rows of this name, 22 return a result: R&#x27;s own result changes with the argument in 22, it does not in 0 (the row shows only that Python accepts the argument). On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 27 cases changed to matched and none to not matched; the comparison as a whole now matches 829 of its 887 compared cases (802 of 887 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 22 cases changed to matched and none to not matched; the comparison as a whole now matches 863 of its 888 compared cases (841 of 888 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 13 cases changed to matched and none to not matched; the comparison as a whole now matches 880 of its 892 compared cases (867 of 892 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R&#x27;s arithmetic by default: rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4&#x27;s own arithmetic. On other systems the earlier path is used, and the comparisons with R behind this label were not run there. METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R&#x27;s call order through SciPy&#x27;s BLAS, not R&#x27;s exact bits); =0 opts out on macOS arm64. The comparisons behind this label (plotdat_radial) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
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
