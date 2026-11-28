```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_glmm`

## Signature

```text
def rma_glmm(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None, xi=None, mi=None, ti=None, ni=None, mods=None, measure=None, data=None, slab=None, subset=None, add=0.5, to='only0', drop00=True, intercept=True, model=None, method='ML', coding=0.5, cor=False, test='z', level=95, btt=None, nAGQ=7, verbose=False, digits=None, control=None, na_action='na.omit', **kwargs)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: rma.glmm(). Returns an <code>RmaGlmm</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>rma.glmm</code>.</p>
<p>Reference topic: <code>rma.glmm</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/rma.glmm.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Only 136 of the 334 scored cases (41%) are within 1e-4 of R; the other 198 are recorded gaps, some very large (see the gap line below). Do not read this as a general match with R. Why the label is not plain Measured: the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma_glmm fits</dd>
<dt>R reference cases</dt><dd>334 scored (336 listed; 2 of the 336 not run in the rma.glmm and utilities comparison record)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>136 of the 334 scored cases within 1e-4 (suite's own report). The other 198 are above 1e-4: they are recorded as measured gaps and guarded by a known-gaps file, not as matches. (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R&#x27;s value); UM.RS se relative gap up to 0.10 (10%). The 336 cases are those listed; 334 were scored. These are Python-only gaps (the project notes (overall summary)).</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison); project notes (rma.glmm and utilities comparison record)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>methods of rma_glmm</dd>
<dt>R reference cases</dt><dd>677</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>677 within 1e-4 (suite's own report) (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>none</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#glmm_fit">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>rma_glmm</code>)</th><th>Julia (<code>rma_glmm</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>rma_glmm fits</td><td>rma.glmm fits</td></tr>
<tr><th>R reference cases</th><td>334 scored (336 listed; 2 of the 336 not run in the rma.glmm and utilities comparison record)</td><td>336 of 339</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>136 of the 334 scored cases within 1e-4 (suite's own report). The other 198 are above 1e-4: they are recorded as measured gaps and guarded by a known-gaps file, not as matches. (recorded test report only)</td><td>241 match, 35 unmatched, 49 R errors reproduced with R&#x27;s exact message (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R&#x27;s value); UM.RS se relative gap up to 0.10 (10%). The 336 cases are those listed; 334 were scored. These are Python-only gaps (the project notes (overall summary)).</td><td>UM.RS se 0.4 to 3.7% (exact Hessian vs lme4 finite differences), one cor case 21%; CM.EL optimizer sweeps; 3 non-converged CM.EL cases; RR, RD, PR and PLN are not implemented.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: Python 334 scored (336 listed), Julia 336 of 339 listed. matched count DIFFERS: Python 136, Julia 241. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (overall summary): | rma_glmm fits | 336 / 339 | 136 within 1e-4 (suite's own report) | 241 match, 35 unmatched, 49 R errors reproduced with R&#x27;s exact message (re-run) | UM.RS se 0.4 to 3.7% (exact Hessian vs lme4 finite differences); CM.EL optimizer sweeps; Julia 3 non-converged CM.EL cases; RR, RD, PR, PLN not implemented |

The project notes (rma.glmm and utilities comparison record): | rma.glmm total | 336 | 136 | 198 | 0 (2 not run) |

The project notes (overall summary): - Python rma_glmm: glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval 35 (relative).

The project notes (overall summary): - Python rma_glmm UM.RS: se up to 0.10 relative.</pre>
```
