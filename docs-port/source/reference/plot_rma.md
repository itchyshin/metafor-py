```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_rma`

## Signature

```text
def plot_rma(x, qqplot=False, draw=True, ax=None, **kw)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: plot.rma.uni() / plot.rma.mh() / plot.rma.peto(). Extra keyword arguments (R&#x27;s <code>...</code>) are passed on to forest(), funnel() and radial() where those accept them (qqnorm() gets <code>envelope</code> only).</p><p>Records one trace for the four panels (<code>trace.groups</code> = [(0, (2, 2))] is the mfrow the renderer uses).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>plot.rma</code>.</p>
<p>Reference topic: <code>plot.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/plot.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.rma.uni / mh / peto</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>qqplot panel only in Python.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_plotrma">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>plot_rma</code>)</th><th>Julia (<code>plot_rma</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>plot.rma.uni / mh / peto</td><td>plot.rma.uni, plot.rma.mh, plot.rma.peto</td></tr>
<tr><th>R reference cases</th><td>6</td><td>6</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>6 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>6 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>qqplot panel only in Python.</td><td>none</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 6 on both. matched count: 6 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | plot.rma.uni/mh/peto | 6 | 6 | 6 | qqplot panel only in Python |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
