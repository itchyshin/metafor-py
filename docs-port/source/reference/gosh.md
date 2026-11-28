```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `gosh`

## Signature

```text
def gosh(x, subsets=None, fast=True)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: gosh() for rma.uni, rma.mh and rma.peto objects: all 2^k - (subsets smaller than p) fits.</p><p>Only the exact enumeration is implemented (R draws random subsets when there are more than 10^6; those depend on R&#x27;s RNG). <code>fast=True</code> uses the closed forms R uses for weighted intercept-only FE and DL models; <code>fast=False</code> refits every subset with rma_uni (an independent check of the closed forms). rma.mh / rma.peto fits need <code>x.outdat_f</code> (see the project notes).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>gosh</code>, <code>gosh.rma</code>.</p>
<p>Reference topic: <code>gosh</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/gosh.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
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
<p>No export of the same R function in <code>metafor</code> for Julia at build time.</p>
```
