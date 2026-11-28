```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `qqnorm`

## Signature

```text
def qqnorm(y, type='rstandard', pch=21, col=None, bg=None, grid=False, envelope=None, level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False, offset=0.3, pos=13, lty=None, draw=True, ax=None, _trace=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: qqnorm() for rma.uni / rma.mh / rma.peto objects. Returns a PlotData (x, y, trace, fig, ax, usr).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>qqnorm.rma.glmm</code>, <code>qqnorm.rma.mh</code>, <code>qqnorm.rma.mv</code>, <code>qqnorm.rma.peto</code>, <code>qqnorm.rma.uni</code>.</p>
<p>Reference topic: <code>qqnorm.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/qqnorm.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>qqnorm (envelope=FALSE)</dd>
<dt>R reference cases</dt><dd>8</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>8 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>envelope=TRUE not implemented (R RNG).</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_qqnorm">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>qqnorm</code>)</th><th>Julia (<code>qqnorm</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>qqnorm (envelope=FALSE)</td><td>qqnorm</td></tr>
<tr><th>R reference cases</th><td>8</td><td>8</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>8 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>8 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>envelope=TRUE not implemented (R RNG).</td><td>envelope=TRUE is not implemented (R RNG).</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 8 on both. matched count: 8 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | qqnorm (envelope=FALSE) | 8 | 8 | 8 | envelope=TRUE not implemented (R RNG) |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
