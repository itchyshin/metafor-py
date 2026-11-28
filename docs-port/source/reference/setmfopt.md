```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `setmfopt`

## Signature

```text
def setmfopt(*unnamed, **newopts)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: setmfopt(...). Unnamed arguments are ignored (R: names(list(...)) has no entry for them).</p><p>A value of None removes the option (R: <code>mfopts[[opt]] &lt;- NULL</code>).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>setmfopt</code>.</p>
<p>Reference topic: <code>mfopt</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/mfopt.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>getmfopt / setmfopt and option effects</dd>
<dt>R reference cases</dt><dd>61 (getmfopt / setmfopt); 11 (option effects)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>58 of 61 pass, 3 not run; option effects 11 of 11 (recorded test report (recorded comparison); the project notes (overall summary) quotes &#x27;7 pass, 0 fail (re-run)&#x27; for the utilities suite)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#util_opt">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>setmfopt</code>)</th><th>Julia (<code>setmfopt</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>getmfopt / setmfopt and option effects</td><td>Utilities: getmfopt, setmfopt, reporter, emmprep</td></tr>
<tr><th>R reference cases</th><td>61 (getmfopt / setmfopt); 11 (option effects)</td><td>257</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>58 of 61 pass, 3 not run; option effects 11 of 11 (recorded test report (recorded comparison); the project notes (overall summary) quotes &#x27;7 pass, 0 fail (re-run)&#x27; for the utilities suite)</td><td>46 match, 3 last-digit differences, 28 errors reproduced, 11 checks, 40 not implemented, 129 others counted under the effect-size suite and the univariate-model suite (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>none among the cases run</td><td>reporter to PDF needs pdflatex. emmprep: 34 cases not implemented in Julia.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count DIFFERS: Python 61, Julia 257. matched count DIFFERS: Python 58, Julia 46. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (rma.glmm and utilities comparison record): | getmfopt / setmfopt | 61 | 58 | 0 | 0 (3 not run) |

The project notes (rma.glmm and utilities comparison record): | option effects | 11 | 11 | 0 | 0 |

The project notes (overall summary): | utilities (getmfopt, setmfopt, reporter, emmprep, read_metadat) | 257 | 7 pass, 0 fail (re-run); 24 reporter, 27 emmprep (suite's own report) | 46 match, 3 last digit, 28 errors, 11 checks, 40 not implemented, 129 other counted under the effect-size suite and the univariate-model suite (re-run) | reporter to PDF needs pdflatex, emmprep 34 not implemented in Julia, 8 in Python |</pre>
```
