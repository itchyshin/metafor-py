```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_matrix`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;list.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_matrix(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L559-L568">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html"><code>methods.list.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.matrix.list.rma(); any other matrix (for example a &#x27;vcovmat&#x27;) is returned unchanged, as base R&#x27;s
as.matrix.default does.</pre></details><h4 class="py-notes-h">Details</h4><p>In Python, the methods are plain functions that take a <code>ListRma</code> object as their first argument. The object can also be indexed by element name (<code>sav[&quot;z&quot;]</code> or <code>sav.z</code>) and the elements before <code>slab</code> form the columns of the table.</p><p><code>as_data_frame_list_rma</code> returns the columns as an <code>RFrame</code> with the study labels as row names (elements <code>cr.lb</code> and <code>cr.ub</code> are dropped, as is <code>se</code> when the values were transformed); <code>as_matrix_list_rma</code> returns them as a matrix with the study labels as row names. <code>subset_list_rma</code>, <code>head_list_rma</code> and <code>tail_list_rma</code> return a new <code>ListRma</code>, or <code>None</code> when the selection is empty or outside the object.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li><li><a href="rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul><h4 class="py-notes-h">Description: the Python version</h4><ul><li>Methods for objects of class <code>&quot;list.rma&quot;</code> (<code>ListRma</code> in Python).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>Python evaluates arguments before the call, so the same effect is obtained by passing a function, e.g. <code>subset_list_rma(sav, lambda s: np.abs(s[&quot;z&quot;]) &gt; 1.96)</code>.</li></ul><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: log odds ratios for dat.viechtbauer2021, a mixed-effects meta-regression on dose, the studentized residuals, and the rows with $|z| &gt; 1.96$ selected with a boolean mask.</p></div>
```

## Description

```{raw} html
<p>Methods for objects of class <code>&quot;list.rma&quot;</code>.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'list.rma'
as_data_frame_list_rma(x)
# S3 method for class 'list.rma'
as_matrix_list_rma(x)
# S3 method for class 'list.rma'
subset_list_rma(x, i=None)
# S3 method for class 'list.rma'
head_list_rma(x, n=6)
# S3 method for class 'list.rma'
tail_list_rma(x, n=6)
# S3 method for class 'list.rma'
set_list_rma(x, name, value)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class <code>&quot;list.rma&quot;</code>.<br><span class="small">Python: A <code>ListRma</code> object, as returned for example by <code>rstudent</code>, <code>rstandard</code>, <code>influence</code> or <code>predict</code>.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of as_matrix</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: These functions take no further arguments.</span></td></tr><tr data-args="" data-r=""><td><code>i</code><br><em>not an argument of as_matrix</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> The rows to select (for the <code>[</code> method).<br><span class="small">Python: taken by <a href="subset_list_rma.html"><code>subset_list_rma</code></a> (<code>i</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>name</code><br><em>not an argument of as_matrix</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> The name of the element to replace or add (for the <code>$&lt;-</code> method).<br><span class="small">Python: taken by <a href="set_list_rma.html"><code>set_list_rma</code></a> (<code>name</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>value</code><br><em>not an argument of as_matrix</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> The new values of the element (for the <code>$&lt;-</code> method).<br><span class="small">Python: taken by <a href="set_list_rma.html"><code>set_list_rma</code></a> (<code>value</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>n</code><br><em>not an argument of as_matrix</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> The number of rows to return (for the <code>head</code> and <code>tail</code> methods); a negative value returns all but the last (or first) $|n|$ rows.<br><span class="small">Python: taken by <a href="head_list_rma.html"><code>head_list_rma</code></a> (<code>n</code>, default <code>6</code>), <a href="tail_list_rma.html"><code>tail_list_rma</code></a> (<code>n</code>, default <code>6</code>), <a href="head.html"><code>head</code></a> (<code>n</code>, default <code>6</code>), <a href="tail.html"><code>tail</code></a> (<code>n</code>, default <code>6</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Note

```{raw} html
<p>For the <code>[</code> method, any variables specified as part of the <code>i</code> argument will be searched for within object <code>x</code> first (see &#x27;Examples&#x27;).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.list.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rstudent
from metafor import subset_list_rma

### copy data into 'dat' and examine data
dat = load_dataset("dat.viechtbauer2021")
### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="xTi", n1i="nTi", ci="xCi", n2i="nCi", add=1/2, to="all", data=dat)
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ dose", data=dat)

### get studentized residuals
sav = rstudent(res)
print(sav)
### studies with studentized residuals larger than +-1.96

sel = np.abs(np.asarray(sav["z"], dtype=float)) > 1.96
print(subset_list_rma(sav, sel))
### 'z' is searched for within the object itself in R; the package has no such evaluation, same call again
### variables specified are automatically searched for within the object itself
print(subset_list_rma(sav, sel))
### note: this behavior is specific to 'rma.list' objects; this doesn't work for regular data frames
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (32 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">     resid     se       z 
1   0.5344 0.4849  1.1021 
2  -0.3653 0.5163 -0.7076 
3  -0.0468 0.4815 -0.0972 
4  -0.3142 0.4177 -0.7522 
5   0.1743 0.4262  0.4089 
6  -0.9963 0.3195 -3.1187 
7   0.0250 0.3723  0.0672 
8   0.9197 0.7572  1.2147 
9   0.7779 0.3678  2.1149 
10  0.3078 0.4548  0.6768 
11 -0.2261 0.3995 -0.5661 
12 -0.2763 0.4113 -0.6718 
13 -0.6072 0.4468 -1.3590 
14  0.9350 0.7213  1.2964 
15  0.2894 0.4754  0.6087 
16 -0.1011 0.5738 -0.1762 
17  0.2310 0.6001  0.3849 
18  0.0103 0.4944  0.0207 
19  0.3425 0.3941  0.8690 
20 -0.3079 0.4618 -0.6667 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(subset_list_rma(sav, sel))</code></p><pre class="out">    resid     se       z 
6 -0.9963 0.3195 -3.1187 
9  0.7779 0.3678  2.1149 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(subset_list_rma(sav, sel))</code></p><pre class="out">    resid     se       z 
6 -0.9963 0.3195 -3.1187 
9  0.7779 0.3678  2.1149 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>as.matrix.list.rma</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 0 of the 6 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<dl class="ev">
<dt>Group</dt><dd>R functions: as.matrix.list.rma (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>256</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>256 of the 256 compared R cases matched, 0 did not; 0 of the 256 are R errors; first comparison 239 of 256 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3623 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/as); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/as); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/as))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3623 of 3742 (119 did not): 13 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 119 that still differ are 6 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 3626 of 4426 cases (3623 before). Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 239 of 256; the previous rerun matched 252 of 256; the rerun of 15 December matched 253 of 256; the rerun of 17 December matched 256 of 256; the post-fix rerun matched 256 of 256. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The earlier comparison of this name on typed inputs (5 December) gave 6 of 6; this redo is wider and is listed apart. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 90 cases changed to matched and none to not matched; the comparison as a whole now matches 3716 of its 3742 compared cases (3626 of 3742 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 3716 of its 3742 compared cases (3716 of 3742 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>as_matrix on a vcovmat matrix (R: base as.matrix, which returns it unchanged)</dd>
<dt>R reference cases</dt><dd>19</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>19 of the 19 compared R cases matched, 0 did not; 0 of the 19 are R errors; first comparison 0 of 19 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3623 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/as); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/as); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/as))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3623 of 3742 (119 did not): 13 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 119 that still differ are 6 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 3626 of 4426 cases (3623 before). Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 0 of 19; the previous rerun matched 17 of 19; the rerun of 15 December matched 19 of 19; the rerun of 17 December matched 19 of 19; the post-fix rerun matched 19 of 19. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The earlier comparison of this name on typed inputs (5 December) gave 6 of 6; this redo is wider and is listed apart. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 90 cases changed to matched and none to not matched; the comparison as a whole now matches 3716 of its 3742 compared cases (3626 of 3742 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 3716 of its 3742 compared cases (3716 of 3742 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (asdfse_as_matrix) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_matrix_list_rma">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_matrix(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html"><code>methods.list.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.list.rma.html"><code>methods.list.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.matrix.list.rma</code>.</p>
<p>R help page: <a href="topics/methods.list.rma.html"><code>methods.list.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
