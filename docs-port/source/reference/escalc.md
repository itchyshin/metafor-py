```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `escalc`

```{raw} html
<div class="note"><p><strong>In plain words.</strong> <code>escalc</code> turns the numbers a study reports (for example 2-by-2 counts, or means, SDs and sample sizes) into an effect size <code>yi</code> and its sampling variance <code>vi</code>, which is what model-fitting functions such as <code>rma_uni</code> need. <code>measure</code> chooses the effect size (for example <code>"RR"</code> = log risk ratio, <code>"OR"</code> = log odds ratio, <code>"SMD"</code> = standardized mean difference). Worked examples: <a href="../examples/escalc-rr-bcg.html">log risk ratios</a> and <a href="../examples/escalc-smd-normand.html">standardized mean differences</a>.</p></div>
```

## Signature

```text
def escalc(measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None, sd2i=None, xi=None, mi=None, ri=None, ti=None, fi=None, pi=None, sdi=None, r2i=None, mini=None, maxi=None, ni=None, yi=None, vi=None, sei=None, data=None, slab=None, flip=None, subset=None, include=None, add=None, to='only0', drop00=False, vtype='LS', correct=True, cutoff=None, var_names=('yi', 'vi'), add_measure=False, append=True, replace=True, digits=None, **kwargs)
```

## Documentation

```{raw} html
<div class="docstring"><p>Calculate effect sizes and sampling variances (R: escalc()).</p><p>Arguments follow R (<code>var.names</code> -&gt; <code>var_names</code>, <code>add.measure</code> -&gt; <code>add_measure</code>); R&#x27;s non-standard evaluation is replaced by passing arrays, or a string naming a column of <code>data</code>. <code>add</code> defaults to 1/2 (0 for AS, PHI, ZPHI, RTET, ZTET, IRSD, PAS, PFT, IRS, IRFT). The dots arguments <code>onlyo1</code>, <code>addyi</code> and <code>addvi</code> are keyword arguments; other extra arguments are disregarded with a warning. <code>slab</code>, <code>subset</code>, <code>include</code> and <code>flip</code> accept arrays (logical / numeric / strings) or a column name. <code>yi</code> may carry a <code>slab</code> attribute via an <code>attrs</code> dict (an ndarray subclass with <code>.attrs</code>).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>escalc</code>.</p>
<p>Reference topic: <code>escalc</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/escalc.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line). Counts not reconciled: 2254 passes with 0 failures are recorded against 2491 R cases, so 237 R cases are not accounted for. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>escalc (about 40 of 90 measures, plus slab, subset, flip, append)</dd>
<dt>R reference cases</dt><dd>2491</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 2254 pass (escalc suite: 2254 / 0 fail) (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>RTET agrees to 2e-9 on the same arm64 machine only.</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 2254 passes with 0 failures are recorded against 2491 R cases, so 237 R cases are not accounted for. These numbers are not a match count.</strong></p>
<p class="note">The reports list 2491 R cases and 2254 passes and do not itemise the difference.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>escalc</code>)</th><th>Julia (<code>escalc</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>escalc (about 40 of 90 measures, plus slab, subset, flip, append)</td><td>escalc: effect sizes and sampling variances</td></tr>
<tr><th>R reference cases</th><td>2491</td><td>2491 (R reference cases, the coverage record)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): 2254 pass (escalc suite: 2254 / 0 fail) (re-run when the comparison was recorded)</td><td>2253 pass, 0 fail (own re-run, the project notes).</td></tr>
<tr><th>Unmatched, measured gap</th><td>RTET agrees to 2e-9 on the same arm64 machine only.</td><td>RTET agrees to 2e-9 on the same arm64 machine only. R on arm64 uses fused multiply-adds; the tetrachoric and conv_2x2 implementations mirror them and match R on arm64 only (the project notes). conv.fivenum is listed separately.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 2491 on both. matched count DIFFERS: Python 2254, Julia 2253. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (overall summary): | escalc (about 40 of 90 measures, plus slab, subset, flip, append) | 2491 | 2254 pass (re-run) | 2253 pass (re-run) | RTET agrees to 2e-9 on the same arm64 machine only |

The project notes (overall summary): | escalc | 2254 / 0 | 2253 / 0 |</pre>
```
