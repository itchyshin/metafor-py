```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `reporter`

## Signature

```text
def reporter(x, dir=None, filename=None, format='html_document', open=False, digits=None, forest=None, funnel=None, footnotes=False, verbose=False, object_name=None, call=None)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: reporter(x, ...). Runs R&#x27;s argument checks, writes the .rmd file and returns its path. The rendering to html/pdf/docx (rmarkdown + pandoc), the copying of references.bib/apa.csl, the .rdata file and <code>open</code> are not implemented. <code>object_name</code> replaces R&#x27;s deparse(substitute(x)); <code>call</code> replaces capture.output(x$call).</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>reporter</code>, <code>reporter.rma.uni</code>.</p>
<p>Reference topic: <code>reporter</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/reporter.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Measured with gaps.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: no tolerance is recorded; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>reporter (R Markdown text and error messages)</dd>
<dt>R reference cases</dt><dd>11 (Rmd text, line by line); 13 (error messages)</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of 11 and 13 of 13 (recorded test report only)</dd>
<dt>Unmatched, measured gap</dt><dd>reporter to PDF needs pdflatex and is not verified.</dd>
<dt>Source</dt><dd><code>project notes (rma.glmm and utilities comparison record); project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reporter">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<table class="ref"><thead><tr><th></th><th>Python (<code>reporter</code>)</th><th>Julia (<code>reporter</code>)</th></tr></thead><tbody>
<tr><th>Status</th><td>Measured with gaps</td><td>Julia site wording: Measured against R (group result)</td></tr>
<tr><th>Group</th><td>reporter (R Markdown text and error messages)</td><td>Utilities: getmfopt, setmfopt, reporter, emmprep</td></tr>
<tr><th>R reference cases</th><td>11 (Rmd text, line by line); 13 (error messages)</td><td>257</td></tr>
<tr><th>Matched by <code>metafor</code> for Python</th><td>11 of 11 and 13 of 13 (recorded test report only)</td><td>46 match, 3 last-digit differences, 28 errors reproduced, 11 checks, 40 not implemented, 129 others counted under the effect-size suite and the univariate-model suite (re-run).</td></tr>
<tr><th>Unmatched, measured gap</th><td>reporter to PDF needs pdflatex and is not verified.</td><td>reporter to PDF needs pdflatex. emmprep: 34 cases not implemented in Julia.</td></tr>
</tbody></table>
<p class="notice"><strong>Numbers: DIFFER.</strong> R reference case count DIFFERS: Python 11, Julia 257. matched count DIFFERS: Python 11, Julia 46. DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.</p>
<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">the project notes (rma.glmm and utilities comparison record): | reporter Rmd text (line by line) | 11 | 11 | 0 | 0 |

The project notes (rma.glmm and utilities comparison record): | reporter error messages | 13 | 13 | 0 | 0 |

The project notes (overall summary): | utilities (getmfopt, setmfopt, reporter, emmprep, read_metadat) | 257 | 7 pass, 0 fail (re-run); 24 reporter, 27 emmprep (suite's own report) | 46 match, 3 last digit, 28 errors, 11 checks, 40 not implemented, 129 other counted under the effect-size suite and the univariate-model suite (re-run) | reporter to PDF needs pdflatex, emmprep 34 not implemented in Julia, 8 in Python |</pre>
```
