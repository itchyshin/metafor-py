```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `print_matreg`

```{raw} html
<p class="rd-title sig-summary">Print and Summary Methods for &#x27;matreg&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.print_matreg(</span><span class="sig-l">    x, digits=None, signif_stars=True, signif_legend=None, file=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_matreg_methods.py#L169-L174">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html"><code>print.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section.</p><h4 class="py-notes-h">Value: the Python result</h4><p>print_matreg writes the text and returns None; summary_matreg returns a SummaryMatreg object (the fit with the digits stored) that prints with the additional statistics; the format_* functions return the text as a string.</p></div>
```

## Description

```{raw} html
<p>Functions to print the results of matreg and of its summary (R classes &quot;matreg&quot; and &quot;summary.matreg&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'matreg'
print_matreg(x, digits=None, signif_stars=True, signif_legend=None, file=None)
# S3 method for class 'matreg'
summary_matreg(object, digits=None)
# S3 method for class 'summary.matreg'
print_matreg(x, digits=None, signif_stars=True, signif_legend=None, file=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A matreg fit or its summary (for print).</td></tr><tr data-args="" data-r="object"><td><em>not an argument of print_matreg</em></td><td><code>object</code></td><td><code>n/a</code></td><td>A matreg fit (for summary).<br><span class="small">Python: taken by <a href="summary_matreg.html"><code>summary_matreg</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer: number of decimal places to which the printed results are rounded. If unspecified, the value stored in the object is used.</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>Logical: whether p-values should be encoded visually with &#x27;significance stars&#x27;.<br><span class="small">Python: R defaults to the show.signif.stars option (TRUE unless changed); Python has no such global option, so the default is True.</span></td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>Logical: whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value of signif_stars.<br><span class="small">Python: None means: same as signif_stars.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> File-like object to write to (default: standard output).</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output is a table with the estimated coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds. When using summary_matreg, the output includes additional statistics, including $R^2$ and the omnibus test of the model coefficients (either an F- or a chi-square test).</p>
```

## Value

```{raw} html
<p>The function does not return an object.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li></ul>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>print.matreg (printed text)</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 1 of the 22 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_print_matreg">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.print_matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html"><code>print.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/matreg_print.html"><code>matreg_print</code></a></li><li>Julia: <a href="http://127.0.0.1:8766/reference/MatregSummary-class.html"><code>MatregSummary-class</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.matreg.html"><code>print.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.matreg</code>, <code>print.summary.matreg</code>.</p>
<p>R help page: <a href="topics/print.matreg.html"><code>print.matreg</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.matreg</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
