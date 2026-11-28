```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `plot_profile`

## Signature

```text
def plot_profile(x, xlim=None, ylim=None, pch=19, xlab=None, ylab=None, main=None, refline=True, cline=False, draw=True, ax=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: plot.profile.rma() for a profile of one variance component.</p><p><code>x</code> is the profile.rma list (dict with R&#x27;s names): its first two elements are the grid of parameter values and the profile log-likelihood, plus comps, xlim, ylim, vc, maxll, method, exp, xlab and title. Profiles of several components (comps &gt; 1) are not implemented.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>plot.profile.rma</code>.</p>
<p>Reference topic: <code>profile.rma</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/profile.rma.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. The recorded cases cover the plotting step only; the profile calculation that feeds the plot is NOT VERIFIED, so the plot as a whole is not verified. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>plot.profile</dd>
<dt>R reference cases</dt><dd>2</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>2 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</dd>
<dt>Unmatched, measured gap</dt><dd>These 2 cases cover the plotting step only. The profile calculation that feeds the plot is counted separately under profile (30 of 30 cases there), and that record lists profile plots as NOT VERIFIED. So the plotting step matched R in 2 of 2 recorded cases, and the plot as a whole is not verified.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_profile">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>plot_profile</code>)</th><th>Julia (<code>plot_profile</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>plot.profile</td><td>plot.profile</td></tr>
<tr><th>R reference cases</th><td>2</td><td>2</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>2 (recorded test report only (the plot suite re-ran its own suites; the project team did not))</td><td>2 matched (recorded test report).</td></tr>
<tr><th>Unmatched, measured gap</th><td>These 2 cases cover the plotting step only. The profile calculation that feeds the plot is counted separately under profile (30 of 30 cases there), and that record lists profile plots as NOT VERIFIED. So the plotting step matched R in 2 of 2 recorded cases, and the plot as a whole is not verified.</td><td>Plot half only: the profile computation itself is measured under the profile rows.</td></tr>
</tbody></table>
<p class="note"><strong>Numbers: SAME NUMBERS (groups differ).</strong> R reference case count: 2 on both. matched count: 2 on both. The two implementations&#x27; reports divide the functions into different groups, so the group figures cover different sets of functions.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (plot comparison record): | plot.profile | 2 | 2 | 2 | plot half only; profile computation NOT VERIFIED |

The project notes (plot comparison record): Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.</pre>
```
