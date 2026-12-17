```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_data_frame_anova`

```{raw} html
<p class="rd-title sig-summary">Methods for &#x27;anova.rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_data_frame_anova(x)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L336-L381">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html"><code>methods.anova.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: as.data.frame.anova.rma(): the table of an anova() result (Wald.btt, Wald.att, Wald.Xb, Wald.Za, LRT).</pre></details><h4 class="py-notes-h">Return value</h4><p>A data frame (RFrame) with one row per test: for Wald tests of coefficients the columns are coefs, QM (or QS), df and pval (Fval, df1, df2, pval for t- and F-tests); for tests of linear combinations one row per combination; for likelihood ratio tests one row per model with the fit statistics, LRT and pval. as_data_frame(x) dispatches to the right method.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li><li><a href="as_data_frame.html"><code>as_data_frame</code></a>: turn a result into a plain table</li></ul></div>
```

## Description

```{raw} html
<p>Methods for objects of class &quot;anova.rma&quot; and &quot;list.anova.rma&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'anova.rma'
as_data_frame_anova(x)
# S3 method for class 'list.anova.rma'
as_data_frame_list_anova(x)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>An object of class &quot;anova.rma&quot; or &quot;list.anova.rma&quot;.<br><span class="small">Python: The result of anova(): a Wald test (btt, att, X or Z) or a likelihood ratio test of two models; or a list of such tests (anova with a list for btt or att).</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted.</span></td></tr></tbody></table>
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
<p class="small own-example">A short example that calls <code>as_data_frame_anova</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, escalc, rma, anova, as_data_frame_anova

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)

# omnibus test of the moderators, then the same test as a one-row table
tst = anova(res)
print(tst)
print(as_data_frame_anova(tst).format())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (6 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(tst)</code></p><pre class="out">Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.0605, p-val = 0.0114</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame_anova(tst).format())</code></p><pre class="out">  coefs       QM df       pval
1   2:4 11.06053  3 0.01140301</pre></details>
```

```{raw} html
<p class="small">The example of the help page <code>methods.anova.rma</code>, which this function shares with other functions:</p>
```

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.anova.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, anova
from metafor import as_data_frame

### copy data into 'dat'
dat = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)

### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ alloc + ablat", data=dat)

### test the allocation factor
sav = anova(res, btt="alloc")
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())   # Python: as.data.frame() is as_data_frame()

### test the contrast between levels random and systematic
sav = anova(res, X=[0, 1, -1, 0])
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())

### fit random-effects model
res0 = rma("yi", "vi", data=dat)

### LRT comparing the two models
sav = anova(res, res0, refit=True)
print(sav)

### turn object into a regular data frame
print(as_data_frame(sav).format())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (33 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.2850, p-val = 0.5260</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">  coefs       QM df      pval
1   2:3 1.285017  2 0.5259714</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">Hypothesis:                                     
1: allocrandom - allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.3260 0.3104 -1.0501 0.2937   

Test of Hypothesis:
QM(df = 1) = 1.1027, p-val = 0.2937</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">                                 hyp   estimate        se      zval      pval
1: allocrandom - allocsystematic = 0 -0.3259536 0.3104031 -1.050098 0.2936731</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(sav)</code></p><pre class="out">        df     AIC     BIC    AICc   logLik     LRT   pval       QE  tau^2 
Full     5 24.0269 26.8517 32.5984  -7.0135                 26.2034 0.0294 
Reduced  2 29.3302 30.4601 30.5302 -12.6651 11.3032 0.0102 152.2330 0.2800 
             R^2 
Full             
Reduced 89.4967% </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(as_data_frame(sav).format())</code></p><pre class="out">        df      AIC      BIC     AICc     logLik      LRT       pval        QE
Full     5 24.02692 26.85167 32.59835  -7.013462       NA         NA  26.20344
Reduced  2 29.33015 30.46005 30.53015 -12.665076 11.30323 0.01019428 152.23301
             tau^2      R^2
Full    0.02941209       NA
Reduced 0.28002817 89.49674</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 14 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 14 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (14 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>R functions: as.data.frame.anova.rma (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>141</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>127 of the 141 compared R cases matched, 14 did not; 1 of the 141 are R errors; first comparison 127 of 141 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3623 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/as))</dd>
<dt>Unmatched, measured gap</dt><dd>14 case(s) did not match. 7 case(s) (ls10_wp5/anova/att=2/as.data.frame, ls10_wp5/anova/Z=(0_1)/as.data.frame, ls10_slab/anova/att=2/as.data.frame and 4 more of the same kind): R numerical noise by the rule fixed before the run: R&#x27;s own value moves under a change of 1e-12 in one input by at least the gap to Python (the standard errors or coefficients of location-scale and selection-model fits that R itself cannot reproduce); 5 case(s) (ls16_ML/anova/att=2/as.data.frame, ls16_ML/anova/Z=(0_1)/as.data.frame, lsk3/anova/att=2/as.data.frame, lsk3/anova/Z=(0_1)/as.data.frame, selNA_logistic/anova/default/as.data.frame): undecided (not set aside, counted as unmatched): R&#x27;s own value is not reproducible under a change of 1e-12 in one input, but the rule fixed before the run is not met; 2 case(s) (lszh/anova/att=2/as.data.frame, lszh/anova/Z=(0_1)/as.data.frame): undecided (not set aside, counted as unmatched): R&#x27;s own value turns NA under a change of 1e-12 in one input while <code>metafor</code> for Python returns a number; the rule fixed before the run has no clause for this</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3623 of 3742 (119 did not): 13 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 119 that still differ are 6 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 3626 of 4426 cases (3623 before). Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 127 of 141; the previous rerun matched 127 of 141; the post-fix rerun matched 127 of 141. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). The earlier comparison of this name on typed inputs (5 December) gave 5 of 5; this redo is wider and is listed apart. State of the package at run time: the counts given here are from the rerun of 13 December 2026, on Python 3.13.2 and NumPy 2.3.3 and the committed source of local git commit 9c23b26f (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. </p>
<dl class="ev">
<dt>Group</dt><dd>as.data.frame.anova.rma</dd>
<dt>R reference cases</dt><dd>5</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>5 of the 5 R cases matched, 0 did not; 0 of the 5 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 14 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (14 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="ls10_wp5/anova/att=2/as.data.frame"><code>ls10_wp5/anova/att=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.91). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_wp5/anova/Z=(0_1)/as.data.frame"><code>ls10_wp5/anova/Z=(0_1)/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.40). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_slab/anova/att=2/as.data.frame"><code>ls10_slab/anova/att=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.91). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_slab/anova/Z=(0_1)/as.data.frame"><code>ls10_slab/anova/Z=(0_1)/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.40). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls16_ML/anova/att=2/as.data.frame"><code>ls16_ML/anova/att=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.15). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls16_ML/anova/Z=(0_1)/as.data.frame"><code>ls16_ML/anova/Z=(0_1)/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.03). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="lsk3/anova/att=2/as.data.frame"><code>lsk3/anova/att=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.51). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lsk3/anova/Z=(0_1)/as.data.frame"><code>lsk3/anova/Z=(0_1)/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.81). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lszh/anova/att=2/as.data.frame"><code>lszh/anova/att=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.12). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lszh/anova/Z=(0_1)/as.data.frame"><code>lszh/anova/Z=(0_1)/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.04). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="sel_beta/anova/default/as.data.frame"><code>sel_beta/anova/default/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.50). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/anova/default/as.data.frame"><code>sel_power_m1/anova/default/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.02). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/anova/btt=2/as.data.frame"><code>sel_power_m1/anova/btt=2/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.02). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="selNA_logistic/anova/default/as.data.frame"><code>selNA_logistic/anova/default/as.data.frame</code> (group "R functions: as.data.frame.anova.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/as_data_frame_anova.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.85). Boundary or degenerate fit.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#asdfse_as_data_frame_anova">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_data_frame_anova(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html"><code>methods.anova.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.anova.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/as_data_frame_anova.html"><code>as_data_frame_anova</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.anova.rma.html"><code>methods.anova.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>as.data.frame.anova.rma</code>.</p>
<p>R help page: <a href="topics/methods.anova.rma.html"><code>methods.anova.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#other-methods">Other Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
