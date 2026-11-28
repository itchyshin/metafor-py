```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `conv_wald`

## Signature

```text
def conv_wald(out=None, ci_lb=None, ci_ub=None, zval=None, pval=None, n=None, data=None, include=None, level=95, transf=False, check=True, var_names=None, append=True, replace='ifna', **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: <code>conv.wald(out, ci.lb, ci.ub, zval, pval, n, data, include, level, transf, check, ...)</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>conv.wald</code>.</p>
<p>Reference topic: <code>conv.wald</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/conv.wald.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line). Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>helpers, conv, fmt, transf</dd>
<dt>R reference cases</dt><dd>1120</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 1121 (helpers suite: 1121 / 0 fail) (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>conv.fivenum needs absent packages, not verified.</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count.</strong></p>
<p class="note">The group is reported as a whole; the reports do not give a per-function breakdown. The pass count (1121) is one above the R case count (1120) and the reports do not explain this.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#helpers">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>conv_wald</code>)</th><th>Julia (<code>conv_wald</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>helpers, conv, fmt, transf</td><td>transf, conv, fmt, replmiss, dfround</td></tr>
<tr><th>R reference cases</th><td>1120</td><td>1120 (R reference cases, the coverage record)</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): 1121 (helpers suite: 1121 / 0 fail) (re-run when the comparison was recorded)</td><td>&#x27;all&#x27; according to the recorded test report (the project notes (overall summary)). The project team re-ran only 2 aggregate checks and did not re-read the itemised table (the project notes).</td></tr>
<tr><th>Unmatched, measured gap</th><td>conv.fivenum needs absent packages, not verified.</td><td></td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: NOT COMPARABLE.</strong> R reference case count: 1120 on both. matched count: not comparable by number (Python 1121, Julia None); read both texts. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (overall summary): | helpers, conv, fmt, transf | 1120 | 1121 (re-run) | all (suite's own report) | conv.fivenum needs absent packages, not verified |

The project notes (overall summary): | helpers | 1121 / 0 | 2 aggregate checks (itemised table not re-read) |</pre>
```
