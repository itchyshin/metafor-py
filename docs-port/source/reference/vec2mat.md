```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vec2mat`

```{raw} html
<p class="rd-title sig-summary">Convert a Vector into a Square Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vec2mat(x, diag=False, corr=None, dimnames=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L255-L285">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html"><code>vec2mat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Fill a symmetric matrix from the lower triangle given column by column (R: vec2mat()).

``diag=True``: ``x`` includes the diagonal. ``corr`` (default ``not diag``) sets the diagonal to 1.
Returns an ``RArray`` (with ``dimnames`` as row and column names when given).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (an <code>RArray</code>, which carries the row and column names given via <code>dimnames</code>).</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: <code>1:6</code> with <code>corr=False</code>, <code>0.2</code> to <code>0.7</code> with <code>corr=True</code>, <code>1:10</code> with <code>diag=True</code>, and <code>1:6</code> with dimension names A to D.</p></div>
```

## Description

```{raw} html
<p>Function to convert a vector into a square matrix by filling up the lower triangular part of the matrix.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

vec2mat(x, diag=False, corr=None, dimnames=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a vector of the correct length.<br><span class="small">Python: A list or numpy array; None values become NaN.</span></td></tr><tr data-args="diag" data-r="diag"><td><code>diag</code></td><td><code>diag</code></td><td><code>False</code></td><td>logical to specify whether the vector also contains the diagonal values of the lower triangular part of the matrix (the default is <code>False</code>).</td></tr><tr data-args="corr" data-r="corr"><td><code>corr</code></td><td><code>corr</code></td><td><code>None</code></td><td>logical to specify whether the diagonal of the matrix should be replaced with 1&#x27;s (the default is to do this when <code>diag=False</code>).</td></tr><tr data-args="dimnames" data-r="dimnames"><td><code>dimnames</code></td><td><code>dimnames</code></td><td><code>None</code></td><td>optional vector of the correct length with the dimension names of the matrix.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The values in <code>x</code> are filled into the lower triangular part of a square matrix with the appropriate dimensions (which are determined based on the length of <code>x</code>). If <code>diag=True</code>, then <code>x</code> is assumed to also contain the diagonal values of the lower triangular part of the matrix. If <code>corr=True</code>, then the diagonal of the matrix is replaced with 1&#x27;s. The values are filled column by column, as in R, and the upper triangle mirrors the lower one.</p>
```

## Value

```{raw} html
<p>A matrix.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/vec2mat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import vec2mat

print(vec2mat(np.arange(1, 7), corr=False))
print(vec2mat(np.arange(0.2, 0.7001, 0.1), corr=True))
print(vec2mat(np.arange(1, 11), diag=True))
print(vec2mat(np.arange(1, 7), corr=False, dimnames=["A", "B", "C", "D"]))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (16 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 7), corr=False))</code></p><pre class="out">[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(0.2, 0.7001, 0.1), corr=True))</code></p><pre class="out">[[1.  0.2 0.3 0.4]
 [0.2 1.  0.5 0.6]
 [0.3 0.5 1.  0.7]
 [0.4 0.6 0.7 1. ]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 11), diag=True))</code></p><pre class="out">[[ 1.  2.  3.  4.]
 [ 2.  5.  6.  7.]
 [ 3.  6.  8.  9.]
 [ 4.  7.  9. 10.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(vec2mat(np.arange(1, 7), corr=False, dimnames=[&quot;A&quot;, &quot;B&quot;, &quot;C&quot;, &quot;D&quot;]))</code></p><pre class="out">[[nan  1.  2.  3.]
 [ 1. nan  4.  5.]
 [ 2.  4. nan  6.]
 [ 3.  5.  6. nan]]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>bldiag, blsplit, vec2mat</dd>
<dt>R reference cases</dt><dd>36</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>36 of the 36 R cases matched, 0 did not; 10 of the 36 are R errors, which Python also raised with the same text in 10 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/rp); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rp); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rp); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rp))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Second record for bldiag and blsplit, from the robust and profile suite; vec2mat is covered here only. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, and the default grid of profile() is set with R&#x27;s qnorm(0.995), bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 442 of its 450 compared cases (441 of 450 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (profile|ls/bcg-mods-scale/alpha=1, profile|ls/bcg-mods-scale/alpha=2, profile|ls/bcg-scale-ablat/alpha=2, profile|sel/bcg-beta/tau2=1, profile|sel/bcg-halfnorm/tau2=1, profile|sel/bcg-logistic/delta=1, profile|sel/hack-negexp/delta=1) and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (442 of 450 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (449 of 450 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>vec2mat (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>26</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>26 of the 26 compared R cases matched, 0 did not; 6 of the 26 are R errors, which Python also raised with the same text in 6; first comparison 26 of 26 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script; rerun on 9 December 2026 (1148 of 1238), after the repair of the jitter check of the comparison script, and rerun of the Python side only on 12 December 2026 (1149 of 1238); not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/profmat); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pf); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pf); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pf); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pf))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix reruns, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again the same day against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that differed in that rerun are classed in its record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and then differed only by a number that R itself does not reproduce, after the label problem was fixed. On 9 December 2026 the jitter check of the comparison script was repaired after the results were seen (not blind): the check in R now also perturbs the block that the nearest-positive-definite step works on, and only the result of that check was regenerated. In the rerun of the Python side that day, after further fixes to the package, 1148 of 1238 matched: 1 case changed to matched (matreg 1) and none to not matched; the record classes the 90 that differed as 33 differences of the package and 57 R numerical noise. On 12 December 2026, after further fixes to the package, the Python side alone was run again: 1149 of 1238 matched, 3 cases changed to matched (plot_profile 1, confint 2) and 2 to not matched (pls/bcg-scale-ablatc-ML/alpha=1/print, pls/bcg-scale-ablatc-ML/alpha=2); the record classes the 89 that differed as 38 differences of the package and 51 R numerical noise. After the fixes to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched (matreg 5, confint_matreg 2, summary_matreg 1, predict_matreg 2) and none to not matched, and 1159 of 1238 match (79 do not). The 79 that still differ are classed in the record as 35 differences of the package and 44 R numerical noise by the same rule. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 5 cases changed to matched and none to not matched; the comparison as a whole then matched 1164 of 1246 cases (1159 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 9, 12 and 13 December have not been independently verified): the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the 49 &#x27;R noise&#x27; cases of that rerun were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and those runs are tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 26 of 26; the rerun of 13 December matched 26 of 26; the rerun of 15 December matched 26 of 26; the rerun of 17 December matched 26 of 26; the post-fix rerun matched 26 of 26. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, the default grid of profile() is set with R&#x27;s qnorm(0.995), and the critical value of confint for selmodel uses R&#x27;s qnorm, both bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 1173 of its 1238 compared cases (1164 of 1238 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 61 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1173 of 1238 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1234 of 1238 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#reshape_blocks_rp">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vec2mat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html"><code>vec2mat</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/vec2mat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/vec2mat.html"><code>vec2mat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vec2mat.html"><code>vec2mat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vec2mat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vec2mat</code>.</p>
<p>R help page: <a href="topics/vec2mat.html"><code>vec2mat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
