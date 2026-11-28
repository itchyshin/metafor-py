```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_cumul`

## Signature

```text
def plot_cumul(x, yaxis=None, xlim=None, ylim=None, xlab=None, ylab=None, at=None, transf=None, atransf=None, targs=None, digits=None, cols=None, grid=True, pch=19, cex=1, lwd=2, draw=True, ax=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: plot.cumul.rma(). Returns the data frame R returns (estim, yval, col) plus <code>trace</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>plot.cumul.rma</code>.</p>
<p>Reference topic: <code>plot.cumul.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/plot.cumul.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>cumul data, plot.cumul, forest.cumul</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>none stated (cumul is the diagnostics suite&#x27;s; the plot suite wrote private copies).</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_cumul">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>plot_cumul</code>)</th><th>Julia (<code>plot_cumul</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>cumul data, plot.cumul, forest.cumul</td><td>cumul data, plot.cumul, forest.cumul</td></tr>
<tr><th>R reference cases</th><td>12</td><td>12</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>12 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>12 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none stated (cumul is the diagnostics suite&#x27;s; the plot suite wrote private copies).</td><td>cumul is the diagnostics suite&#x27;s; the plot suite wrote private copies for the traces.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 12 on both. matched count: 12 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | cumul data, plot.cumul, forest.cumul | 12 | 12 | 12 | cumul is the diagnostics suite&#x27;s; I wrote private copies |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
