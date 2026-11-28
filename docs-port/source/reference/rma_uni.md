```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `rma_uni`

```{raw} html
<div class="note"><p><strong>In plain words.</strong> <code>rma_uni</code> fits a random-effects (or fixed-effect) meta-analysis, or a meta-regression when you give it moderators. You give it effect sizes (<code>yi</code>) and their sampling variances (<code>vi</code>); it returns the pooled effect, its confidence interval and the between-study variance tau^2. Arguments have the same names as in R, with dots changed to underscores (R's <code>var.names</code> is <code>var_names</code> here). Worked examples: <a href="../examples/rma-reml-confint-predict-bcg.html">random-effects model</a> and <a href="../examples/rma-moderators-bcg.html">meta-regression</a>.</p><p>The arguments most people use:</p><table class="ref"><thead><tr><th>Argument</th><th>What it is</th></tr></thead><tbody><tr><td><code>yi</code></td><td>the effect size of each study</td></tr><tr><td><code>vi</code></td><td>the sampling variance of each effect size (or give <code>sei</code>, the standard errors)</td></tr><tr><td><code>method</code></td><td>how the between-study variance is estimated (default <code>"REML"</code>)</td></tr><tr><td><code>mods</code></td><td>moderator columns, for a meta-regression</td></tr><tr><td><code>data</code></td><td>a table holding the columns above, if you pass names</td></tr><tr><td><code>test</code></td><td><code>"z"</code> (default) or <code>"t"</code> for the tests and intervals of the coefficients</td></tr></tbody></table><p>The remaining arguments are advanced options; see the R help.</p></div>
```

## Signature

```text
def rma_uni(yi=None, vi=None, sei=None, weights=None, mods=None, scale=None, measure='GEN', data=None, slab=None, subset=None, add=0.5, to='only0', drop00=False, intercept=True, method='REML', weighted=True, test='z', level=95, btt=None, att=None, tau2=None, verbose=False, digits=None, control=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: rma() / rma.uni(). See the module docstring for conventions.</p><p>Extra keyword arguments (R&#x27;s <code>...</code>): knha, dfs, i2def, r2def, skipr2, outlist, link, optbeta, alpha, beta, randhet, skiphes, vtype, plus the escalc data arguments (ai, bi, ci, di, n1i, n2i, x1i, ... ) used when <code>yi</code> is not given.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>rma.uni</code>.</p>
<p>Reference topic: <code>rma.uni</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/rma.uni.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-fitting">Model Fitting</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>rma.uni and rma.ls</dd>
<dt>R reference cases</dt><dd>409</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>401 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta, randhet not implemented.</dd>
<dt>Source</dt><dd><code>project notes (univariate-model comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>print and summary texts</dd>
<dt>R reference cases</dt><dd>520</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>482 (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>Python 38 not matched (mostly ls and confint ls texts).</dd>
<dt>Source</dt><dd><code>project notes (univariate-model comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">Not covered (the project notes (overall summary)): print and summary text for rma.mv, matreg, robust, selmodel, trimfill.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#uni">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>rma_uni</code>)</th><th>Julia (<code>rma_uni</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>rma.uni and rma.ls</td><td>rma.uni and rma.ls</td></tr>
<tr><th>R reference cases</th><td>409</td><td>409</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>401 (re-run when the comparison was recorded)</td><td>403 matched (own re-run: 403 pass, 6 fail).</td></tr>
<tr><th>Unmatched, measured gap</th><td>ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta, randhet not implemented.</td><td>ls-norm flat likelihood: alpha2 -37.2 vs R -24.2 (relative 0.54), because R&#x27;s nlminb stops on a flat likelihood. measure=GEN (R reads a yi attribute JSON cannot carry). rma.ls link=identity, optbeta and randhet are not implemented. GENQM needs CompQuadForm farebrother, which is not implemented.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count: 409 on both. matched count DIFFERS: Python 401, Julia 403. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (univariate-model comparison record): | rma.uni, rma.ls | 409 | 401 | 403 | ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta, randhet not implemented |

The project notes (overall summary): | rma.uni, rma.ls | 409 | 401 (re-run) | 403 (re-run) | ls norm alpha2 -37.2 vs R -24.2 (rel 0.54); GENQM needs CompQuadForm farebrother; identity link, optbeta, randhet not implemented |</pre>
```
