---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `addpoly.default`

```{raw} html
<p class="rd-title">Add Polygons to Forest Plots (Default Method)</p><p class="small">R help page <a href="addpoly.default.html"><code>addpoly.default</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/addpoly.default.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>addpoly.default</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../addpoly.html"><code>addpoly</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="addpoly.html"><code>addpoly</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data with the trace (the recorded graphics calls), fig and ax (when draw=True). In R the function is called for its side effect of drawing.</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to add one or more polygons to a forest plot.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# Default S3 method
addpoly(
    x, vi=None, sei=None, ci_lb=None, ci_ub=None, pi_lb=None, pi_ub=None,
    rows=-1, level=None, annotate=None, predstyle="line", predlim=None,
    digits=None, width=None, mlab=None, transf=None, atransf=None, targs=None,
    efac=None, col=None, border=None, lty=None, fonts=None, cex=None,
    constarea=False, pi_se=None, pi_dist="norm", pi_ddf=inf, pi_level=None,
    preddist=None, predtail=None, trace=None, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>vector with the values at which the polygons should be drawn.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>vector with the corresponding variances.</td></tr><tr data-args="sei" data-r="sei"><td><code>sei</code></td><td><code>sei</code></td><td><code>None</code></td><td>vector with the corresponding standard errors (note: only one of the two, vi or sei, needs to be specified).</td></tr><tr data-args="ci_lb" data-r="ci.lb"><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td><code>None</code></td><td>vector with the corresponding lower confidence interval bounds. Not needed if vi or sei is specified. See &#x27;Details&#x27;.</td></tr><tr data-args="ci_ub" data-r="ci.ub"><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td><code>None</code></td><td>vector with the corresponding upper confidence interval bounds. Not needed if vi or sei is specified. See &#x27;Details&#x27;.</td></tr><tr data-args="pi_lb" data-r="pi.lb"><td><code>pi_lb</code></td><td><code>pi.lb</code></td><td><code>None</code></td><td>optional vector with the corresponding lower prediction interval bounds.</td></tr><tr data-args="pi_ub" data-r="pi.ub"><td><code>pi_ub</code></td><td><code>pi.ub</code></td><td><code>None</code></td><td>optional vector with the corresponding upper prediction interval bounds.</td></tr><tr data-args="rows" data-r="rows"><td><code>rows</code></td><td><code>rows</code></td><td><code>-1</code></td><td>vector to specify the rows (or more generally, the positions) for plotting the polygons (default is -1). Can also be a single value to specify the row of the first polygon (the remaining polygons are then plotted below this starting row). When predstyle is not &quot;line&quot;, can also be a vector of two numbers, the first for the position of the polygon, the second for the position of the prediction interval/distribution.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>optional numeric value between 0 and 100 to specify the confidence interval level (see misc-options for details).</td></tr><tr data-args="annotate" data-r="annotate"><td><code>annotate</code></td><td><code>annotate</code></td><td><code>None</code></td><td>optional logical to specify whether annotations should be added to the plot for the polygons that are drawn.</td></tr><tr data-args="predstyle" data-r="predstyle"><td><code>predstyle</code></td><td><code>predstyle</code></td><td><code>&quot;line&quot;</code></td><td>string to specify the style of the prediction interval (either &quot;line&quot; (the default), &quot;line2&quot;, &quot;polygon&quot;, &quot;bar&quot;, &quot;shade&quot;, or &quot;dist&quot;; the last three only when adding a single polygon). Can be abbreviated.<br><span class="small">Python: Predstyle=&quot;dist&quot; is not available in Python yet; predstyle=&quot;shade&quot; together with transf is not available yet either.</span></td></tr><tr data-args="predlim" data-r="predlim"><td><code>predlim</code></td><td><code>predlim</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional argument to specify the limits of the predictive distribution when predstyle=&quot;dist&quot;.<br><span class="small">Python: Only used by predstyle=&quot;dist&quot;, which is not available in Python yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the annotations should be rounded.</td></tr><tr data-args="width" data-r="width"><td><code>width</code></td><td><code>width</code></td><td><code>None</code></td><td>optional integer to manually adjust the width of the columns for the annotations.</td></tr><tr data-args="mlab" data-r="mlab"><td><code>mlab</code></td><td><code>mlab</code></td><td><code>None</code></td><td>optional vector of strings of the same length as x giving labels for the polygons that are drawn.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the x values and confidence interval bounds (e.g., transf=np.exp; see also transf).</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the annotations (e.g., atransf=np.exp; see also transf).</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via transf or atransf.</td></tr><tr data-args="efac" data-r="efac"><td><code>efac</code></td><td><code>efac</code></td><td><code>None</code></td><td>optional vertical expansion factor for the polygons.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional string to specify the color of the polygons.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional string to specify the border color of the polygons.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the prediction interval.</td></tr><tr data-args="fonts" data-r="fonts"><td><code>fonts</code></td><td><code>fonts</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional string to specify the font for the labels and annotations.<br><span class="small">Python: Accepted for compatibility with R but not used for drawing in Python yet.</span></td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>optional symbol expansion factor.</td></tr><tr data-args="constarea" data-r="constarea"><td><code>constarea</code></td><td><code>constarea</code></td><td><code>False</code></td><td>logical to specify whether the height of the polygons (when adding multiple) should be adjusted so that the area of the polygons is constant (the default is False).</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. Accepted names are alim, olim, rowadj, annosym, textpos, lcol (the color of the prediction interval line), and cr_lb/cr_ub (old names of pi_lb/pi_ub); other names raise an error.</td></tr><tr data-args="pi_se" data-r=""><td><code>pi_se</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Standard error, distribution (&quot;norm&quot; or &quot;t&quot;), degrees of freedom and level of the prediction interval; these stand for the attributes R attaches to pi.lb and are needed by predstyle=&quot;shade&quot; only.</td></tr><tr data-args="pi_dist" data-r=""><td><code>pi_dist</code></td><td><em>not in R</em></td><td><code>&quot;norm&quot;</code></td><td><strong>Python only.</strong> Standard error, distribution (&quot;norm&quot; or &quot;t&quot;), degrees of freedom and level of the prediction interval; these stand for the attributes R attaches to pi.lb and are needed by predstyle=&quot;shade&quot; only.</td></tr><tr data-args="pi_ddf" data-r=""><td><code>pi_ddf</code></td><td><em>not in R</em></td><td><code>inf</code></td><td><strong>Python only.</strong> Standard error, distribution (&quot;norm&quot; or &quot;t&quot;), degrees of freedom and level of the prediction interval; these stand for the attributes R attaches to pi.lb and are needed by predstyle=&quot;shade&quot; only.</td></tr><tr data-args="pi_level" data-r=""><td><code>pi_level</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Standard error, distribution (&quot;norm&quot; or &quot;t&quot;), degrees of freedom and level of the prediction interval; these stand for the attributes R attaches to pi.lb and are needed by predstyle=&quot;shade&quot; only.</td></tr><tr data-args="preddist" data-r=""><td><code>preddist</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="predtail" data-r=""><td><code>predtail</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Trace must be the trace of the forest plot to which the polygons are added (for example forest(..., draw=False)[&quot;trace&quot;]); draw=True renders the plot with matplotlib (into the axes ax if given). <span class="small">Required: without the trace of an existing forest plot an error is raised.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Trace must be the trace of the forest plot to which the polygons are added (for example forest(..., draw=False)[&quot;trace&quot;]); draw=True renders the plot with matplotlib (into the axes ax if given). <span class="small">Required: without the trace of an existing forest plot an error is raised.</span></td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Trace must be the trace of the forest plot to which the polygons are added (for example forest(..., draw=False)[&quot;trace&quot;]); draw=True renders the plot with matplotlib (into the axes ax if given). <span class="small">Required: without the trace of an existing forest plot an error is raised.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to add one or more polygons to an existing forest plot created with the forest() function (use forest(..., draw=False) to obtain the trace that addpoly.default draws into). For example, pooled estimates based on a model involving moderators can be added to the plot this way (see &#x27;Examples&#x27;).</p><p>To use the function, one should specify the values at which the polygons should be drawn (via the x argument) together with the corresponding variances (via the vi argument) or with the corresponding standard errors (via the sei argument). Alternatively, one can specify the values at which the polygons should be drawn together with the corresponding confidence interval bounds (via the ci_lb and ci_ub arguments). Optionally, one can also specify the bounds of the corresponding prediction interval bounds via the pi_lb and pi_ub arguments. If the latter are specified, then they are added by default as lines around the summary polygons. When adding a single polygon to the plot, one can also use the predstyle argument to change the way the prediction interval is visualized (see forest.rma for details).</p><p>If unspecified, arguments level, annotate, digits, width, transf, atransf, targs, efac, fonts, cex, annosym, and textpos are automatically set equal to the same values that were used when creating the forest plot.</p><p>addpoly() is the generic function: it dispatches to addpoly.rma for a fitted model, to addpoly.predict.rma for a predict() result, and to addpoly.default otherwise.</p>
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
<ul class="see-also"><li><a href="../forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li><li><a href="forest.rma.html"><code>forest.rma</code></a>: forest plot for a fitted model</li><li><a href="addpoly.rma.html"><code>addpoly.rma</code></a>: add the pooled estimate of a fitted model to a forest plot</li><li><a href="addpoly.predict.rma.html"><code>addpoly.predict.rma</code></a>: add predicted values to a forest plot</li><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/addpoly.default.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, forest
import numpy as np
from metafor import escalc, rma, predict, addpoly

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", slab=slab, data=dat)

### forest plot of the observed risk ratios
fo = None
fo = forest(res, addfit=False, atransf=np.exp, xlim=(-9, 5), ylim=(-5, 16), cex=0.9,
                order=np.asarray(dat0["ablat"], float), ilab=np.asarray(dat0["ablat"], float).reshape(-1, 1),
                ilab_lab=["Lattitude"], ilab_xpos=[-4.5], header="Author(s) and Year")

### predicted average log risk ratios for 10, 30, and 50 degrees absolute latitude
x = predict(res, newmods=np.array([[10.0], [30.0], [50.0]]))

### add predicted average risk ratios to the forest plot
addpoly(np.ravel(x["pred"]), sei=np.ravel(x["se"]), rows=-2,
        mlab=["- at 10 Degrees", "- at 30 Degrees", "- at 50 Degrees"], trace=fo["trace"])
fo["trace"].abline(h=0)
fo["trace"].text(-9, -1, "Model-Based Estimates:", pos=4, cex=0.9, font=2)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/addpoly.default.html#examples">the examples of the R help page <code>addpoly.default</code></a>.</p>
```
