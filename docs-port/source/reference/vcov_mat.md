```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `vcov_mat`

```{raw} html
<p class="rd-title sig-summary">Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.vcov_mat(x, type=&quot;fixed&quot;, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L212-L228">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: vcov.rma() with R&#x27;s classes: types &#x27;obs&#x27;/&#x27;marginal&#x27;, &#x27;fitted&#x27; and &#x27;resid&#x27; give a &#x27;vcovmat&#x27; matrix whose
dimnames are the study labels (na.action = &#x27;na.omit&#x27;); the other types are returned as by ``vcov()``.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (numpy array) corresponding to the requested variance-covariance matrix.</p></div>
```

## Description

```{raw} html
<p>Function to extract various types of variance-covariance matrices from fitted rma models. By default, the variance-covariance matrix of the fixed effects is returned.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
vcov(x, type="fixed", **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="object"><td><code>x</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted rma model.</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;fixed&quot;</code></td><td>string to specify the type of variance-covariance matrix to return: type=&quot;fixed&quot; returns the variance-covariance matrix of the fixed effects (the default), type=&quot;obs&quot; (or equivalently, type=&quot;marginal&quot;) returns the marginal variance-covariance matrix of the effect size estimates, type=&quot;fitted&quot; returns the variance-covariance matrix of the fitted values, type=&quot;resid&quot; returns the variance-covariance matrix of the residuals. The values &quot;beta&quot; and &quot;alpha&quot; (location and scale coefficients of location-scale models) are also accepted, as in R.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr><tr data-args="" data-r=""><td><code>m</code><br><em>not an argument of vcov_mat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>m</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>rownames</code><br><em>not an argument of vcov_mat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>rownames</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>colnames</code><br><em>not an argument of vcov_mat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="as_vcovmat.html"><code>as_vcovmat</code></a> (<code>colnames</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Note that type=&quot;obs&quot; currently only works for models fitted with rma_uni and rma_mv.</p><p>For models fitted with rma_uni, the marginal variance-covariance matrix of the effect size estimates is a diagonal matrix with $\hat{\tau}^2 + v_i$ along the diagonal, where $\hat{\tau}^2$ is the estimated amount of (residual) heterogeneity (set to 0 in equal-effects models) and $v_i$ is the sampling variance of the $i$th study.</p><p>For models fitted with rma_mv, the structure can be more complex and depends on the random effects included in the model.</p><p>For location-scale models, type=&quot;fixed&quot; returns a ListRma with the matrices of the location (beta) and scale (alpha) coefficients.</p>
```

## Value

```{raw} html
<p>A matrix corresponding to the requested variance-covariance matrix.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/vcov.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, vcov

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### var-cov matrix of the fixed effects (i.e., the model coefficients)
print(vcov(res))
### marginal var-cov matrix of the observed log risk ratios
print(np.round(np.asarray(vcov(res, type="marginal"), dtype=float), 3))
### var-cov matrix of the fitted values
print(np.round(np.asarray(vcov(res, type="fitted"), dtype=float), 3))
### var-cov matrix of the residuals
print(np.round(np.asarray(vcov(res, type="resid"), dtype=float), 3))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (81 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(vcov(res))</code></p><pre class="out">[[ 8.46570223e+02 -1.78375158e-01 -4.27217686e-01]
 [-1.78375158e-01  1.04735594e-04  8.89397020e-05]
 [-4.27217686e-01  8.89397020e-05  2.15614447e-04]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;marginal&quot;), dtype=float), 3))</code></p><pre class="out">[[0.436 0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.305 0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.526 0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.131 0.    0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.162 0.    0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.118 0.    0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.334 0.    0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.115 0.    0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.167 0.    0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.184 0.    0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.123 0.
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.643
  0.   ]
 [0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.    0.
  0.182]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;fitted&quot;), dtype=float), 3))</code></p><pre class="out">[[ 0.075  0.066  0.037 -0.024  0.009  0.059  0.006 -0.014  0.018  0.034
   0.003  0.012 -0.011]
 [ 0.066  0.072  0.04   0.011 -0.009  0.056 -0.004 -0.023  0.012  0.038
  -0.007  0.014 -0.   ]
 [ 0.037  0.04   0.026  0.014  0.004  0.032  0.006 -0.002  0.013  0.025
   0.005  0.015  0.008]
 [-0.024  0.011  0.014  0.106 -0.022 -0.006 -0.005  0.003 -0.     0.018
  -0.004  0.021  0.047]
 [ 0.009 -0.009  0.004 -0.022  0.04   0.006  0.031  0.036  0.022  0.004
   0.032  0.012  0.008]
 [ 0.059  0.056  0.032 -0.006  0.006  0.048  0.005 -0.01   0.016  0.03
   0.003  0.013 -0.002]
 [ 0.006 -0.004  0.006 -0.005  0.031  0.005  0.026  0.03   0.019  0.006
   0.026  0.013  0.012]
 [-0.014 -0.023 -0.002  0.003  0.036 -0.01   0.03   0.042  0.019 -0.001
   0.032  0.014  0.02 ]
 [ 0.018  0.012  0.013 -0.     0.022  0.016  0.019  0.019  0.017  0.013
   0.019  0.014  0.01 ]
 [ 0.034  0.038  0.025  0.018  0.004  0.03   0.006 -0.001  0.013  0.024
   0.005  0.015  0.01 ]
 [ 0.003 -0.007  0.005 -0.004  0.032  0.003  0.026  0.032  0.019  0.005
   0.027  0.013  0.013]
 [ 0.012  0.014  0.015  0.021  0.012  0.013  0.013  0.014  0.014  0.015
   0.013  0.015  0.017]
 [-0.011 -0.     0.008  0.047  0.008 -0.002  0.012  0.02   0.01   0.01
   0.013  0.017  0.029]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(np.asarray(vcov(res, type=&quot;resid&quot;), dtype=float), 3))</code></p><pre class="out">[[ 0.361 -0.066 -0.037  0.024 -0.009 -0.059 -0.006  0.014 -0.018 -0.034
  -0.003 -0.012  0.011]
 [-0.066  0.233 -0.04  -0.011  0.009 -0.056  0.004  0.023 -0.012 -0.038
   0.007 -0.014  0.   ]
 [-0.037 -0.04   0.501 -0.014 -0.004 -0.032 -0.006  0.002 -0.013 -0.025
  -0.005 -0.015 -0.008]
 [ 0.024 -0.011 -0.014  0.025  0.022  0.006  0.005 -0.003  0.    -0.018
   0.004 -0.021 -0.047]
 [-0.009  0.009 -0.004  0.022  0.122 -0.006 -0.031 -0.036 -0.022 -0.004
  -0.032 -0.012 -0.008]
 [-0.059 -0.056 -0.032  0.006 -0.006  0.07  -0.005  0.01  -0.016 -0.03
  -0.003 -0.013  0.002]
 [-0.006  0.004 -0.006  0.005 -0.031 -0.005  0.308 -0.03  -0.019 -0.006
  -0.026 -0.013 -0.012]
 [ 0.014  0.023  0.002 -0.003 -0.036  0.01  -0.03   0.073 -0.019  0.001
  -0.032 -0.014 -0.02 ]
 [-0.018 -0.012 -0.013  0.    -0.022 -0.016 -0.019 -0.019  0.15  -0.013
  -0.019 -0.014 -0.01 ]
 [-0.034 -0.038 -0.025 -0.018 -0.004 -0.03  -0.006  0.001 -0.013  0.16
  -0.005 -0.015 -0.01 ]
 [-0.003  0.007 -0.005  0.004 -0.032 -0.003 -0.026 -0.032 -0.019 -0.005
   0.096 -0.013 -0.013]
 [-0.012 -0.014 -0.015 -0.021 -0.012 -0.013 -0.013 -0.014 -0.014 -0.015
  -0.013  0.628 -0.017]
 [ 0.011  0.    -0.008 -0.047 -0.008  0.002 -0.012 -0.02  -0.01  -0.01
  -0.013 -0.017  0.153]]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 21 cases set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 21 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (21 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>R functions: vcov.rma (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>404</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>383 of the 404 compared R cases matched, 21 did not; 71 of the 404 are R errors; first comparison 361 of 404 (first comparison on 6 December 2026 (3489 of 3742); reruns of the Python side only on 6 December (3610) and 7 December 2026 (3623 of 3742) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-asdf-se-listrma-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/as))</dd>
<dt>Unmatched, measured gap</dt><dd>21 case(s) did not match. 12 case(s) (ls10_wp5/vcov/fixed, ls10_wp5/vcov/alpha, ls10_slab/vcov/fixed and 9 more of the same kind): R numerical noise by the rule fixed before the run: R&#x27;s own value moves under a change of 1e-12 in one input by at least the gap to Python (the standard errors or coefficients of location-scale and selection-model fits that R itself cannot reproduce); 7 case(s) (ls16_ML/vcov/fixed, ls16_ML/vcov/alpha, lsk3/vcov/fixed and 4 more of the same kind): undecided (not set aside, counted as unmatched): R&#x27;s own value is not reproducible under a change of 1e-12 in one input, but the rule fixed before the run is not met; 2 case(s) (lszh/vcov/fixed, lszh/vcov/alpha): undecided (not set aside, counted as unmatched): R&#x27;s own value turns NA under a change of 1e-12 in one input while <code>metafor</code> for Python returns a number; the rule fixed before the run has no clause for this</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched. 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The undecided cases are neither noise nor bugs here and count as not matched. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. The rerun of 7 December 2026 (post-fix rerun, not blind; same stored R results, tolerances and script) matched 3623 of 3742 (119 did not): 13 cases of a one-study covariance matrix (as_vcovmat and as_matrix) changed to matched. The 119 that still differ are 6 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 3 cases changed to matched and none to not matched; the comparison as a whole now matches 3626 of 4426 cases (3623 before). Independently verified, with caveats, for the runs of 6 December only (the rerun of 7 December has not been independently verified): the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that differed in that rerun include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 361 of 404; the previous rerun matched 383 of 404; the post-fix rerun matched 383 of 404. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). In 107 of the 404 cases R&#x27;s result has names that <code>metafor</code> for Python&#x27;s result lacks (counted, not failed). The earlier comparison of this name on typed inputs (5 December) gave 11 of 11; this redo is wider and is listed apart. State of the package at run time: the counts given here are from the rerun of 13 December 2026, on Python 3.13.2 and NumPy 2.3.3 and the committed source of local git commit 9c23b26f (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. </p>
<dl class="ev">
<dt>Group</dt><dd>vcov.rma with the types fixed, obs, fitted and resid (class and shape of the result)</dd>
<dt>R reference cases</dt><dd>11</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>11 of the 11 R cases matched, 0 did not; 1 of the 11 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Names are compared only where the Python result carries names; 2 of the 11 cases are not checked for names. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 21 failing cases set aside under the owner&#x27;s set-aside rules of 12 December 2026 (21 as R unstable); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R1" data-case="ls10_wp5/vcov/fixed"><code>ls10_wp5/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.11). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_wp5/vcov/alpha"><code>ls10_wp5/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.11). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_slab/vcov/fixed"><code>ls10_slab/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.11). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls10_slab/vcov/alpha"><code>ls10_slab/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 3.11). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="ls16_b/vcov/fixed"><code>ls16_b/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 5.81); R never NA; interior fit. Filed under R1 by owner decision: the separate reviewer classed this case as R noise under the jitter test (R moves by at least the gap), which is the third clause of R1.</li><li class="setaside-case" data-rule="R1" data-case="ls16_b/vcov/alpha"><code>ls16_b/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap at all 4 failing elements over 20 seeds (smallest move/gap 5.81); R never NA; interior fit. Filed under R1 by owner decision: the separate reviewer classed this case as R noise under the jitter test (R moves by at least the gap), which is the third clause of R1.</li><li class="setaside-case" data-rule="R1" data-case="ls16_ML/vcov/fixed"><code>ls16_ML/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.01). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="ls16_ML/vcov/alpha"><code>ls16_ML/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.01). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="lsk3/vcov/fixed"><code>lsk3/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.73). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lsk3/vcov/alpha"><code>lsk3/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.73). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="lszh/vcov/fixed"><code>lszh/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.02). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="lszh/vcov/alpha"><code>lszh/vcov/alpha</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 1.02). Boundary or degenerate fit. Thin margin.</li><li class="setaside-case" data-rule="R1" data-case="sel_beta/vcov/fixed"><code>sel_beta/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.49). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_beta/vcov/fitted"><code>sel_beta/vcov/fitted</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.50). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_beta/vcov/delta"><code>sel_beta/vcov/delta</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 5.49). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/vcov/fixed"><code>sel_power_m1/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.01). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/vcov/fitted"><code>sel_power_m1/vcov/fitted</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.01). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="sel_power_m1/vcov/delta"><code>sel_power_m1/vcov/delta</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 6.01). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="selNA_logistic/vcov/fixed"><code>selNA_logistic/vcov/fixed</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.60). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="selNA_logistic/vcov/fitted"><code>selNA_logistic/vcov/fitted</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.60). Boundary or degenerate fit.</li><li class="setaside-case" data-rule="R1" data-case="selNA_logistic/vcov/delta"><code>selNA_logistic/vcov/delta</code> (group "R functions: vcov.rma (every model class and edge inputs)"): <strong>R unstable</strong> (rule R1 of 12 December 2026): R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence. Evidence: file records/setaside-evidence-12dec/py-setaside-R1-13dec/evidence/vcov_mat.tsv in the repository&#x27;s documentation folder (checked by a separate reviewer). Note: R moves at least the gap on numeric elements (smallest move/gap 4.60). Boundary or degenerate fit.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#asdfse_vcov_mat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.vcov_mat(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.rma</code>.</p>
<p>R help page: <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>vcov.rma</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
