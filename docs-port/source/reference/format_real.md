```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `format_real`

```{raw} html
<p class="rd-title sig-summary">R&#x27;s format() of a numeric vector (formatReal with R_print.digits = digits, scipen = 0): fixed notation with a common number of decimals unless scientific notation is narrower; common width.  As in R, None is NA and prints &quot;NA&quot;, and NaN prints &quot;NaN&quot; (owner ruling of 13 December 2026).  The package itself stores a missing value as NaN: its own printers pass ``nan_text=&quot;NA&quot;`` so that a missing value keeps printing &quot;NA&quot;.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.format_real(vals, digits=7, nan_text=&quot;NaN&quot;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L134-L170">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">R&#x27;s format() of a numeric vector (formatReal with R_print.digits = digits, scipen = 0): fixed notation
with a common number of decimals unless scientific notation is narrower; common width.  As in R, None is NA
and prints &quot;NA&quot;, and NaN prints &quot;NaN&quot; (owner ruling of 13 December 2026).  The package itself stores a missing
value as NaN: its own printers pass ``nan_text=&quot;NA&quot;`` so that a missing value keeps printing &quot;NA&quot;.</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="vals" data-r=""><td><code>vals</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="digits" data-r=""><td><code>digits</code></td><td><em>not in R</em></td><td><code>7</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="nan_text" data-r=""><td><code>nan_text</code></td><td><em>not in R</em></td><td><code>&quot;NaN&quot;</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>format(x, digits =) (compared with the base R function, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>67</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>67 of the 67 R cases matched, 0 did not; 0 of the 67 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-printers-selperm-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/ps); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/ps))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun, third: the first comparison gave 191 of 210 (printers); the package was then fixed (class-check texts, number formatting in format_real) and only the Python side was rerun, which gave 200 of 210, and again on 6 December 2026 and on 9 December 2026 with the same 200. On 9 December 2026 the comparison script was repaired after the results were seen (not blind): in the four format_real cases fmt/avogadro-d8, fmt/exp3-mixed, fmt/huge300, fmt/tiny300 the two sides had been given different input numbers, because R reads four typed constants a few ulps off, and the package is now given the numbers R used. Run again on 10 December 2026 on the package after further fixes, it gave 204 of 210: those 4 cases changed to matched and none changed from matched to not matched. Each rerun used the same stored R results and the same tolerances. The comparison is not blind to these results. Of the 204 matches in this comparison, 11 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the format_real cases hand the package the doubles R used, because R&#x27;s parser reads four typed constants a few ulps off, so the two sides had different inputs; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (fmt/nan, fmt/nan-mid, perm/LS, perm/LS-d2-nostars, perm/LS-legend-false, sel/FE) and none to not matched; the comparison as a whole now matches 210 of its 210 compared cases (204 of 210 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 210 of its 210 compared cases (210 of 210 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#printers_selperm_format_real_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.format_real(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
