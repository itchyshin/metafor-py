```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `points`

```{raw} html
<p class="rd-title sig-summary">Scatter Plots / Bubble Plots</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.points(x, *args, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L481-L490">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/regplot.html"><code>regplot</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: points() for the result of regplot() (points.regplot); a plain data frame or list with &#x27;x&#x27; and &#x27;y&#x27; is
added to the current axes (points.default).</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>This is not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (dict-like) with the components listed below, plus trace (the recorded graphics calls), fig and ax (the matplotlib figure and axes when draw=True), usr, order (1-based drawing order, as in R), pred (fitted values at the points), offset and labsize. In R the object is returned invisibly. Using points_regplot(), one can redraw the points (and labels) in case one wants to superimpose the points on top of any elements that were added manually to the plot (see &#x27;Examples&#x27;).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to create scatter plots / bubble plots based on meta-regression models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

regplot(
    x, mod=None, pred=True, ci=True, pi=False, shade=True, xlim=None,
    ylim=None, predlim=None, olim=None, xlab=None, ylab=None, at=None,
    digits=2, transf=None, atransf=None, targs=None, level=None, pch=None,
    psize=None, plim=(0.5, 3), col=None, bg=None, slab=None, grid=False,
    refline=None, label=None, offset=(1, 1), labsize=1, lcol=None, lwd=None,
    lty=None, legend=False, xvals=None, grep=False, fixed=False, at_lab=None,
    draw=True, ax=None, **ddd
)
# S3 method for class 'rma'
regplot(
    x, mod=None, pred=True, ci=True, pi=False, shade=True, xlim=None,
    ylim=None, predlim=None, olim=None, xlab=None, ylab=None, at=None,
    digits=2, transf=None, atransf=None, targs=None, level=None, pch=None,
    psize=None, plim=(0.5, 3), col=None, bg=None, slab=None, grid=False,
    refline=None, label=None, offset=(1, 1), labsize=1, lcol=None, lwd=None,
    lty=None, legend=False, xvals=None, grep=False, fixed=False, at_lab=None,
    draw=True, ax=None, **ddd
)
# S3 method for class 'regplot'
points_regplot(x, trace=None, **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a model fitted with rma_uni() (or rma()) that includes one or multiple moderators (or the result of regplot() for points_regplot()).<br><span class="small">Python: R also accepts rma.mv and rma.glmm fits; in Python only rma_uni() fits can be plotted so far (other classes raise an error).</span></td></tr><tr data-args="" data-r="mod"><td><em>not an argument of points</em></td><td><code>mod</code></td><td><code>n/a</code></td><td>either a scalar to specify the position (1-based, as in R) of the moderator variable in the model or a string to specify the name of the moderator variable. Can be left unspecified when the model has a single moderator.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>mod</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pred"><td><em>not an argument of points</em></td><td><code>pred</code></td><td><code>n/a</code></td><td>logical to specify whether the (marginal) regression line based on the moderator should be added to the plot (the default is True).<br><span class="small">Python: Passing a result from predict() to pred is not available in Python yet; only True/False is accepted.</span><br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>pred</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ci"><td><em>not an argument of points</em></td><td><code>ci</code></td><td><code>n/a</code></td><td>logical to specify whether the corresponding confidence interval bounds should be added to the plot (the default is True).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>ci</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pi"><td><em>not an argument of points</em></td><td><code>pi</code></td><td><code>n/a</code></td><td>logical to specify whether the corresponding prediction interval bounds should be added to the plot (the default is False).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>pi</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="shade"><td><em>not an argument of points</em></td><td><code>shade</code></td><td><code>n/a</code></td><td>logical to specify whether the confidence/prediction interval regions should be shaded (the default is True). Can also be a two-element vector of strings to specify the colors for shading the confidence and prediction interval regions (if shading only the former, a single color can also be specified).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>shade</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="xlim"><td><em>not an argument of points</em></td><td><code>xlim</code></td><td><code>n/a</code></td><td>x-axis limits (a pair of numbers). If unspecified, the function sets the x-axis limits to some sensible values.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>xlim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ylim"><td><em>not an argument of points</em></td><td><code>ylim</code></td><td><code>n/a</code></td><td>y-axis limits (a pair of numbers). If unspecified, the function sets the y-axis limits to some sensible values.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>ylim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="predlim"><td><em>not an argument of points</em></td><td><code>predlim</code></td><td><code>n/a</code></td><td>argument to specify the limits of the (marginal) regression line (a pair of numbers). If unspecified, the limits are based on the range of the moderator variable.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>predlim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="olim"><td><em>not an argument of points</em></td><td><code>olim</code></td><td><code>n/a</code></td><td>argument to specify observation limits (a pair of numbers). If unspecified, no limits are used.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>olim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="xlab"><td><em>not an argument of points</em></td><td><code>xlab</code></td><td><code>n/a</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>xlab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ylab"><td><em>not an argument of points</em></td><td><code>ylab</code></td><td><code>n/a</code></td><td>title for the y-axis. If unspecified, the function sets an appropriate axis title.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>ylab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="at"><td><em>not an argument of points</em></td><td><code>at</code></td><td><code>n/a</code></td><td>position of the y-axis tick marks and corresponding labels. If unspecified, the function sets the tick mark positions/labels to some sensible values.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>at</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="digits"><td><em>not an argument of points</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>integer to specify the number of decimal places to which the tick mark labels of the y-axis should be rounded (the default is 2).<br><span class="small">Python: R distinguishes 2L (trailing zeros dropped) from 2 (trailing zeros kept); Python takes a plain integer.</span><br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>digits</code>, default <code>2</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="transf"><td><em>not an argument of points</em></td><td><code>transf</code></td><td><code>n/a</code></td><td>argument to specify a function to transform the estimates and confidence/prediction interval bounds (e.g., transf=np.exp; see also transf). If unspecified, no transformation is used.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>transf</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="atransf"><td><em>not an argument of points</em></td><td><code>atransf</code></td><td><code>n/a</code></td><td>argument to specify a function to transform the y-axis labels (e.g., atransf=np.exp; see also transf). If unspecified, no transformation is used.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>atransf</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="targs"><td><em>not an argument of points</em></td><td><code>targs</code></td><td><code>n/a</code></td><td>optional arguments needed by the function specified via transf or atransf.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>targs</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="level"><td><em>not an argument of points</em></td><td><code>level</code></td><td><code>n/a</code></td><td>numeric value between 0 and 100 to specify the confidence/prediction interval level (see misc-options for details). The default is to take the value from the object.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>level</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pch"><td><em>not an argument of points</em></td><td><code>pch</code></td><td><code>n/a</code></td><td>plotting symbol to use for the estimates. By default, an open circle is used (symbol 21, filled with the background color bg). Can also be a vector of values.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>pch</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="psize"><td><em>not an argument of points</em></td><td><code>psize</code></td><td><code>n/a</code></td><td>numeric value to specify the point sizes for the estimates. If unspecified, the point sizes are a function of the model weights. Can also be a vector of values. Can also be a string (either &quot;seinv&quot; or &quot;vinv&quot;) to make the point sizes proportional to the inverse standard errors or inverse sampling variances.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>psize</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="plim"><td><em>not an argument of points</em></td><td><code>plim</code></td><td><code>n/a</code></td><td>numeric vector of length 2 to scale the point sizes (ignored when a numeric value or vector is specified for psize). See &#x27;Details&#x27;.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>plim</code>, default <code>(0.5, 3)</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="col"><td><em>not an argument of points</em></td><td><code>col</code></td><td><code>n/a</code></td><td>string to specify the (border) color of the points (black when unspecified). Can also be a vector.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>col</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="bg"><td><em>not an argument of points</em></td><td><code>bg</code></td><td><code>n/a</code></td><td>string to specify the background color of open plot symbols (a light grey when unspecified). Can also be a vector.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>bg</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="slab"><td><em>not an argument of points</em></td><td><code>slab</code></td><td><code>n/a</code></td><td>vector with labels for the k studies. If unspecified, the function tries to extract study labels from x.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>slab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="grid"><td><em>not an argument of points</em></td><td><code>grid</code></td><td><code>n/a</code></td><td>logical to specify whether a grid should be added to the plot. Can also be a color name for the grid.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>grid</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="refline"><td><em>not an argument of points</em></td><td><code>refline</code></td><td><code>n/a</code></td><td>optional numeric value to specify the location of a horizontal reference line that should be added to the plot.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>refline</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="label"><td><em>not an argument of points</em></td><td><code>label</code></td><td><code>n/a</code></td><td>argument to control the labeling of the points (the default, None, is the same as R&#x27;s FALSE, so no points are labeled). See &#x27;Details&#x27;.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>label</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="offset"><td><em>not an argument of points</em></td><td><code>offset</code></td><td><code>n/a</code></td><td>argument to control the distance between the points and the corresponding labels. See &#x27;Details&#x27;.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>offset</code>, default <code>(1, 1)</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="labsize"><td><em>not an argument of points</em></td><td><code>labsize</code></td><td><code>n/a</code></td><td>numeric value to control the size of the labels.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>labsize</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lcol"><td><em>not an argument of points</em></td><td><code>lcol</code></td><td><code>n/a</code></td><td>optional vector of (up to) four elements to specify the color of the regression line, of the confidence interval bounds, of the prediction interval bounds, and of the horizontal reference line.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>lcol</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lty"><td><em>not an argument of points</em></td><td><code>lty</code></td><td><code>n/a</code></td><td>optional vector of (up to) four elements to specify the line type of the regression line, of the confidence interval bounds, of the prediction interval bounds, and of the horizontal reference line.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>lty</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lwd"><td><em>not an argument of points</em></td><td><code>lwd</code></td><td><code>n/a</code></td><td>optional vector of (up to) four elements to specify the line width of the regression line, of the confidence interval bounds, of the prediction interval bounds, and of the horizontal reference line.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>lwd</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="legend"><td><em>not an argument of points</em></td><td><code>legend</code></td><td><code>n/a</code></td><td>logical to specify whether a legend should be added to the plot (the default is False). Can also be a position keyword or a dict. See &#x27;Details&#x27;.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>legend</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="xvals"><td><em>not an argument of points</em></td><td><code>xvals</code></td><td><code>n/a</code></td><td>optional numeric vector to specify the values of the moderator for which predicted values should be computed.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>xvals</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. For points_regplot(), further graphical arguments are recorded on the redrawn points and labels.<br><span class="small">Python: regplot() itself takes no further graphical arguments in Python yet (for example, R&#x27;s xaxt=&quot;n&quot; cannot be passed); unknown keyword arguments raise an error.</span><br><span class="small">Python: also accepted here: <code>grep, fixed</code> (When mod is a string and grep=True, the moderator is found by a regular-expression search of the coefficient names (fixed=True matches the string literally); otherwise an exact or unique partial match is used.); <code>at_lab</code> (Optional labels for the y-axis tick marks given via at (replaces the automatically formatted labels).); <code>draw, ax</code> (Draw=True renders the recorded plot with matplotlib (into the axes ax if given); draw=False only records the graphics calls (returned as the trace element).); <code>trace (points_regplot)</code> (For points_regplot(): the trace to which the points are added (for example the trace element of the regplot() result); a new trace if None.)</span></td></tr><tr data-args="" data-r=""><td><code>grep</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> When mod is a string and grep=True, the moderator is found by a regular-expression search of the coefficient names (fixed=True matches the string literally); otherwise an exact or unique partial match is used.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>grep</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>fixed</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> When mod is a string and grep=True, the moderator is found by a regular-expression search of the coefficient names (fixed=True matches the string literally); otherwise an exact or unique partial match is used.<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>fixed</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>at_lab</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Optional labels for the y-axis tick marks given via at (replaces the automatically formatted labels).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>at_lab</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Draw=True renders the recorded plot with matplotlib (into the axes ax if given); draw=False only records the graphics calls (returned as the trace element).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Draw=True renders the recorded plot with matplotlib (into the axes ax if given); draw=False only records the graphics calls (returned as the trace element).<br><span class="small">Python: taken by <a href="regplot.html"><code>regplot</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>trace</code><br><em>not an argument of points</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> For points_regplot(): the trace to which the points are added (for example the trace element of the regplot() result); a new trace if None.<br><span class="small">Python: taken by <a href="points_regplot.html"><code>points_regplot</code></a> (<code>trace</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The function draws a scatter plot of the values of a moderator variable in a meta-regression model (on the x-axis) against the effect size estimates (on the y-axis). The regression line from the model (with corresponding confidence interval bounds) is added to the plot by default. These types of plots are also often referred to as &#x27;bubble plots&#x27; as the points are typically drawn in different sizes to reflect their precision or weight in the model.</p><p>If the model includes multiple moderators, one must specify via argument mod either the position (as a number) or the name (as a string) of the moderator variable to place on the x-axis. The regression line then reflects the &#x27;marginal&#x27; relationship between the chosen moderator and the estimates (i.e., all other moderators except the one being plotted are held constant at their means).</p><p>By default (i.e., when psize is not specified), the size of the points is a function of the square root of the model weights. This way, their area is proportional to the weights. However, the point sizes are rescaled so that the smallest point size is plim[1] and the largest point size is plim[2] (R&#x27;s 1-based positions; the first and second elements). As a result, their relative sizes (i.e., areas) no longer exactly correspond to their relative weights. If exactly relative point sizes are desired, one can set the second element of plim to a missing value (np.nan), in which case the points are rescaled so that the smallest point size corresponds to the first element and all other points are scaled accordingly. As a result, the largest point may be very large. Alternatively, one can set the first element to a missing value, in which case the points are rescaled so that the largest point size corresponds to the second element and all other points are scaled accordingly. As a result, the smallest point may be very small. To avoid the latter, one can also give a third element, which enforces a minimal point size.</p><p>One can also set psize to a scalar (e.g., psize=1) to avoid that the points are drawn in different sizes. One can also specify the point sizes manually by passing a vector of the appropriate length to psize. Finally, one can also set psize to either &quot;seinv&quot; or &quot;vinv&quot; to make the point sizes proportional to the inverse standard errors or inverse sampling variances.</p><p>With the label argument, one can control whether points in the plot will be labeled. If label=&quot;all&quot; (or label=True), all points in the plot will be labeled. If label=&quot;ciout&quot; or label=&quot;piout&quot;, points falling outside of the confidence/prediction interval will be labeled. Alternatively, one can set this argument to a logical or numeric vector to specify which points should be labeled (numeric values are 1-based study positions, as in R). The labels are placed above the points when they fall above the regression line and otherwise below. With the offset argument, one can adjust the distance between the labels and the corresponding points. This can either be a single numeric value, which is used as a multiplicative factor for the point sizes (so that the distance between labels and points is larger for larger points) or a numeric vector with two values, where the first is used as an additive factor independent of the point sizes and the second again as a multiplicative factor for the point sizes. The values are given as percentages of the y-axis range. It may take some trial and error to find two values for the offset argument so that the labels are placed right next to the boundary of the points. With labsize, one can control the size of the labels.</p><p>One can also pass an object from predict() to the pred argument (together with xvals). This is useful when the meta-regression model reflects a more complex relationship between the moderator variable and the estimates (e.g., when using polynomials or splines) or when the model involves interactions.</p><p>By setting the legend argument to True, a legend is added to the plot. One can also use a keyword for this argument to specify the position of the legend (e.g., legend=&quot;topright&quot;). Finally, this argument can also be a dict, with keys x, y, inset, and cex, which control the position, inset and size of the legend (keys not specified are set to defaults).</p>
```

## Note

```{raw} html
<p>For certain types of models, it may not be possible to draw the prediction interval bounds (if this is the case, a warning will be issued).</p><p>For argument slab and when specifying vectors for arguments pch, psize, col, bg, and/or label (for a logical vector), the variables specified are assumed to be of the same length as the data passed to the model fitting function. Any subsetting and removal of studies with missing values is automatically applied to the variables specified via these arguments.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits (i.e., the estimates and confidence/prediction interval bounds cannot exceed those limits then).</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;regplot&quot;</code> with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>slab</code></td><td><code>slab</code></td><td>the study labels</td></tr><tr><td><code>ids</code></td><td><code>ids</code></td><td>the study ids</td></tr><tr><td><code>xi</code></td><td><code>xi</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>yi</code></td><td><code>yi</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr><tr><td><code>pch</code></td><td><code>pch</code></td><td>the plotting symbols of the points that were plotted.</td></tr><tr><td><code>psize</code></td><td><code>psize</code></td><td>the point sizes of the points that were plotted.</td></tr><tr><td><code>col</code></td><td><code>col</code></td><td>the colors of the points that were plotted.</td></tr><tr><td><code>bg</code></td><td><code>bg</code></td><td>the background colors of the points that were plotted.</td></tr><tr><td><code>label</code></td><td><code>label</code></td><td>logical vector indicating whether a point was labeled.</td></tr></tbody></table><p>Note that the object is returned invisibly. Using <code>points.regplot</code>, one can redraw the points (and labels) in case one wants to superimpose the points on top of any elements that were added manually to the plot (see &#x27;Examples&#x27;).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Thompson, S. G., &amp; Higgins, J. P. T. (2002). How should meta-regression analyses be undertaken and interpreted? Statistics in Medicine, 21(11), 1559-1573. <a href="https://doi.org/10.1002/sim.1187">https://doi.org/10.1002/sim.1187</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/regplot.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, predict, regplot

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

############################################################################
### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
print(res)

### draw plot
regplot(res, mod="ablat", xlab="Absolute Latitude")
### adjust x-axis limits and back-transform to risk ratios
regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], transf=np.exp)
### also extend the prediction limits for the regression line
regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp)
### add the prediction interval to the plot, add a reference line at 1, and add a legend
regplot(res, mod="ablat", pi=True, xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp,
        refline=1, legend=True)
### label points outside of the prediction interval
regplot(res, mod="ablat", pi=True, xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp,
        refline=1, legend=True, label="piout", labsize=0.8)

############################################################################
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
print(res)

### plot the marginal relationships
regplot(res, mod="ablat", xlab="Absolute Latitude")
regplot(res, mod="year", xlab="Publication Year")

############################################################################
### fit a quadratic polynomial meta-regression model
res = rma("yi", "vi", mods="~ ablat + I(ablat^2)", data=dat)
print(res)

### compute predicted values using predict()
xs = np.linspace(0, 60, 601)
tmp = predict(res, newmods=np.column_stack([xs, xs ** 2]))

### can now pass these results to the 'pred' argument (and have to specify xvals accordingly)
regplot(res, mod="ablat", pred=tmp, xlab="Absolute Latitude", xlim=[0, 60], xvals=xs)
### back-transform to risk ratios and add reference line
regplot(res, mod="ablat", pred=tmp, xlab="Absolute Latitude", xlim=[0, 60], xvals=xs,
                          transf=np.exp, refline=1)

############################################################################
### fit a model with an interaction between a quantitative and a categorical predictor
### (note: only for illustration purposes; this model is too complex for this dataset)
res = rma("yi", "vi", mods="~ ablat * alloc", data=dat)
print(res)

### draw bubble plot but do not add regression line or CI
tmp = regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], pred=False, ci=False)

### add regression lines for the three alloc levels (the lines()/points() drawing calls are base R, not translated)
xs = np.linspace(0, 60, 100)
z = np.zeros_like(xs); o = np.ones_like(xs)
preds = predict(res, newmods=np.column_stack([xs, z, z, z, z]))
preds = predict(res, newmods=np.column_stack([xs, o, z, xs, z]))
preds = predict(res, newmods=np.column_stack([xs, z, o, z, xs]))

### add points back to the plot (so they are on top of the lines)
# Python: points() is a base R graphics call, not translated

############################################################################
### an example where we place a dichotomous variable on the x-axis

### dichotomize the 'random' variable
dat["random"] = (np.asarray(dat["alloc"], dtype=object) == "random").astype(float)

### fit mixed-effects model with this dummy variable as moderator
res = rma("yi", "vi", mods="~ random", data=dat)
print(res)

### draw bubble plot
regplot(res, mod="random")
### draw bubble plot and add a nicer x-axis
regplot(res, mod="random", xlab="Method of Treatment Allocation")   # Python: axis() is base R graphics, not translated

############################################################################
### an example where we place a categorical variable with more than two levels
### on the x-axis; this is done with a small trick, representing the moderator
### as a polynomial regression model

### fit mixed-effects model with a three-level factor
res = rma("yi", "vi", mods="~ alloc", data=dat)
print(res)

### compute the predicted pooled effect for each level of the factor
print(predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]], dtype=float)))

### represent the three-level factor as a quadratic polynomial model
levs = sorted(set(dat["alloc"]))
dat["anum"] = np.array([levs.index(a) + 1 for a in dat["alloc"]], dtype=float)
res = rma("yi", "vi", mods="~ poly(anum, degree=2, raw=TRUE)", data=dat)
print(res)

### compute the predicted pooled effect for each level of the factor
### (note that these values are exactly the same as above)
pred = predict(res, newmods=np.column_stack([[1., 2., 3.], [1., 4., 9.]]))
print(pred)

### draw bubble plot, placing the linear (1:3) term on the x-axis and add a
### nicer x-axis for the three levels
regplot(res, mod=2, pred=pred, xvals=[1, 2, 3], xlim=[1, 3], xlab="Allocation Method")
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (191 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0764 (SE = 0.0591)
tau (square root of estimated tau^2 value):             0.2763
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 16.3571, p-val &lt; .0001

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.2515  0.2491   1.0095  0.3127  -0.2368   0.7397      
ablat     -0.0291  0.0072  -4.0444  &lt;.0001  -0.0432  -0.0150  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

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
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0806 (SE = 0.0658)
tau (square root of estimated tau^2 value):             0.2840
I^2 (residual heterogeneity / unaccounted variability): 66.62%
H^2 (unaccounted variability / sampling variability):   3.00
R^2 (amount of heterogeneity accounted for):            74.26%

Test for Residual Heterogeneity:
QE(df = 10) = 28.4961, p-val = 0.0015

Test of Moderators (coefficients 2:3):
QM(df = 2) = 16.9151, p-val = 0.0002

Model Results:

            estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt      -0.3889  0.6285  -0.6188  0.5360  -1.6207  0.8429    
ablat         0.0218  0.0464   0.4699  0.6385  -0.0692  0.1128    
I(ablat^2)   -0.0008  0.0007  -1.1100  0.2670  -0.0022  0.0006    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.2465 (SE = 0.2085)
tau (square root of estimated tau^2 value):             0.4965
I^2 (residual heterogeneity / unaccounted variability): 70.49%
H^2 (unaccounted variability / sampling variability):   3.39
R^2 (amount of heterogeneity accounted for):            21.30%

Test for Residual Heterogeneity:
QE(df = 7) = 20.7809, p-val = 0.0041

Test of Moderators (coefficients 2:6):
QM(df = 5) = 7.4799, p-val = 0.1873

Model Results:

                       estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt                  0.0209  0.8027   0.0260  0.9792  -1.5525  1.5942    
ablat                   -0.0183  0.0239  -0.7658  0.4438  -0.0653  0.0286    
allocrandom              0.0068  0.9689   0.0070  0.9944  -1.8922  1.9058    
allocsystematic          0.4711  1.2713   0.3705  0.7110  -2.0206  2.9627    
ablat:allocrandom       -0.0098  0.0279  -0.3518  0.7250  -0.0645  0.0449    
ablat:allocsystematic   -0.0125  0.0391  -0.3193  0.7495  -0.0892  0.0642    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3184 (SE = 0.1779)
tau (square root of estimated tau^2 value):             0.5642
I^2 (residual heterogeneity / unaccounted variability): 89.92%
H^2 (unaccounted variability / sampling variability):   9.92
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 11) = 138.5113, p-val &lt; .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 1.8327, p-val = 0.1758

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt   -0.4673  0.2574  -1.8157  0.0694  -0.9717  0.0371  . 
random    -0.4900  0.3619  -1.3538  0.1758  -1.1994  0.2194    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.7675, p-val = 0.4132

Model Results:

                 estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt           -0.5180  0.4412  -1.1740  0.2404  -1.3827  0.3468    
allocrandom       -0.4478  0.5158  -0.8682  0.3853  -1.4588  0.5632    
allocsystematic    0.0890  0.5600   0.1590  0.8737  -1.0086  1.1867    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]], dtype=float)))</code></p><pre class="out">     pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
1 -0.5180 0.4412 -1.3827  0.3468 -1.9796 0.9437 
2 -0.9658 0.2672 -1.4896 -0.4420 -2.2554 0.3238 
3 -0.4289 0.3449 -1.1050  0.2472 -1.7875 0.9297 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.7675, p-val = 0.4132

Model Results:

                                     estimate      se     zval    pval    ci.lb 
intrcpt                                0.9145  1.5854   0.5768  0.5641  -2.1929 
poly(anum, degree = 2, raw = TRUE)1   -1.9248  1.6208  -1.1876  0.2350  -5.1015 
poly(anum, degree = 2, raw = TRUE)2    0.4923  0.3871   1.2719  0.2034  -0.2663 
                                      ci.ub    
intrcpt                              4.0219    
poly(anum, degree = 2, raw = TRUE)1  1.2519    
poly(anum, degree = 2, raw = TRUE)2  1.2510    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(pred)</code></p><pre class="out">     pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
1 -0.5180 0.4412 -1.3827  0.3468 -1.9796 0.9437 
2 -0.9658 0.2672 -1.4896 -0.4420 -2.2554 0.3238 
3 -0.4289 0.3449 -1.1050  0.2472 -1.7875 0.9297 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>points() on regplot results (dispatch; outcome and error)</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 1 of the 4 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. These counts include 2 cases that compare R&#x27;s base behaviour (data frames and lists), not only <code>metafor</code>&#x27;s own methods. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>points() on a plain data frame and a list (compared with the base R behaviour, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 of the 2 R cases matched, 0 did not; 1 of the 2 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pd); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. These counts include 2 cases that compare R&#x27;s base behaviour (data frames and lists), not only <code>metafor</code>&#x27;s own methods. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and 4 to not matched (sel/negexp/boot-seed, sel/negexp/wald, sel/negexp1/boot-seed, sel/negexp1/wald); the comparison as a whole now matches 459 of its 465 compared cases (463 of 465 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 459 of its 465 compared cases (459 of 465 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#prd_points_generic_regplot_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.points(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/regplot.html"><code>regplot</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/regplot.html"><code>regplot</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/regplot.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>points.regplot</code>.</p>
<p>R help page: <a href="topics/regplot.html"><code>regplot</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
