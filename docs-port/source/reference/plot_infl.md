```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_infl`

## Signature

```text
def plot_infl(x, plotinf=True, plotdfbs=False, dfbsnew=False, logcov=True, slab_style=1, las=0, pch=21, bg=None, bg_infl=None, col_na=None, draw=True, ax=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: plot.infl.rma.uni(). <code>x</code> is the result of influence() for an rma.uni fit. Records one trace; the mfrow of every group of panels is kept in <code>trace.groups</code> ([(first record index, (nrow, ncol)), ...]) for the renderer.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>plot.infl.rma.uni</code>.</p>
<p>Reference topic: <code>plot.infl.rma.uni</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/plot.infl.rma.uni.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.infl.rma.uni</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>none stated for Python (the Julia label note is Julia-only).</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_infl">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>plot_infl</code>)</th><th>Julia (<code>plot_infl</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>plot.infl.rma.uni</td><td>plot.infl.rma.uni</td></tr>
<tr><th>R reference cases</th><td>6</td><td>6</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>6 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>6 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none stated for Python (the Julia label note is Julia-only).</td><td>Julia label abbreviation only for labels of 4 characters or fewer.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 6 on both. matched count: 6 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | plot.infl.rma.uni | 6 | 6 | 6 | Julia label abbreviation only for labels of 4 characters or fewer |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
