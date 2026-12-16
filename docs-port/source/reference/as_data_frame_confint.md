```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_data_frame_confint`

```{raw} html
<p class="rd-title sig-summary">Methods for confint.rma Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_data_frame_confint(x, fixed=None, random=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L468-L486">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html"><code>methods.confint.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.data.frame.confint.rma(): the fixed and/or random tables stacked (rbind) into one matrix.</pre></details><h4 class="py-notes-h">Details</h4><p>The functions stack the tables of a confint() result into one table with columns estimate, ci.lb and ci.ub and one row per parameter (row names as in R).</p><h4 class="py-notes-h">Return value</h4><p>A table (2-D array with row and column names, comparable to an R data frame); None when no table is selected.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="confint.html"><code>confint</code></a>: confidence intervals for variance components and coefficients</li><li><a href="as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;confint.rma&quot; and &quot;list.confint.rma&quot; (the results of confint() on fitted models).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'confint.rma'
as_data_frame_confint(x, fixed=None, random=None)
# S3 method for class 'list.confint.rma'
as_data_frame_list_confint(x)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object returned by confint() for a fitted model (R class &quot;confint.rma&quot;) or a list of such objects, as returned by confint() for models with several variance components (R class &quot;list.confint.rma&quot;).</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr><tr data-args="fixed" data-r=""><td><code>fixed</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Include the table for the fixed effects (only for as_data_frame_confint).</td></tr><tr data-args="random" data-r=""><td><code>random</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> Include the table for the variance components (only for as_data_frame_confint).</td></tr></tbody></table>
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
<p class="small own-example">A short example that calls <code>as_data_frame_confint</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma, confint, as_data_frame_confint

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", data=dat)

# confidence intervals for tau^2, tau, I^2 and H^2, then the same numbers as a matrix
ci = confint(res)
print(ci)
print(as_data_frame_confint(ci))   # rows: tau^2, tau, I^2(%), H^2; columns: estimate, ci.lb, ci.ub
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (11 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(ci)</code></p><pre class="out">       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame_confint(ci))</code></p><pre class="out">[[ 0.31324333  0.11969531  1.11148626]
 [ 0.55968145  0.3459701   1.05427049]
 [92.22138607 81.91772272 97.67808961]
 [12.8557608   5.53027688 43.06798411]]</pre></details>
```

```{raw} html
<p class="small">The example of the help page <code>methods.confint.rma</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.confint.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rma_mv, vcalc, confint
from metafor import as_data_frame
from metafor import confint_rma_mv

### copy data into 'dat'
dat = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)
### fit random-effects model
res = rma("yi", "vi", data=dat)

### get 95% CI for tau^2, tau, I^2, and H^2
sav = confint(res)
print(sav)
### turn object into a regular data frame
print(as_data_frame(sav))

### multivariate model (Berkey et al. 1998)
### copy data into 'dat'
dat = load_dataset("dat.berkey1998")
### construct the block diagonal var-cov matrix of the estimates based on variables v1i and v2i
V = vcalc(vi=1, cluster="author", rvars=["v1i", "v2i"], data=dat)
### fit multivariate model
res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
### get 95% CI for variance components and correlation
sav = confint_rma_mv(res)
print(sav)
### turn object into a regular data frame
print(as_data_frame(sav))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (28 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav))</code></p><pre class="out">[[ 0.31324333  0.11969531  1.11148626]
 [ 0.55968145  0.3459701   1.05427049]
 [92.22138607 81.91772272 97.67808961]
 [12.8557608   5.53027688 43.06798411]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">        estimate  ci.lb  ci.ub 
tau^2.1   0.0327 0.0095 0.2068 
tau.1     0.1807 0.0974 0.4547 

        estimate  ci.lb  ci.ub 
tau^2.2   0.0117 0.0001 0.1114 
tau.2     0.1083 0.0098 0.3338 

    estimate   ci.lb  ci.ub 
rho   0.6088 -0.5996 1.0000 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav))</code></p><pre class="out">[[ 3.26513205e-02  9.48949768e-03  2.06777604e-01]
 [ 1.80696764e-01  9.74140528e-02  4.54728055e-01]
 [ 1.17330230e-02  9.59730957e-05  1.11442905e-01]
 [ 1.08319080e-01  9.79658592e-03  3.33830653e-01]
 [ 6.08798575e-01 -5.99643854e-01  1.00000000e+00]]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 9 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 9 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (9 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>R functions: as.data.frame.confint.rma (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>207</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>198 of the 207 compared R cases matched, 9 did not; 1 of the 207 are R errors; first comparison 197 of 207 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3623 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/as))</dd>
<dt>Unmatched, measured gap</dt><dd>9 case(s) did not match. 5 case(s) (ls16_ML/confint/alpha=1/as.data.frame, ls16NA/confint/alpha=1/as.data.frame, ls16NA_excl/confint/alpha=1/as.data.frame, lsk3/confint/alpha=1/as.data.frame, selNA_logistic/confint/fixed=True/as.data.frame): undecided (not set aside, counted as unmatched): R&#x27;s own value is not reproducible under a change of 1e-12 in one input, but the rule fixed before the run is not met; 3 case(s) (lszh/confint/alpha=1/as.data.frame, sel_beta/confint/fixed=True/as.data.frame, sel_power_m1/confint/fixed=True/as.data.frame): R numerical noise by the rule fixed before the run: R&#x27;s own value moves under a change of 1e-12 in one input by at least the gap to Python (the standard errors or coefficients of location-scale and selection-model fits that R itself cannot reproduce); 1 case(s) (ls16_a/confint/alpha=1/as.data.frame): undecided (not set aside, counted as unmatched): R&#x27;s own value turns NA under a change of 1e-12 in one input while <code>metafor</code> for Python returns a number; the rule fixed before the run has no clause for this</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3623 of 3742 (119 did not): 13 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 119 that still differ are 6 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 3626 of 4426 cases (3623 before). Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 197 of 207; the previous rerun matched 198 of 207; the post-fix rerun matched 198 of 207. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The earlier comparison of this name on typed inputs (5 December) gave 4 of 4; this redo is wider and is listed apart. State of the package at run time: the counts given here are from the rerun of 13 December 2026, on Python 3.13.2 and NumPy 2.3.3 and the committed source of local git commit 9c23b26f (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. </p>
<dl class="ev">
<dt>Group</dt><dd>as.data.frame.confint.rma</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 546 of 549. So 546 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 6 cases of cooks_distance_mv are read again: 546 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 9 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (9 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="ls16_a/confint/alpha=1/as.data.frame"><code>ls16_a/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R turns NA in 1 of 20 seeds at this interior fit; R moves at least the gap on numeric elements (smallest move/gap 1.01). Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="ls16_ML/confint/alpha=1/as.data.frame"><code>ls16_ML/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 2.07). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls16NA/confint/alpha=1/as.data.frame"><code>ls16NA/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: This package returns NA where R returns a number; R itself is NA in 4 of 20 seeds. Qualifies only through the NA clause.</li><li class="setaside-case" data-rule="R1" data-case="ls16NA_excl/confint/alpha=1/as.data.frame"><code>ls16NA_excl/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: This package returns NA where R returns a number; R itself is NA in 4 of 20 seeds. Qualifies only through the NA clause.</li><li class="setaside-case" data-rule="R1" data-case="lsk3/confint/alpha=1/as.data.frame"><code>lsk3/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 2.24). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lszh/confint/alpha=1/as.data.frame"><code>lszh/confint/alpha=1/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.09). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_beta/confint/fixed=True/as.data.frame"><code>sel_beta/confint/fixed=True/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.50). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/confint/fixed=True/as.data.frame"><code>sel_power_m1/confint/fixed=True/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.02). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="selNA_logistic/confint/fixed=True/as.data.frame"><code>selNA_logistic/confint/fixed=True/as.data.frame</code> (group "R functions: as.data.frame.confint.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_confint.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.39). Boundary or degenerate fit.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#asdfse_as_data_frame_confint">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_data_frame_confint(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html"><code>methods.confint.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.confint.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/as_data_frame_confint.html"><code>as_data_frame_confint</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.confint.rma.html"><code>methods.confint.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.data.frame.confint.rma</code>.</p>
<p>R help page: <a href="topics/methods.confint.rma.html"><code>methods.confint.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
