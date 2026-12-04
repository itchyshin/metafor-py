---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `addpoly.predict.rma`

```{raw} html
<p class="rd-title">Add Polygons to Forest Plots (Method for &#x27;predict.rma&#x27; Objects)</p><p class="small">R help page <a href="addpoly.predict.rma.html"><code>addpoly.predict.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/addpoly.predict.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>addpoly.predict.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../addpoly.html"><code>addpoly</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="addpoly.html"><code>addpoly</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>The function is used for its side effect of adding polygons to a forest plot. It returns a dictionary of plot data dict that carries the updated trace (key &quot;trace&quot;) and, when drawn, the matplotlib figure and axes (keys &quot;fig&quot; and &quot;ax&quot;).</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>(This paragraph is shared with addpoly.default; for a predict result, the values, confidence interval bounds and prediction interval bounds are all taken from x.)</li></ul><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to add one or more polygons to a forest plot based on the result of predict for a fitted model (R class &quot;predict.rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'predict.rma'
addpoly(
    x, rows=-2, annotate=None, addpred=False, predstyle=None, predlim=None,
    digits=None, width=None, mlab=None, transf=None, atransf=None, targs=None,
    efac=None, col=None, border=None, lty=None, fonts=None, cex=None,
    constarea=False, trace=None, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>the result of predict for a fitted model (a dict-like object with pred, ci_lb, ci_ub and, for addpred, pi_lb and pi_ub). addpoly dispatches here when x is such a result.</td></tr><tr data-args="rows" data-r="rows"><td><code>rows</code></td><td><code>rows</code></td><td><code>-2</code></td><td>vector to specify the rows (or more generally, the positions) for plotting the polygons (defaults is -2). Can also be a single value to specify the row of the first polygon (the remaining polygons are then plotted below this starting row).</td></tr><tr data-args="annotate" data-r="annotate"><td><code>annotate</code></td><td><code>annotate</code></td><td><code>None</code></td><td>optional logical to specify whether annotations should be added to the plot for the polygons that are drawn.</td></tr><tr data-args="addpred" data-r="addpred"><td><code>addpred</code></td><td><code>addpred</code></td><td><code>False</code></td><td>logical to specify whether the prediction interval should be added to the plot (the default is False).</td></tr><tr data-args="predstyle" data-r="predstyle"><td><code>predstyle</code></td><td><code>predstyle</code></td><td><code>None</code></td><td>character string to specify the style of the prediction interval (either &quot;line&quot;, &quot;line2&quot;, &quot;polygon&quot;, &quot;bar&quot;, &quot;shade&quot;, or &quot;dist&quot;). Can be abbreviated. Setting this argument automatically sets addpred=True.</td></tr><tr data-args="predlim" data-r="predlim"><td><code>predlim</code></td><td><code>predlim</code></td><td><code>None</code></td><td>optional argument to specify the limits of the predictive distribution when predstyle=&quot;dist&quot;.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the annotations should be rounded.</td></tr><tr data-args="width" data-r="width"><td><code>width</code></td><td><code>width</code></td><td><code>None</code></td><td>optional integer to manually adjust the width of the columns for the annotations.</td></tr><tr data-args="mlab" data-r="mlab"><td><code>mlab</code></td><td><code>mlab</code></td><td><code>None</code></td><td>optional character vector of the same length as x giving labels for the polygons that are drawn.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the x values and confidence interval bounds (e.g., transf=np.exp).</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the annotations (e.g., atransf=np.exp).</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via transf or atransf.</td></tr><tr data-args="efac" data-r="efac"><td><code>efac</code></td><td><code>efac</code></td><td><code>None</code></td><td>optional vertical expansion factor for the polygons.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the polygons.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional character string to specify the border color of the polygons.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the prediction interval.</td></tr><tr data-args="fonts" data-r="fonts"><td><code>fonts</code></td><td><code>fonts</code></td><td><code>None</code></td><td>optional character string to specify the font for the labels and annotations.</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>optional symbol expansion factor.</td></tr><tr data-args="constarea" data-r="constarea"><td><code>constarea</code></td><td><code>constarea</code></td><td><code>False</code></td><td>logical to specify whether the height of the polygons (when adding multiple) should be adjusted so that the area of the polygons is constant (the default is False).</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments, passed on to addpoly.default.</td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The trace of the forest plot to which the polygons are added (returned by forest as result[&quot;trace&quot;]). It supplies the plot region and the forest plot settings that R keeps internally; it is required.</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to render the updated plot with matplotlib.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Optional matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to add one or more polygons to an existing forest plot created with the forest function. For example, pooled estimates based on a model involving moderators can be added to the plot this way (see Examples).</p><p>To use the function, one should specify the values at which the polygons should be drawn (via the x argument) together with the corresponding variances (via the vi argument) or with the corresponding standard errors (via the sei argument). Alternatively, one can specify the values at which the polygons should be drawn together with the corresponding confidence interval bounds (via the ci_lb and ci_ub arguments). Optionally, one can also specify the bounds of the corresponding prediction interval bounds via the pi_lb and pi_ub arguments.</p><p>If unspecified, arguments annotate, digits, width, transf, atransf, targs, efac, fonts, cex, annosym, and textpos are automatically set equal to the same values that were used when creating the forest plot.</p>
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
<ul class="see-also"><li><a href="../forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li><li><a href="addpoly.default.html"><code>addpoly.default</code></a>: add polygons from estimates given directly</li><li><a href="addpoly.rma.html"><code>addpoly.rma</code></a>: add the pooled estimate of a fitted model to a forest plot</li><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/addpoly.predict.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, forest
import numpy as np
from metafor import escalc, rma, predict, addpoly

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)

### forest plot of the observed risk ratios
fo = None
alloc = np.asarray(dat0["alloc"], dtype=object)
alloc_key = np.unique(alloc.astype(str), return_inverse=True)[1] * 1000.0 + np.arange(len(alloc))   # R: order=alloc (character sort keys); the package needs numeric keys
fo = forest(np.asarray(dat["yi"], float), vi=np.asarray(dat["vi"], float), measure="RR", slab=slab,
                    atransf=np.exp, xlim=(-9, 5), ylim=(-5, 16), at=np.log([0.05, 0.25, 1, 4]), cex=0.9,
                    order=alloc_key, ilab=alloc.reshape(-1, 1), ilab_lab=["Allocation"], ilab_xpos=[-4.5],
                    header="Author(s) and Year")

### fit mixed-effects model with allocation method as a moderator
res = rma("yi", "vi", mods="~ 0 + alloc", data=dat)

### predicted log risk ratios for the different allocation methods
x = predict(res, newmods=np.eye(3))

### add predicted average risk ratios to the forest plot
addpoly(x, efac=1.2, col="gray", addpred=True,
        mlab=["Alternate Allocation", "Random Allocation", "Systematic Allocation"], trace=fo["trace"])
fo["trace"].abline(h=0)
fo["trace"].text(-9, -1, "Model-Based Estimates:", pos=4, cex=0.9, font=2)
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/addpoly.predict.rma.html#examples">the examples of the R help page <code>addpoly.predict.rma</code></a>.</p>
```
