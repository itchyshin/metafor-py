---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `addpoly.rma`

```{raw} html
<p class="rd-title">Add Polygons to Forest Plots (Method for &#x27;rma&#x27; Objects)</p><p class="small">R help page <a href="addpoly.rma.html"><code>addpoly.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/addpoly.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>addpoly.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../addpoly.html"><code>addpoly</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="addpoly.html"><code>addpoly</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>R draws on the current plot and returns nothing useful. Python returns a <code>dictionary of plot data</code> object holding <code>trace</code>, <code>usr</code>, <code>fig</code> and <code>ax</code>; the polygon is appended to the given trace.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, these values are read from the recorded forest plot passed via <code>trace</code>.</li><li>In Python, <code>addpoly</code> is the generic function: it calls <code>addpoly.rma</code> for a fitted model, <code>addpoly_predict</code> for the result of <code>predict</code>, and <code>addpoly.default</code> for numbers.</li></ul><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: a forest plot of a Mantel-Haenszel analysis of the BCG data, the pooled estimate of a random-effects model added with <code>addpoly</code>, and a forest plot with the studies grouped by allocation method and a polygon per subgroup.</p></div>
```

## Description

```{raw} html
<p>Function to add a polygon to a forest plot showing the pooled estimate with corresponding confidence interval based on a fitted model (R: an object of class <code>&quot;rma&quot;</code>).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
addpoly(
    x, row=-2, level=None, annotate=None, addpred=False, predstyle=None,
    predlim=None, digits=None, width=None, mlab=None, transf=None,
    atransf=None, targs=None, efac=None, col=None, border=None, lty=None,
    fonts=None, cex=None, trace=None, draw=True, ax=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model object.<br><span class="small">Python: An intercept-only fit from <code>rma</code> / <code>rma_uni</code>, <code>rma_mh</code> or <code>rma_peto</code>.</span></td></tr><tr data-args="row" data-r="row"><td><code>row</code></td><td><code>row</code></td><td><code>-2</code></td><td>numeric value to specify the row (or more generally, the position) for plotting the polygon (the default is <code>-2</code>).</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. The default is to take the value from the object.</td></tr><tr data-args="annotate" data-r="annotate"><td><code>annotate</code></td><td><code>annotate</code></td><td><code>None</code></td><td>optional logical to specify whether annotations for the pooled estimate should be added to the plot.</td></tr><tr data-args="addpred" data-r="addpred"><td><code>addpred</code></td><td><code>addpred</code></td><td><code>False</code></td><td>logical to specify whether the prediction interval should be added to the plot (the default is <code>False</code>).</td></tr><tr data-args="predstyle" data-r="predstyle"><td><code>predstyle</code></td><td><code>predstyle</code></td><td><code>None</code></td><td>character string to specify the style of the prediction interval (either <code>&quot;line&quot;</code>, <code>&quot;line2&quot;</code>, <code>&quot;polygon&quot;</code>, <code>&quot;bar&quot;</code>, <code>&quot;shade&quot;</code>, or <code>&quot;dist&quot;</code>). Can be abbreviated. Setting this argument automatically sets <code>addpred=True</code>.</td></tr><tr data-args="predlim" data-r="predlim"><td><code>predlim</code></td><td><code>predlim</code></td><td><code>None</code></td><td>optional argument to specify the limits of the predictive distribution when <code>predstyle=&quot;dist&quot;</code>.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the annotations should be rounded.</td></tr><tr data-args="width" data-r="width"><td><code>width</code></td><td><code>width</code></td><td><code>None</code></td><td>optional integer to manually adjust the width of the columns for the annotations.</td></tr><tr data-args="mlab" data-r="mlab"><td><code>mlab</code></td><td><code>mlab</code></td><td><code>None</code></td><td>optional character string giving a label for the pooled estimate. If unspecified, the function sets a default label.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the pooled estimate and confidence interval bounds (e.g., <code>transf=np.exp</code>; see also <code>transf</code>).</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the annotations (e.g., <code>atransf=np.exp</code>; see also <code>transf</code>).</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via <code>transf</code> or <code>atransf</code>.</td></tr><tr data-args="efac" data-r="efac"><td><code>efac</code></td><td><code>efac</code></td><td><code>None</code></td><td>optional vertical expansion factor for the polygon.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the polygon.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional character string to specify the border color of the polygon.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the prediction interval.</td></tr><tr data-args="fonts" data-r="fonts"><td><code>fonts</code></td><td><code>fonts</code></td><td><code>None</code></td><td>optional character string to specify the font for the label and annotations.</td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>optional symbol expansion factor.</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Passed on to <code>addpoly.default</code>; this includes <code>annosym</code>, <code>textpos</code>, <code>rowadj</code>, <code>lcol</code>, <code>alim</code> and <code>olim</code>.</span></td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The recorded drawing steps of the forest plot to which the polygon is added, i.e. <code>fo[&quot;trace&quot;]</code> where <code>fo = forest(...)</code>. The plot region and the settings of the forest plot are taken from it. R keeps this information in a hidden environment instead. <span class="small">forest() returns the plot data with the recorded drawing (trace); draw=False records the plot without drawing it.</span></td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Whether to draw the updated plot with matplotlib.</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function can be used to add a four-sided polygon, sometimes called a summary &#x27;diamond&#x27;, to an existing forest plot created with the <code>forest</code> function. The polygon shows the pooled estimate (with its confidence interval bounds) based on an equal- or a random-effects model. Using this function, pooled estimates based on different types of models can be shown in the same plot. Also, pooled estimates based on a subgrouping of the studies can be added to the plot this way. See &#x27;Examples&#x27;.</p><p>If unspecified, arguments <code>annotate</code>, <code>digits</code>, <code>width</code>, <code>transf</code>, <code>atransf</code>, <code>targs</code>, <code>efac</code>, <code>fonts</code>, <code>cex</code>, <code>annosym</code>, and <code>textpos</code> are automatically set equal to the same values that were used when creating the forest plot.</p>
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
<ul class="see-also"><li><a href="../forest.html"><code>forest</code></a>: forest plot of the studies and the pooled estimate</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/addpoly.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, forest
import numpy as np
from metafor import escalc, rma, rma_mh, addpoly

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### meta-analysis of the log risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)

### forest plot of the observed risk ratios with the pooled estimate
fo = None
fo = forest(res, atransf=np.exp, xlim=(-8, 6), ylim=(-3, 16))

### meta-analysis of the log risk ratios using a random-effects model
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### add the pooled estimate from the random-effects model to the forest plot
addpoly(res, trace=fo["trace"])

### forest plot with subgrouping of studies and summaries per subgroup
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)
res = rma("yi", "vi", data=dat, slab=slab)
alloc = np.asarray(dat0["alloc"], dtype=object)
ilab = np.column_stack([np.asarray(dat0[k], float) for k in ("tpos", "tneg", "cpos", "cneg")])
tmp = None
alloc_key = np.unique(alloc.astype(str), return_inverse=True)[1] * 1000.0 + np.arange(len(alloc))   # R: order=alloc (character sort keys); the package needs numeric keys
tmp = forest(res, xlim=(-16, 4.6), at=np.log([0.05, 0.25, 1, 4]), atransf=np.exp, ilab=ilab,
                 ilab_lab=["TB+", "TB-", "TB+", "TB-"], ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.75,
                 ylim=(-2, 27), order=alloc_key, rows=[3, 4] + list(range(9, 16)) + list(range(20, 24)),
                 mlab="RE Model for All Studies", header="Author(s) and Year")
tmp["trace"].text([-8.75, -5.25], tmp["ylim"][1] - 0.2, ["Vaccinated", "Control"], font=2)
tmp["trace"].text(-16, [24, 16, 5], ["Systematic Allocation", "Random Allocation", "Alternate Allocation"],
                  font=4, pos=4)
for key, sub, row in (("L36", "systematic", 18.5), ("L38", "random", 7.5), ("L40", "alternate", 1.5)):
    res = rma("yi", "vi", data=dat, subset=(alloc == sub))
    addpoly(res, row=row, mlab="RE Model for Subgroup", trace=tmp["trace"])
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/addpoly.rma.html#examples">the examples of the R help page <code>addpoly.rma</code></a>.</p>
```
