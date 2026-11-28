```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `emmprep`

## Signature

```text
def emmprep(x, verbose=False, file=None, **ddd)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: emmprep(x, verbose=FALSE, ...) (<code>data</code>, <code>df</code>, <code>sigma</code>, <code>tran</code> may be given via ...).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>emmprep</code>.</p>
<p>Reference topic: <code>emmprep</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/emmprep.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the total number of R cases is not stated; the record lists gaps (see the gap line). Counts not reconciled: 27 cases within 1e-4 and 8 not implemented are recorded, but the total number of cases is not stated. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>emmprep</dd>
<dt>R reference cases</dt><dd>27 listed (the report does not say whether the 8 not implemented are among them, so the total number of cases is not stated)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 27 within 1e-4; 8 not implemented (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>emmprep joint tests and contrasts not covered (the project notes (overall summary)).</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 27 cases within 1e-4 and 8 not implemented are recorded, but the total number of cases is not stated. These numbers are not a match count.</strong></p>
<p class="note">The report gives 27 cases within 1e-4 and 8 not implemented; the Julia report counts 257 cases for the whole utilities group, so the two case counts cannot be compared.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#emm">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>emmprep</code>)</th><th>Julia (<code>emmprep, emmprep_args</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Recorded as matching R (details below)</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>emmprep</td><td>Utilities: getmfopt, setmfopt, reporter, emmprep</td></tr>
<tr><th>R reference cases</th><td>27 listed (the report does not say whether the 8 not implemented are among them, so the total number of cases is not stated)</td><td>257</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>Recorded in the report (not a match count): 27 within 1e-4; 8 not implemented (recorded test report only)</td><td>46 match, 3 last-digit differences, 28 errors reproduced, 11 checks, 40 not implemented, 129 others counted under the effect-size suite and the univariate-model suite (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>emmprep joint tests and contrasts not covered (the project notes (overall summary)).</td><td>reporter to PDF needs pdflatex. emmprep: 34 cases not implemented in Julia.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count DIFFERS: Python 27, Julia 257. matched count DIFFERS: Python 27, Julia 46. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (rma.glmm and utilities comparison record): | emmprep | 27 | 27 | 0 | 0 (8 not implemented) |

The project notes (overall summary): | utilities (getmfopt, setmfopt, reporter, emmprep, read_metadat) | 257 | 7 pass, 0 fail (re-run); 24 reporter, 27 emmprep (suite's own report) | 46 match, 3 last digit, 28 errors, 11 checks, 40 not implemented, 129 other counted under the effect-size suite and the univariate-model suite (re-run) | reporter to PDF needs pdflatex, emmprep 34 not implemented in Julia, 8 in Python |</pre>
```
