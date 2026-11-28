```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `forest`

```{raw} html
<div class="note"><p><strong>In plain words.</strong> <code>forest</code> draws a forest plot: one row per study with its confidence interval, and the pooled result at the bottom. Call <code>metafor.forest(fit)</code> with a fitted model. It returns a Python object that holds the plot data; with matplotlib available you can save the figure with <code>result.fig.savefig("forest.png")</code>.</p></div>
```

## Signature

```text
def forest(x, annotate=True, addfit=True, addpred=False, predstyle='line', showweights=False, header=True, xlim=None, alim=None, olim=None, ylim=None, at=None, steps=5, level=None, refline=0, digits=2, width=None, xlab=None, slab=None, mlab=None, ilab=None, ilab_lab=None, ilab_xpos=None, ilab_pos=None, order=None, transf=None, atransf=None, targs=None, rows=None, efac=1, pch=15, psize=None, plim=(0.5, 1.5), colout='black', colci=None, col=None, border=None, shade=None, colshade=None, lty=None, cex=None, cex_lab=None, cex_axis=None, ax=None, draw=True, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: forest() / forest.rma(). Returns a PlotData (dict) like R&#x27;s invisible list; <code>.fig</code>/<code>.ax</code> added.</p><p><code>order</code> may be one of R&#x27;s keywords or a vector of sort keys (length k_all). <code>draw=False</code> only computes the layout. <code>textpos</code>, <code>top</code>, <code>rowadj</code>, <code>decreasing</code>, <code>at_lab</code>, <code>predtype</code> and <code>pi_type</code> are accepted through <code>**ddd</code> as in R&#x27;s dots.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>forest</code>, <code>forest.cumul.rma</code>, <code>forest.default</code>, <code>forest.rma</code>.</p>
<p>Reference topic: <code>forest</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/forest.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line); the Compared with R entry for forest.cumul.rma records &quot;Recorded as matching R (details below)&quot;. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>forest.rma, forest.default</dd>
<dt>R reference cases</dt><dd>35</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>34 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>forest.mods2: R&#x27;s own fit error (cond ~5e5), Py 1.0e-10 abs; the report says both Python and Julia are closer to the exact value than R, but no exact value or calculation is shown here, so that claim is unchecked on this site. forest.default has no separate comparison on record.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_forest">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>forest</code>)</th><th>Julia (<code>forest</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>forest.rma, forest.default</td><td>forest.rma and forest.default</td></tr>
<tr><th>R reference cases</th><td>35</td><td>35</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>34 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>34 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>forest.mods2: R&#x27;s own fit error (cond ~5e5), Py 1.0e-10 abs; the report says both Python and Julia are closer to the exact value than R, but no exact value or calculation is shown here, so that claim is unchecked on this site. forest.default has no separate comparison on record.</td><td>forest.mods2: R&#x27;s own fit is ill-conditioned (cond about 5e5); Julia 3.7e-11 absolute, closer to the exact value than R.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 35 on both. matched count: 34 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | forest.rma, forest.default | 35 | 34 | 34 | forest.mods2: R&#x27;s own fit error (cond ~5e5), Py 1.0e-10 abs, Jl 3.7e-11 abs, both closer to exact than R |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
