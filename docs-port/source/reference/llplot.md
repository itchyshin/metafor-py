```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `llplot`

## Signature

```text
def llplot(measure=None, yi=None, vi=None, sei=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, data=None, subset=None, drop00=True, xvals=1000, xlim=None, ylim=None, xlab=None, ylab=None, scale=True, lty=None, lwd=None, col=None, level=99.99, refline=0, onlyo1=False, addyi=True, addvi=True, draw=True, ax=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: llplot(). Returns a PlotData with <code>lls</code> (the k x xvals likelihood matrix R returns), trace, fig, ax, usr.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>llplot</code>.</p>
<p>Reference topic: <code>llplot</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/llplot.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>llplot (GEN, OR; PETO/RR/RD = R errors)</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R&#x27;s BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_llplot">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>llplot</code>)</th><th>Julia (<code>llplot</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>llplot (GEN, OR; PETO/RR/RD = R errors)</td><td>llplot</td></tr>
<tr><th>R reference cases</th><td>7</td><td>7 (PETO, RR, RD are R errors)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>5 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>6 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R&#x27;s BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15.</td><td>llplot.OR: Julia 1.3e-10 relative; R&#x27;s BiasedUrn dFNCHypergeo rounding (the two implementations agree with 40-digit mpmath to 1e-15).</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 7 on both. matched count DIFFERS: Python 5, Julia 6. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | llplot (GEN, OR; PETO/RR/RD = R errors) | 7 | 5 | 6 | llplot.OR: Py 3.3e-10, Jl 1.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R&#x27;s BiasedUrn dFNCHypergeo rounding; implementations agree with 40-digit mpmath to 1e-15 |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
