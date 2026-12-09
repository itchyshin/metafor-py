```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `format_vcovmat`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;vcovmat&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.format_vcovmat(x, digits=4, tol=None, zero=&quot;.&quot;, na=&quot;NA&quot;)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L277-L307">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html"><code>methods.vcovmat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.vcovmat() with separate row and column names (the text that print() writes).</pre></details><h4 class="py-notes-h">Return value</h4><p>format_vcovmat returns the printed text as a string; subset_vcovmat returns the selected part (a vcovmat matrix while the result is still a matrix).</p><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section for this topic.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, the print method is the function format_vcovmat, which returns the text; print it with print(format_vcovmat(V)).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>The R print method is based on the code from print.table with some minor tweaks.</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;vcovmat&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'vcovmat'
format_vcovmat(x, digits=4, tol=None, zero=".", na="NA")
# S3 method for class 'vcovmat'
subset_vcovmat(x, i=None, j=None, drop=True)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class &quot;vcovmat&quot;.<br><span class="small">Python: A matrix made with as_vcovmat (or returned by vcalc, rcalc or vcov_mat); a plain 2-D array also works.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>4</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded (the default is 4).</td></tr><tr data-args="tol" data-r="tol"><td><code>tol</code></td><td><code>tol</code></td><td><code>None</code></td><td>numeric value giving the tolerance for values that will be considered to be zeros.<br><span class="small">Python: None means 10 times the machine epsilon, as in R.</span></td></tr><tr data-args="zero" data-r="zero"><td><code>zero</code></td><td><code>zero</code></td><td><code>&quot;.&quot;</code></td><td>character string to represent zero values.</td></tr><tr data-args="na" data-r="na"><td><code>na</code></td><td><code>na</code></td><td><code>&quot;NA&quot;</code></td><td>character string to represent missing values.<br><span class="small">Python: Differs from R, whose default is &quot;&quot; (missing values printed as blanks); pass na=&quot;&quot; to get R&#x27;s output.</span></td></tr><tr data-args="" data-r="i"><td><em>not an argument of format_vcovmat</em></td><td><code>i</code></td><td><code>n/a</code></td><td>indices to select rows/columns.<br><span class="small">Python: 0-based integer positions, boolean masks, slices, or row/column names.</span><br><span class="small">Python: taken by <a href="subset_vcovmat.html"><code>subset_vcovmat</code></a> (<code>i</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="j"><td><em>not an argument of format_vcovmat</em></td><td><code>j</code></td><td><code>n/a</code></td><td>indices to select rows/columns.<br><span class="small">Python: 0-based integer positions, boolean masks, slices, or row/column names.</span><br><span class="small">Python: taken by <a href="subset_vcovmat.html"><code>subset_vcovmat</code></a> (<code>i</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of format_vcovmat</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Only the explicit arguments listed here are accepted.</span></td></tr><tr data-args="" data-r=""><td><code>drop</code><br><em>not an argument of format_vcovmat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> subset_vcovmat: as in R&#x27;s matrix subsetting, a single row or column gives a named vector and a single cell a number; drop=False keeps a matrix.<br><span class="small">Python: taken by <a href="subset_vcovmat.html"><code>subset_vcovmat</code></a> (<code>drop</code>, default <code>True</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>When printing a &quot;vcovmat&quot; object, values equal to zero are printed by default as a period. This makes it easier to see the structure of the variance-covariance matrix, which often has a block-diagonal structure. Values sufficiently close to zero are also treated as zero. This is controlled by the tol argument, which, if unspecified, is set by default to 10 times the machine epsilon.</p>
```

## Note

```{raw} html
<p>To turn a matrix x of class &quot;vcovmat&quot; into a regular matrix, use np.asarray(x).</p>
```

## Author

```{raw} html
<p>The <code>print</code> method is based on the code from <code>print.table</code> with some minor tweaks.</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="vcalc.html"><code>vcalc</code></a>: build a covariance matrix for dependent effect sizes</li><li><a href="rcalc.html"><code>rcalc</code></a>: covariance matrix of dependent correlation coefficients</li><li><a href="as_vcovmat.html"><code>as_vcovmat</code></a>: give a matrix the class of the covariance matrices that vcov returns</li><li><a href="vcov_mat.html"><code>vcov_mat</code></a>: covariance matrix of the coefficients, the observed outcomes, the fitted values or the residuals</li></ul>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;R functions: print.vcovmat (every model class and edge inputs)&quot;, matched: 118 of 132 recorded R cases and the record lists gaps (see the gap line); for the group &quot;print.vcovmat (printed text)&quot;, matched: 7 of 7 recorded R cases. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>R functions: print.vcovmat (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>132</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>118 of the 132 compared R cases matched, 14 did not; 12 of the 132 are R errors; first comparison 118 of 132 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3619 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>14 case(s) did not match. 10 case(s) (uk1_FE/vprint/obs/default, uk1_FE/vprint/fitted/default, uk1_FE/vprint/fitted/digits=2 and 7 more of the same kind): R fault: k = 1: R&#x27;s vcov(type obs/fitted) is a bare number, and `[` / print.vcovmat stop with an internal R error (argument of length 0); <code>metafor</code> for Python stops too, with another text; 2 case(s) (uk1_FE/vprint/obs/block12, uk1_DL/vprint/obs/block12): R fault: k = 1: R&#x27;s vcov(type obs/fitted) is a bare number, and `[` / print.vcovmat stop with an internal R error (incorrect number of dimensions); <code>metafor</code> for Python stops too, with another text; 2 case(s) (uk2_REML/vprint/obs/default, uk2_REML/vprint/obs/block12): implementation difference: print differs at a rounding tie: tau2 differs from R in the last bit (R 0.09995000000000001 prints 0.100, implementation 0.09994999999999999 prints 0.0999)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3619 of 3742 (123 did not): 9 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 123 that still differ are 10 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 118 of 132; the previous rerun matched 118 of 132; the post-fix rerun matched 118 of 132. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The earlier comparison of this name on typed inputs (5 December) gave 7 of 7; this redo is wider and is listed apart. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 7 December 2026 (not a released version). Post-fix rerun, not blind. </p>
<dl class="ev">
<dt>Group</dt><dd>print.vcovmat (printed text)</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>7 of the 7 R cases matched, 0 did not; 0 of the 7 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 546 of 549. So 546 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 6 cases of cooks_distance_mv are read again: 546 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#asdfse_format_vcovmat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.format_vcovmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html"><code>methods.vcovmat</code></a> (<a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/format_vcovmat.html"><code>format_vcovmat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.vcovmat.html"><code>methods.vcovmat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.vcovmat</code>.</p>
<p>R help page: <a href="topics/methods.vcovmat.html"><code>methods.vcovmat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
