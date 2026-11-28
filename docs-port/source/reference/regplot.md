```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `regplot`

## Signature

```text
def regplot(x, mod=None, pred=True, ci=True, pi=False, shade=True, xlim=None, ylim=None, predlim=None, olim=None, xlab=None, ylab=None, at=None, digits=2, transf=None, atransf=None, targs=None, level=None, pch=None, psize=None, plim=(0.5, 3), col=None, bg=None, slab=None, grid=False, refline=None, label=None, offset=(1, 1), labsize=1, lcol=None, lwd=None, lty=None, legend=False, xvals=None, grep=False, fixed=False, at_lab=None, draw=True, ax=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: regplot() / regplot.rma(). Returns a PlotData (slab, ids, xi, yi, pch, psize, col, bg, label, order, pred, offset, labsize, trace, fig, ax, usr); <code>order</code> is 1-based like R&#x27;s.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>regplot</code>, <code>regplot.rma</code>.</p>
<p>Reference topic: <code>regplot</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/regplot.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>regplot</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>8 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_regplot">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>regplot</code>)</th><th>Julia (<code>regplot</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>regplot</td><td>regplot</td></tr>
<tr><th>R reference cases</th><td>8</td><td>8</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>8 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>8 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 8 on both. matched count: 8 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | regplot | 8 | 8 | 8 | none |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
