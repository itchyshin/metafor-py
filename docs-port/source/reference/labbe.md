```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `labbe`

## Signature

```text
def labbe(x, xlim=None, ylim=None, lim=None, xlab=None, ylab=None, flip=False, ci=False, pi=False, grid=False, legend=False, add=None, to=None, transf=None, targs=None, pch=21, psize=None, plim=(0.5, 3.5), col=None, bg=None, lty=None, llim=None, addyi=True, addvi=True, draw=True, ax=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: labbe() / labbe.rma(). Returns a PlotData (x, y, cex, pch, col, bg, ids, slab, trace, fig, ax, usr).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>labbe</code>, <code>labbe.rma</code>.</p>
<p>Reference topic: <code>labbe</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/labbe.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>labbe</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>7 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_labbe">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>labbe</code>)</th><th>Julia (<code>labbe</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>labbe</td><td>labbe</td></tr>
<tr><th>R reference cases</th><td>7</td><td>7</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>7 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>7 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 7 on both. matched count: 7 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | labbe | 7 | 7 | 7 | none |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
