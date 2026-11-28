```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_gosh`

## Signature

```text
def plot_gosh(x, het='I2', pch=16, cex=None, out=None, col=None, alpha=None, border=None, xlim=None, ylim=None, xhist=True, yhist=True, hh=0.3, breaks=None, adjust=None, lwd=None, labels=None, draw=True, ax=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: plot.gosh.rma() for intercept-only models (the scatterplot with marginal histograms and densities). The pairs() display of models with moderators is not implemented.</p><p>Returns the value of R&#x27;s final layout(matrix(1)) (1) as <code>res[&quot;value&quot;]</code>, plus <code>trace</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>plot.gosh.rma</code>.</p>
<p>Reference topic: <code>plot.gosh.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/plot.gosh.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line). Counts not reconciled: 7 of 7 cases are recorded as matching, yet the same record lists a difference from R in 36 of 511 DL subsets. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>gosh + plot.gosh</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 7 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets, mods pairs layout not implemented. The 7 of 7 count and this recorded difference are not reconciled in the reports.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 7 of 7 cases are recorded as matching, yet the same record lists a difference from R in 36 of 511 DL subsets. These numbers are not a match count.</strong></p>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_gosh">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>plot_gosh</code>)</th><th>Julia (<code>plot_gosh</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>gosh + plot.gosh</td><td>gosh and plot.gosh</td></tr>
<tr><th>R reference cases</th><td>7</td><td>7</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): 7 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>7 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets, mods pairs layout not implemented. The 7 of 7 count and this recorded difference are not reconciled in the reports.</td><td>gosh random subsets and the mods pairs layout are not implemented.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 7 on both. matched count: 7 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | gosh + plot.gosh | 7 | 7 | 7 | Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets, mods pairs layout not implemented |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
