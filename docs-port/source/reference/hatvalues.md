```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `hatvalues`

## Signature

```text
def hatvalues(x, type='diagonal', na_action='na.omit')
```

## Documentation

```{raw} html
<div class="docstring"><p>R: hatvalues.rma.uni / hatvalues.rma.mv.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>hatvalues.rma.mv</code>, <code>hatvalues.rma.uni</code>.</p>
<p>Reference topic: <code>influence.rma.mv</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/influence.rma.mv.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line). Counts not reconciled: the reports give 689 and 692 passes for the same group, against 446 R cases. These numbers are not a match count. For this name the record has a limit, stated in the caution below.</p></div>
<dl class="ev">
<dt>Group</dt><dd>influence family (rma.uni, mh, peto, mv): hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul</dd>
<dt>R reference cases</dt><dd>446 (group total)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): recorded as &#x27;all&#x27; (diagnostics record). The project notes (overall summary): &#x27;all (689 pass, 3 digits failures in the re-run)&#x27;. The diagnostics suite re-run: 692 / 0. These pass counts are larger than the 446 R cases and are not reconciled with them; &#x27;all&#x27; also sits beside the listed gaps, so read it as &#x27;recorded as matching&#x27;, not as a verified match. (re-run when the comparison was recorded and by the diagnostics suite (the two reports differ slightly: 689 pass / 3 fail vs 692 / 0))</dd>
<dt>Unmatched, measured gap</dt><dd>rma.mv reestimate=TRUE needs rtol 1e-4 (gap 2.7e-5). cumul ci.ub about 1.7e-9 with the badly conditioned year moderator (the diagnostics suite follow-up, not reproduced since). The diagnostics suite gaps on the univariate-model suite&#x27;s reference: influence ids for a subset fit (got 1,2,3 want 1,3,4) and no print method for leave1out results (that last item is older than the leave1out Example page, which prints the main table with print() and reproduces R&#x27;s printed text; the group has no recorded tolerance, and the worked example&#x27;s largest difference, 4.26e-13, is for that one example only).</dd>
<dt>Source</dt><dd><code>project notes (diagnostics comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: the reports give 689 and 692 passes for the same group, against 446 R cases. These numbers are not a match count.</strong></p>
<p class="note">Python now exposes the diagnostics suite&#x27;s influence generics at top level (the project notes (univariate-model comparison record) follow-up, 2026-11-27). The group label includes rma.mv, but the project&#x27;s records disagree about rma.mv hatvalues and ranef (one report 689 pass / 3 fail, a later re-run 692 / 0), so a match with R for the rma.mv part is not established. No tolerance is recorded for cumul alone and the group has no cumul-only case count; its earlier ci.ub gap of about 1.7e-9 is above the 1e-10 default.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#influence">this group on the Verification page</a>.</p>
```

```{raw} html
<div class="notice"><p><strong>Caution.</strong> For rma.mv the project&#x27;s records disagree (the multivariate-model record lists rma.mv hatvalues as not done; the diagnostics reports give 689 pass / 3 fail and a later re-run 692 / 0), so a match with R for rma.mv hatvalues is not established.</p></div>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>hatvalues</code>)</th><th>Julia (<code>hatvalues</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Group member, not itemised</td></tr>
<tr><th>Group</th><td>influence family (rma.uni, mh, peto, mv): hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul</td><td>Result methods: predict, confint, anova, coef, vcov, residuals, influence, blup, ranef, fitstats, weights</td></tr>
<tr><th>R reference cases</th><td>446 (group total)</td><td>1295</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): recorded as &#x27;all&#x27; (diagnostics record). The project notes (overall summary): &#x27;all (689 pass, 3 digits failures in the re-run)&#x27;. The diagnostics suite re-run: 692 / 0. These pass counts are larger than the 446 R cases and are not reconciled with them; &#x27;all&#x27; also sits beside the listed gaps, so read it as &#x27;recorded as matching&#x27;, not as a verified match. (re-run when the comparison was recorded and by the diagnostics suite (the two reports differ slightly: 689 pass / 3 fail vs 692 / 0))</td><td>1291 matched (recorded test report; the univariate-model suite reports its re-run, it could not be itemised the Julia suite, which prints aggregate failures).</td></tr>
<tr><th>Unmatched, measured gap</th><td>rma.mv reestimate=TRUE needs rtol 1e-4 (gap 2.7e-5). cumul ci.ub about 1.7e-9 with the badly conditioned year moderator (the diagnostics suite follow-up, not reproduced since). The diagnostics suite gaps on the univariate-model suite&#x27;s reference: influence ids for a subset fit (got 1,2,3 want 1,3,4) and no print method for leave1out results (that last item is older than the leave1out Example page, which prints the main table with print() and reproduces R&#x27;s printed text; the group has no recorded tolerance, and the worked example&#x27;s largest difference, 4.26e-13, is for that one example only).</td><td>confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper bound 2.3535 vs 2.3114, relative 1.8e-2).</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count DIFFERS: Python 446, Julia 1295. Julia lists this name as a group member without itemising it, so no matched count is compared. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (diagnostics comparison record): | influence family rma.uni (hatvalues, weights, rstandard, rstudent, influence, cooks, dfbetas, leave1out, cumul) | 446 total for the group | all | all | none |

The project notes (overall summary): | influence family (rma.uni, mh, peto, mv) | 446 | all (689 pass, 3 digits failures in the re-run) | 446 (re-run) | mv reestimate needs rtol 1e-4 (gap 2.7e-5) |</pre>
```
