---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `forest.rma`

```{raw} html
<p class="rd-title">Forest Plots (Method for &#x27;rma&#x27; Objects)</p><p class="small">R help page <a href="forest.rma.html"><code>forest.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/forest.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>forest.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../forest.html"><code>forest</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span> <span class="small">(its main page is the help page <a href="forest.html"><code>forest</code></a>)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Return value</h4><p>A dictionary of plot data (a dict) with the values chosen for the layout, as R returns invisibly, plus the matplotlib figure and axes when drawn.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>xlim</code></td><td><code>xlim</code></td><td>horizontal limits of the plot region.</td></tr><tr><td><code>alim</code></td><td><code>alim</code></td><td>x-axis limits.</td></tr><tr><td><code>at</code></td><td><code>at</code></td><td>positions of the x-axis tick marks.</td></tr><tr><td><code>ylim</code></td><td><code>ylim</code></td><td>y-axis limits.</td></tr><tr><td><code>rows</code></td><td><code>rows</code></td><td>rows in which the estimates are plotted.</td></tr><tr><td><code>cex</code></td><td><code>cex</code></td><td>character and symbol expansion factor used.</td></tr><tr><td><code>cex.lab</code></td><td><code>cex.lab</code></td><td>expansion factor used for the x-axis title.</td></tr><tr><td><code>cex.axis</code></td><td><code>cex.axis</code></td><td>expansion factor used for the x-axis labels.</td></tr><tr><td><code>ilab.xpos</code></td><td><code>ilab.xpos</code></td><td>horizontal positions of the ilab columns (None without ilab).</td></tr><tr><td><code>ilab.pos</code></td><td><code>ilab.pos</code></td><td>alignment of the ilab columns (None without ilab).</td></tr><tr><td><code>textpos</code></td><td><code>textpos</code></td><td>placement of the study labels and the annotations.</td></tr><tr><td><code>areas</code></td><td><code>areas</code></td><td>proportions of the plot width taken by the study labels, the forest, and the annotations.</td></tr><tr><td><code>fig, ax</code></td><td><code></code></td><td>the matplotlib figure and axes (when draw=True).</td></tr></tbody></table><h4 class="py-notes-h">Details: the Python version</h4><ul><li>The &quot;shade&quot; and &quot;dist&quot; styles are not available in Python yet.</li><li>This is not available in Python yet.</li></ul><h4 class="py-notes-h">Additional Optional Arguments: the Python version</h4><ul><li>annosym (R): the bracket, separator, minus and space symbols of the annotations; not available in Python yet.</li><li>tabfig (R): automatic annosym choice for fonts with tabular figures; not available in Python yet.</li></ul><h4 class="py-notes-h">Examples</h4><p>Calls to R&#x27;s par(), text() and abline() only change R&#x27;s graphics state and are left out. The steps using predstyle=&quot;shade&quot;, predstyle=&quot;dist&quot;, preddist and the rma_mv model raise an error because these are not available yet.</p></div>
```

## Description

```{raw} html
<p>Function to create forest plots for fitted rma models.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
forest(
    x, annotate=True, addfit=True, addpred=False, predstyle="line",
    showweights=False, header=True, xlim=None, alim=None, olim=None, ylim=None,
    at=None, steps=5, level=None, refline=0, digits=2, width=None, xlab=None,
    slab=None, mlab=None, ilab=None, ilab_lab=None, ilab_xpos=None,
    ilab_pos=None, order=None, transf=None, atransf=None, targs=None,
    rows=None, efac=1, pch=15, psize=None, plim=(0.5, 1.5), colout=None,
    colci=None, col=None, border=None, shade=None, colshade=None, lty=None,
    fonts=None, cex=None, cex_lab=None, cex_axis=None, par_cex=1.0,
    mfrow=(1, 1), preddist=None, predlim=None, trace=None, draw=True, ax=None,
    **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model object returned by rma (rma_uni).<br><span class="small">Python: A location-scale model raises R&#x27;s error (&quot;Method not available for objects of class \&quot;rma.ls\&quot;&quot;).</span></td></tr><tr data-args="annotate" data-r="annotate"><td><code>annotate</code></td><td><code>annotate</code></td><td><code>True</code></td><td>logical to specify whether annotations should be added to the plot (the default is True).</td></tr><tr data-args="addfit" data-r="addfit"><td><code>addfit</code></td><td><code>addfit</code></td><td><code>True</code></td><td>logical to specify whether the pooled estimate (for models without moderators) or fitted values (for models with moderators) should be added to the plot (the default is True). See &#x27;Details&#x27;.</td></tr><tr data-args="addpred" data-r="addpred"><td><code>addpred</code></td><td><code>addpred</code></td><td><code>False</code></td><td>logical to specify whether the prediction interval should be added to the plot (the default is False). See &#x27;Details&#x27;.</td></tr><tr data-args="predstyle" data-r="predstyle"><td><code>predstyle</code></td><td><code>predstyle</code></td><td><code>&quot;line&quot;</code></td><td>character string to specify the style of the prediction interval (either &quot;line&quot; (the default), &quot;line2&quot;, &quot;polygon&quot;, or &quot;bar&quot;). Specifying this argument automatically flips addpred=False to addpred=True.<br><span class="small">Python: The styles &quot;shade&quot; and &quot;dist&quot; are not available in Python yet and raise an error.</span></td></tr><tr data-args="preddist" data-r="preddist"><td><code>preddist</code></td><td><code>preddist</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: Supplying a predictive distribution manually is not available in Python yet.</span></td></tr><tr data-args="showweights" data-r="showweights"><td><code>showweights</code></td><td><code>showweights</code></td><td><code>False</code></td><td>logical to specify whether the annotations should also include the weights given to the estimates during the model fitting (the default is False). See &#x27;Details&#x27;.<br><span class="small">Python: Also accepts &quot;diagonal&quot; or &quot;rowsum&quot;; for rma_uni fits both give the inverse-variance weights.</span></td></tr><tr data-args="header" data-r="header"><td><code>header</code></td><td><code>header</code></td><td><code>True</code></td><td>logical to specify whether column headings should be added to the plot (the default is True). Can also be a character list to specify the left and right headings (or only the left one).</td></tr><tr data-args="xlim" data-r="xlim"><td><code>xlim</code></td><td><code>xlim</code></td><td><code>None</code></td><td>horizontal limits of the plot region. If unspecified, the function sets the horizontal plot limits to some sensible values.</td></tr><tr data-args="alim" data-r="alim"><td><code>alim</code></td><td><code>alim</code></td><td><code>None</code></td><td>the x-axis limits. If unspecified, the function sets the x-axis limits to some sensible values.</td></tr><tr data-args="olim" data-r="olim"><td><code>olim</code></td><td><code>olim</code></td><td><code>None</code></td><td>optional argument to specify observation limits (two values). If unspecified, no limits are used.</td></tr><tr data-args="ylim" data-r="ylim"><td><code>ylim</code></td><td><code>ylim</code></td><td><code>None</code></td><td>the y-axis limits of the plot. If unspecified, the function sets the y-axis limits to some sensible values. Can also be a single value to set the lower bound (while the upper bound is still set automatically).</td></tr><tr data-args="predlim" data-r="predlim"><td><code>predlim</code></td><td><code>predlim</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: Limits of the predictive distribution only apply to predstyle=&quot;dist&quot;, which is not available in Python yet.</span></td></tr><tr data-args="at" data-r="at"><td><code>at</code></td><td><code>at</code></td><td><code>None</code></td><td>position of the x-axis tick marks and corresponding labels. If unspecified, the function sets the tick mark positions/labels to some sensible values.</td></tr><tr data-args="steps" data-r="steps"><td><code>steps</code></td><td><code>steps</code></td><td><code>5</code></td><td>the number of tick marks for the x-axis (the default is 5). Ignored when the positions are specified via the at argument.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence (and prediction) interval level (see misc-options for details). The default is to take the value from the model object.</td></tr><tr data-args="refline" data-r="refline"><td><code>refline</code></td><td><code>refline</code></td><td><code>0</code></td><td>numeric value to specify the location of the vertical &#x27;reference&#x27; line (the default is 0). The line can be suppressed by setting this argument to None or float(&#x27;nan&#x27;).<br><span class="small">Python: Only a single value is accepted; several reference lines are not available yet.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>2</code></td><td>integer to specify the number of decimal places to which the annotations and tick mark labels of the x-axis should be rounded (the default is 2). Can also be a list or numpy array of two integers, the first to specify the number of decimal places for the annotations, the second for the x-axis labels (when showweights=True, a third value can be given for the weights).<br><span class="small">Python: R distinguishes 2L (an integer: trailing zeros of the axis labels are dropped) from 2 (a double: they are kept), and Python makes the same distinction. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int or float that you pass (digits=1) is read as R&#x27;s double and keeps the zeros (-1.0, -0.5, 0.0); a NumPy integer such as numpy.int32(1) is read as R&#x27;s 1L and drops them (-1, -0.5, 0). Only the axis labels are affected. This changes the labels of calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction.</span></td></tr><tr data-args="width" data-r="width"><td><code>width</code></td><td><code>width</code></td><td><code>None</code></td><td>optional integer to manually adjust the width of the columns for the annotations (either a single integer or a list or numpy array of the same length as the number of annotation columns).</td></tr><tr data-args="xlab" data-r="xlab"><td><code>xlab</code></td><td><code>xlab</code></td><td><code>None</code></td><td>title for the x-axis. If unspecified, the function sets an appropriate axis title. Can also be a list or numpy array of three/two values (to also/only add labels at the end points of the x-axis limits).</td></tr><tr data-args="slab" data-r="slab"><td><code>slab</code></td><td><code>slab</code></td><td><code>None</code></td><td>optional list or numpy array with labels for the k studies. If unspecified, the function tries to extract study labels from x or simple labels are created within the function.</td></tr><tr data-args="mlab" data-r="mlab"><td><code>mlab</code></td><td><code>mlab</code></td><td><code>None</code></td><td>optional character string giving a label to the pooled estimate. If unspecified, the function sets a default label.</td></tr><tr data-args="ilab" data-r="ilab"><td><code>ilab</code></td><td><code>ilab</code></td><td><code>None</code></td><td>optional vector or 2-d numpy array (one column per variable) providing additional information about the studies that should be added to the plot.</td></tr><tr data-args="ilab_lab" data-r="ilab.lab"><td><code>ilab_lab</code></td><td><code>ilab.lab</code></td><td><code>None</code></td><td>optional character list or numpy array with (column) labels for the variable(s) given via ilab.</td></tr><tr data-args="ilab_xpos" data-r="ilab.xpos"><td><code>ilab_xpos</code></td><td><code>ilab.xpos</code></td><td><code>None</code></td><td>optional numeric list or numpy array to specify the horizontal position(s) of the variable(s) given via ilab.</td></tr><tr data-args="ilab_pos" data-r="ilab.pos"><td><code>ilab_pos</code></td><td><code>ilab.pos</code></td><td><code>None</code></td><td>integer(s) (either 1, 2, 3, or 4) to specify the alignment of the variable(s) given via ilab (2 means right, 4 means left aligned). If unspecified, the default is to center the values.</td></tr><tr data-args="order" data-r="order"><td><code>order</code></td><td><code>order</code></td><td><code>None</code></td><td>optional character string to specify how the studies should be ordered. Can also be a variable based on which the studies will be ordered. See &#x27;Details&#x27;.<br><span class="small">Python: A variable used for ordering must be numeric (for a text variable, convert it to integer codes first).</span></td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the estimates and confidence/prediction interval bounds (e.g., transf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="atransf" data-r="atransf"><td><code>atransf</code></td><td><code>atransf</code></td><td><code>None</code></td><td>optional argument to specify a function to transform the x-axis labels and annotations (e.g., atransf=numpy.exp; see also transf). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>optional arguments needed by the function specified via transf or atransf.</td></tr><tr data-args="rows" data-r="rows"><td><code>rows</code></td><td><code>rows</code></td><td><code>None</code></td><td>optional list or numpy array to specify the rows (or more generally, the positions) for plotting the estimates. Can also be a single value to specify the row of the first estimate (the remaining estimates are then plotted below this starting row).</td></tr><tr data-args="efac" data-r="efac"><td><code>efac</code></td><td><code>efac</code></td><td><code>1</code></td><td>vertical expansion factor for confidence interval limits, arrows, and the polygon. The default value of 1 should usually work fine. Can also be a list or numpy array of two numbers, the first for CI limits and arrows, the second for the polygon. Can also be a list or numpy array of three numbers, the first for CI limits, the second for arrows, the third for the polygon. Can also include a fourth element to adjust the height of the prediction interval when predstyle is not &quot;line&quot; or &quot;line2&quot;.</td></tr><tr data-args="pch" data-r="pch"><td><code>pch</code></td><td><code>pch</code></td><td><code>15</code></td><td>plotting symbol to use for the estimates. By default, a filled square is used (symbol 15). Can also be a list or numpy array of values.</td></tr><tr data-args="psize" data-r="psize"><td><code>psize</code></td><td><code>psize</code></td><td><code>None</code></td><td>optional numeric value to specify the point sizes for the estimates. If unspecified, the point sizes are a function of the model weights. Can also be a list or numpy array of values.</td></tr><tr data-args="plim" data-r="plim"><td><code>plim</code></td><td><code>plim</code></td><td><code>(0.5, 1.5)</code></td><td>numeric tuple or list of length 2 to scale the point sizes (ignored when psize is specified). See &#x27;Details&#x27;.</td></tr><tr data-args="colout" data-r="colout"><td><code>colout</code></td><td><code>colout</code></td><td><code>None</code></td><td>optional character string to specify the color of the estimates. Can also be a list or numpy array.</td></tr><tr data-args="colci" data-r="colci"><td><code>colci</code></td><td><code>colci</code></td><td><code>None</code></td><td>optional character string to specify the color of the CI lines. Can also be a list or numpy array.</td></tr><tr data-args="col" data-r="col"><td><code>col</code></td><td><code>col</code></td><td><code>None</code></td><td>optional character string to specify the color of the polygon.</td></tr><tr data-args="border" data-r="border"><td><code>border</code></td><td><code>border</code></td><td><code>None</code></td><td>optional character string to specify the border color of the polygon.</td></tr><tr data-args="shade" data-r="shade"><td><code>shade</code></td><td><code>shade</code></td><td><code>None</code></td><td>optional character string or a (logical or numeric) list or numpy array for shading rows of the plot. See &#x27;Details&#x27;.</td></tr><tr data-args="colshade" data-r="colshade"><td><code>colshade</code></td><td><code>colshade</code></td><td><code>None</code></td><td>optional argument to specify the color for the shading.</td></tr><tr data-args="lty" data-r="lty"><td><code>lty</code></td><td><code>lty</code></td><td><code>None</code></td><td>optional argument to specify the line type for the confidence intervals. If unspecified, the function sets this to &quot;solid&quot; by default.</td></tr><tr data-args="fonts" data-r="fonts"><td><code>fonts</code></td><td><code>fonts</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: Choosing fonts for the labels and annotations is not available in Python yet.</span></td></tr><tr data-args="cex" data-r="cex"><td><code>cex</code></td><td><code>cex</code></td><td><code>None</code></td><td>optional character and symbol expansion factor. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="cex_lab" data-r="cex.lab"><td><code>cex_lab</code></td><td><code>cex.lab</code></td><td><code>None</code></td><td>optional expansion factor for the x-axis title. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="cex_axis" data-r="cex.axis"><td><code>cex_axis</code></td><td><code>cex.axis</code></td><td><code>None</code></td><td>optional expansion factor for the x-axis labels. If unspecified, the function sets this to a sensible value.</td></tr><tr data-args="args kw ddd" data-r="..."><td><code>*args</code>, <code>**kw</code>, <code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. The additional optional arguments described under &#x27;Additional Optional Arguments&#x27; are given here by keyword: textpos, top, rowadj, decreasing, at_lab, predtype (or pi_type), and clim (an alias of olim). Any other name raises an error.<br><span class="small">Python: also accepted here: <code>top (via **ddd)</code> (Single numeric value to specify the amount of space (in terms of number of rows) to leave empty at the top of the plot (e.g., for adding headers). The default is 3.); <code>textpos (via **ddd)</code> (Numeric list of length 2 to specify the placement of the study labels and the annotations. The default is to use the horizontal limits of the plot region, i.e., the study labels to the right of xlim[0] and the annotations to the left of xlim[1].); <code>rowadj (via **ddd)</code> (Numeric list of length 3 to vertically adjust the position of the study labels, the annotations, and the extra information (if specified via ilab).)</span></td></tr><tr data-args="par_cex" data-r=""><td><code>par_cex</code></td><td><em>not in R</em></td><td><code>1.0</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="mfrow" data-r=""><td><code>mfrow</code></td><td><em>not in R</em></td><td><code>(1, 1)</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="trace" data-r=""><td><code>trace</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> An existing drawing record to add to.</td></tr><tr data-args="draw" data-r=""><td><code>draw</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> If False, only the layout values are computed and returned and nothing is drawn (matplotlib is then not needed).</td></tr><tr data-args="ax" data-r=""><td><code>ax</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into. If None, a new figure is created.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The plot shows the effect size estimates (by default as filled squares) with corresponding level% confidence intervals (as horizontal lines extending from the estimates). The confidence intervals are computed with $y_i \pm z_{crit} \sqrt{v_i}$, where $y_i$ denotes the estimate in the ith study, $v_i$ the corresponding sampling variance (and hence $SE_i = \sqrt{v_i}$ is the corresponding standard error), and $z_{crit}$ is the appropriate critical value from a standard normal distribution (e.g., 1.96 for a 95% CI).</p><h3 class="rd-sub">Equal- and Random-Effects Models</h3><p>For an equal- and a random-effects model (i.e., for models without moderators), a four-sided polygon, sometimes called a summary &#x27;diamond&#x27;, is added to the bottom of the forest plot, showing the pooled estimate based on the model (with the center of the polygon corresponding to the estimate and the left/right edges indicating the confidence interval limits). The col and border arguments can be used to adjust the (border) color of the polygon. Drawing of the polygon can be suppressed by setting addfit=False.</p><h3 class="rd-sub">Adding Additional Information to the Plot</h3><p>Additional columns with information about the studies can be added to the plot via the ilab argument. This can either be a single variable or an entire matrix (with as many rows as there are studies in the forest plot). The ilab_xpos argument can be used to specify the horizontal position of the variables specified via ilab. The ilab_pos argument can be used to specify how the variables should be aligned. The ilab_lab argument can be used to add headers to the columns.</p><p>A figure illustrates how the elements in a forest plot are arranged and the meaning of some of the arguments such as xlim, alim, at, ilab, ilab_xpos, and ilab_lab. It corresponds to forest(res, addpred=True, xlim=(-16, 7), at=[-3, -2, -1, 0, 1, 2], shade=True, ilab=..., ilab_xpos=[-9.5, -8, -6, -4.5], ilab_lab=[&quot;TB+&quot;, &quot;TB-&quot;, &quot;TB+&quot;, &quot;TB-&quot;], cex=0.75, header=&quot;Author(s) and Year&quot;) for the BCG vaccine data.</p><p>Additional pooled estimates can be added to the plot as polygons with the addpoly function. See the documentation for that function for examples.</p><p>When showweights=True, the annotations will include information about the weights given to the estimates during the model fitting. For simple models (such as those fitted with rma_uni), these weights correspond to the &#x27;inverse-variance weights&#x27; (but are given in percent). See weights for more details.</p><h3 class="rd-sub">Shading Rows</h3><p>With the shade argument, one can shade rows of the plot. The argument can be set to one of the following character strings: &quot;zebra&quot; (same as shade=True) or &quot;zebra2&quot; to use zebra-style shading (starting either at the first or second study) or to &quot;all&quot; in which case all rows are shaded. Alternatively, the argument can be set to a logical or numeric list or numpy array to specify which rows should be shaded. The colshade argument can be used to set the color of shaded rows.</p><h3 class="rd-sub">Prediction Interval for Random-Effects Models</h3><p>For random-effects models and if addpred=True (with predstyle=&quot;line&quot; as the default), a dotted line is added to the polygon which indicates the bounds of the prediction interval (Riley et al., 2011). When using predstyle=&quot;line2&quot;, the prediction interval bounds are also provided as part of the annotations.</p><p>Instead of showing the prediction interval as a dotted line around the polygon for the pooled estimate, one can choose a different style via the predstyle argument: predstyle=&quot;polygon&quot;: the prediction interval is shown as an additional polygon below the polygon for the pooled estimate; predstyle=&quot;bar&quot;: the prediction interval is shown as a bar below the polygon for the pooled estimate; predstyle=&quot;shade&quot;: the bar is shaded in color intensity in accordance with the density of the predictive distribution; predstyle=&quot;dist&quot;: the entire predictive distribution is shown and the regions beyond the prediction interval bounds are shaded in gray; the region below or above zero (depending on whether the pooled estimate is positive or negative) is also shaded in a lighter shade of gray.</p><p>In all of these cases, the prediction interval bounds are then also provided as part of the annotations. For predstyle=&quot;dist&quot;, the range of values for which the predictive distribution is shown can be adjusted via predlim, the shaded tail region via predtail, and the way the interval is constructed via predtype (see predict).</p><p>One can alternatively specify the predictive distribution manually via argument preddist (a list with the x-values and corresponding densities, or a numeric vector of sampled values, for example from the posterior distribution of a fully Bayesian model). When using preddist, the bounds of the prediction interval are by default obtained numerically from the corresponding empirical cumulative distribution function, unless elements pi.lb and pi.ub (and optionally level) are supplied.</p><p>For random-effects models fitted with rma_mv with multiple $\tau^2$ values, R allows the addpred argument to specify for which level of the inner factor the prediction interval should be provided.</p><h3 class="rd-sub">Meta-Regression Models</h3><p>For meta-regression models (i.e., models involving moderators), the fitted value for each study is added as a polygon to the plot. By default, the width of the polygons corresponds to the confidence interval limits for the fitted values. By setting addpred=True, the width reflects the prediction interval limits. Again, the col and border arguments can be used to adjust the (border) color of the polygons. These polygons can be suppressed by setting addfit=False.</p><h3 class="rd-sub">Applying a Transformation</h3><p>With the transf argument, the estimates and confidence/prediction interval bounds can be transformed with some suitable function. For example, when plotting log odds ratios, one could use transf=np.exp to obtain a forest plot showing the odds ratios. Note that when the transformation is non-linear (as is the case for transf=np.exp), the interval bounds will be asymmetric (which is visually not so appealing). Alternatively, one can use the atransf argument to transform the x-axis labels and annotations. For example, when using atransf=np.exp, the x-axis will correspond to a log scale. See transf for some other useful transformation functions in the context of a meta-analysis.</p><h3 class="rd-sub">Ordering of Studies</h3><p>By default, the studies are ordered from top to bottom (i.e., the first study in the dataset will be placed in row k, the second study in row k-1, and so on, until the last study, which is placed in the first row). The studies can be reordered with the order argument: order=&quot;rev&quot;: reverse order; order=&quot;est&quot;: by the estimates; order=&quot;fit&quot;: by the fitted values; order=&quot;prec&quot;: by their sampling variances; order=&quot;resid&quot;: by the size of their residuals; order=&quot;rstandard&quot;: by the size of their standardized residuals; order=&quot;abs.resid&quot;: by the size of their absolute residuals; order=&quot;abs.rstandard&quot;: by the size of their absolute standardized residuals.</p><p>Alternatively, it is also possible to set order equal to a variable based on which the studies will be ordered. One can also use the rows argument to specify the rows (or more generally, the positions) for plotting the estimates.</p><h3 class="rd-sub">Adjusting the Point Sizes</h3><p>By default (i.e., when psize is not specified), the point sizes are a function of the square root of the model weights. This way, their areas are proportional to the weights. However, the point sizes are rescaled so that the smallest point size is plim[0] and the largest point size is plim[1]. As a result, their relative sizes (i.e., areas) no longer exactly correspond to their relative weights. If exactly relative point sizes are desired, one can set the second element of plim to NaN, in which case the points are rescaled so that the smallest point size corresponds to the first element and all other points are scaled accordingly. As a result, the largest point may be very large. Alternatively, one can set the first element to NaN, in which case the points are rescaled so that the largest point size corresponds to the second element and all other points are scaled accordingly. As a result, the smallest point may be very small and essentially indistinguishable from the confidence interval line. To avoid the latter, one can also set a third element, which enforces a minimal point size.</p>
```

## Note

```{raw} html
<p>The function sets some sensible values for the optional arguments, but it may be necessary to adjust these in certain circumstances.</p><p>The function returns some information about the chosen values. Printing this information is useful as a starting point to customize the plot (see &#x27;Examples&#x27;).</p><p>For arguments slab and ilab and when specifying vectors for arguments pch, psize, order, colout and/or colci (and when shade is a logical vector), the variables specified are assumed to be of the same length as the data originally passed to the model fitting function. Any subsetting and removal of studies with missing values is automatically applied to the variables specified via these arguments.</p><p>If the number of studies is quite large, the labels, annotations, and symbols may become quite small and impossible to read. A taller figure may then provide a more readable result. Also, the cex, cex_lab, and cex_axis arguments are then useful to adjust the symbol and text sizes.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits (i.e., the estimates and confidence/prediction interval bounds cannot exceed those limits then).</p><p>For models without moderators, the col argument can also be a list or numpy array of two elements, the first for the color of the polygon, the second for the color of the line for the prediction interval. For predstyle=&quot;polygon&quot; and predstyle=&quot;bar&quot;, the second element of col can be used to adjust the polygon/bar color and the second element of border the border color. Setting a color to NaN makes it transparent.</p><p>The lty argument can also be a list or numpy array of up to three elements, the first for specifying the line type of the individual CIs (&quot;solid&quot; by default), the second for the line type of the prediction interval (&quot;dotted&quot; by default), the third for the line type of the horizontal lines that are automatically added to the plot (&quot;solid&quot; by default).</p>
```

## Additional Optional Arguments

```{raw} html
<p>top: the amount of space (in rows) to leave empty at the top of the plot (default 3).</p><p>textpos: placement of the study labels and the annotations.</p><p>rowadj: vertical adjustment of the study labels, the annotations, and the ilab columns.</p><p>annosym (R): the bracket, separator, minus and space symbols of the annotations.</p><p>tabfig (R): automatic annosym choice for fonts with tabular figures.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Lewis, S., &amp; Clarke, M. (2001). Forest plots: Trying to see the wood and the trees. British Medical Journal, 322(7300), 1479-1480. <a href="https://doi.org/10.1136/bmj.322.7300.1479">https://doi.org/10.1136/bmj.322.7300.1479</a></li><li>Riley, R. D., Higgins, J. P. T., &amp; Deeks, J. J. (2011). Interpretation of random effects meta-analyses. British Medical Journal, 342, d549. <a href="https://doi.org/10.1136/bmj.d549">https://doi.org/10.1136/bmj.d549</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="../rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="../rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="../addpoly.html"><code>addpoly</code></a>: add summary polygons to a forest plot</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/forest.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{raw} html
<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R's example: <code>coef()</code>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

# par()/text()/abline() calls (L18-L20, L78, L106-L110, L135-L138) change R's graphics state only: nothing to translate.

### meta-analysis of the log risk ratios using a random-effects model
bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
D = dict(draw=False)
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### default forest plot of the log risk ratios and pooled estimate
forest(res, **D)

### pooled estimate in row -1; studies in rows k=13 through 1; horizontal
### lines in rows 0 and k+1; two extra lines of space at the top for headings,
### and other annotations; headings in line k+2
# Python: the par() and text() calls that show the row numbers are not translated

### can also inspect defaults chosen
defaults = forest(res, **D)
print(defaults)

### several forest plots illustrating the use of various arguments
forest(res, **D)
forest(res, alim=(-3, 3), **D)
forest(res, alim=(-3, 3), order="rev", **D)
forest(res, alim=(-3, 3), order="prec", **D)
forest(res, alim=(-3, 3), order="est", **D)
forest(res, alim=(-3, 3), order=bcg["ablat"], **D)

### various ways to show the prediction interval
forest(res, addpred=True, **D)
forest(res, predstyle="line", **D)  # same
forest(res, predstyle="line2", **D)  # also show the prediction interval bounds
forest(res, predstyle="polygon", **D)
forest(res, predstyle="polygon", col=["black", "white"], **D)
forest(res, predstyle="bar", **D)
forest(res, predstyle="shade", **D)
forest(res, predstyle="dist", **D)

### specify the predictive distribution via the 'preddist' argument
pred = predict(res)
xs = np.linspace(-3, 3, 10000)
mu = float(np.ravel(res.beta)[0]); sd = float(np.ravel(pred.pi_se)[0])
dens = {"x": xs, "y": np.exp(-0.5 * ((xs - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))}   # dnorm(x, mean, sd)
forest(res, predstyle="dist", preddist=dens, **D)

### adjust xlim values to see how that changes the plot
defaults = forest(res, **D)
print(defaults["xlim"])  # this shows what xlim values were chosen by default
print(defaults["usr"][:2])   # or use par("usr") to get the same values (Python: the returned list has no 'usr' in the package)
forest(res, xlim=(-12, 16), **D)
forest(res, xlim=(-18, 10), **D)
forest(res, xlim=(-6, 4), **D)

### illustrate the transf argument (note the asymmetric CI bounds)
forest(res, transf=np.exp, at=np.arange(0, 8), xlim=(-8, 12), refline=1, **D)

### illustrate the atransf argument (note that the CIs now look symmetric)
forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4, 20]), xlim=(-8, 7), **D)

### showweights argument
forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4, 20]), xlim=(-8, 8), order="prec", showweights=True, **D)

### illustrate the shade argument
forest(res, shade="zebra", **D)  # string
forest(res, shade=np.asarray(bcg["year"]) >= 1970, **D)  # logical vector
forest(res, shade=[1, 5, 10], **D)  # numeric vector

ilab = np.column_stack([bcg["tpos"], bcg["tneg"], bcg["cpos"], bcg["cneg"]])
### forest plot with extra annotations
### note: may need to widen the plotting device to avoid overlapping text
forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-16, 6), ilab=ilab, ilab_lab=["TB+", "TB-", "TB+", "TB-"],
                          ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.85, header="Author(s) and Year", **D)
# Python: the text() call that adds the "Vaccinated" and "Control" headings is not translated

### mixed-effects model with absolute latitude as moderator
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", mods="~ ablat", data=bcg, slab=slab)

### forest plot with observed and fitted values
forest(res, xlim=(-9, 5), at=np.log([0.05, 0.25, 1, 4]), order="fit", ilab=np.asarray(bcg["ablat"], dtype=float)[:, None], ilab_xpos=[-4.5],
                          ilab_lab=["Latitude"], atransf=np.exp, header="Author(s) and Year", **D)

### meta-analysis of the log risk ratios using a random-effects model
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### for more complicated plots, the ylim and rows arguments may be useful
forest(res, **D)
forest(res, ylim=(-2, 16), **D)  # the default
forest(res, ylim=(-2, 20), **D)  # extra space in plot
forest(res, ylim=(-2, 20), rows=[17, 16, 15, 12, 11, 10, 9, 8, 7, 6, 3, 2, 1], **D)  # set positions

### forest plot with subgrouping of studies
### note: may need to widen plotting device to avoid overlapping text
tmp = forest(res, xlim=(-16, 6), at=np.log([0.05, 0.25, 1, 4]), atransf=np.exp, ilab=ilab, ilab_lab=["TB+", "TB-", "TB+", "TB-"],
                                 ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.85, ylim=(-2, 21), order=np.unique(np.asarray(bcg["alloc"]), return_inverse=True)[1] + 1,   # R: order=alloc (character); the package needs numeric sort keys
                                 rows=[1, 2, 5, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17], header="Author(s) and Year", shade=[3, 12, 18], **D)
# Python: the par() and text() calls that add the headings and subgroup labels are not translated

### see also the addpoly.rma function for an example where summaries
### for the three subgroups are added to such a forest plot

### illustrate the efac argument
forest(res, **D)
forest(res, efac=[0, 1, 1], **D)  # no vertical lines at the end of the CIs
forest(res, alim=(-3, 1), efac=[0, 1, 1], **D)  # still shows arrows when CIs extend beyond 'alim'

### illustrate use of the olim argument with a meta-analysis of raw proportions
### (data from Pritz, 1997); without olim=c(0,1), some of the CIs would have upper
### bounds larger than 1
dat = escalc(measure="PR", xi="xi", ni="ni", data=load_dataset("dat.pritz1997"))
pz = load_dataset("dat.pritz1997")
res = rma("yi", "vi", data=dat, slab=["%s) %s" % (a, b) for a, b in zip(pz["study"], pz["authors"])])
forest(res, xlim=(-0.8, 1.6), alim=(0, 1), psize=1, refline=float(np.ravel(res.beta)[0]), olim=(0, 1), **D)

### an example of a forest plot where the data have a multilevel structure and
### we want to reflect this by grouping together estimates from the same cluster
dat = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat,
             slab=["District %s, School: %s" % (a, b) for a, b in zip(dat["district"], dat["school"])])
dd = np.concatenate([[0], np.diff(np.asarray(dat["district"], dtype=float))]); dd[dd > 0] = 1
rows = np.arange(1, int(res.k) + 1) + np.cumsum(dd)
# Python: the par() and abline() calls are not translated
forest(res, cex=0.5, rows=rows, ylim=(-2, rows.max() + 3), **D)

### another approach where clusters are shaded in a zebra style
forest(res, cex=0.6, shade=(np.unique(np.asarray(dat["district"]), return_inverse=True)[1] + 1) % 2 != 0, **D)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python (3 lines)</summary><pre class="out">{&#x27;xlim&#x27;: [-7.74, 5.08], &#x27;alim&#x27;: [-3.0, 2.0], &#x27;at&#x27;: array([-3., -2., -1.,  0.,  1.,  2.]), &#x27;ylim&#x27;: [-2.0, 16.0], &#x27;rows&#x27;: array([ 1.,  2.,  3.,  4.,  5.,  6.,  7.,  8.,  9., 10., 11., 12., 13.]), &#x27;cex&#x27;: 1.0, &#x27;cex.lab&#x27;: 1.0, &#x27;cex.axis&#x27;: 1.0, &#x27;ilab.xpos&#x27;: None, &#x27;ilab.pos&#x27;: None, &#x27;textpos&#x27;: [-7.74, 5.08], &#x27;areas&#x27;: [0.4, 0.35, 0.25], &#x27;trace&#x27;: &lt;metafor.plot_trace.Trace object at 0x10e068910&gt;, &#x27;usr&#x27;: [-7.74, 5.08, -2.0, 16.0], &#x27;fig&#x27;: None, &#x27;ax&#x27;: None}
[-7.74, 5.08]
[-7.74, 5.08]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/forest.rma.html#examples">the examples of the R help page <code>forest.rma</code></a>.</p>
```
