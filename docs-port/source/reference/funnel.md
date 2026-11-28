```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `funnel`

## Signature

```text
def funnel(x, yaxis='sei', xlim=None, ylim=None, xlab=None, ylab=None, slab=None, steps=5, at=None, atransf=None, targs=None, digits=None, level=None, addtau2=False, type='rstandard', back=None, shade=None, hlines=None, refline=None, lty=(3, 3), pch=19, col='black', bg=None, label=False, offset=0.4, legend=False, ax=None, draw=True, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: funnel() / funnel.rma(). Returns a PlotData (dict) with x, y, slab; <code>.fig</code>/<code>.ax</code> hold the figure.</p><p><code>refline=None</code> means &quot;use the default&quot; (the pooled estimate, or 0 for models with moderators); pass <code>refline=float(&#x27;nan&#x27;)</code> for R&#x27;s <code>refline=NULL</code> (label reference = mean of yi). <code>draw=False</code> skips matplotlib and only computes the returned data.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>funnel</code>, <code>funnel.default</code>, <code>funnel.rma</code>.</p>
<p>Reference topic: <code>funnel</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/funnel.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>funnel.rma / funnel.default</dd>
<dt>R reference cases</dt><dd>28</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>28 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>funnel.mv only matches with R&#x27;s sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8. So 28 of 28 does not mean every option matched R without that setting, and the free-fit difference (2.5e-8) is above 1e-10.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_funnel">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>funnel</code>)</th><th>Julia (<code>funnel</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>funnel.rma / funnel.default</td><td>funnel.rma and funnel.default</td></tr>
<tr><th>R reference cases</th><td>28</td><td>28</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>28 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>28 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>funnel.mv only matches with R&#x27;s sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8. So 28 of 28 does not mean every option matched R without that setting, and the free-fit difference (2.5e-8) is above 1e-10.</td><td>funnel.mv only matches with R&#x27;s sigma2 (0.313243533, not the REML optimum) held fixed; a free fit differs by 2.5e-8.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 28 on both. matched count: 28 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | funnel.rma/default | 28 | 28 | 28 | funnel.mv only matches with R&#x27;s sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8 |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
