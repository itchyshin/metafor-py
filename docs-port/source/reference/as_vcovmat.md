```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `as_vcovmat`

```{raw} html
<p class="rd-title sig-summary">Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.as_vcovmat(m, rownames=None, colnames=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_list_rma_vcovmat.py#L198-L204">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">A matrix of class &#x27;vcovmat&#x27; (what vcov(type=&#x27;obs&#x27;/&#x27;fitted&#x27;/&#x27;resid&#x27;) returns in R).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A matrix (numpy array) corresponding to the requested variance-covariance matrix.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of as_vcovmat</em></td><td><code>object</code></td><td><code>n/a</code></td><td>a fitted rma model.<br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>x</code>, default <code>required</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="type"><td><em>not an argument of as_vcovmat</em></td><td><code>type</code></td><td><code>n/a</code></td><td>string to specify the type of variance-covariance matrix to return: type=&quot;fixed&quot; returns the variance-covariance matrix of the fixed effects (the default), type=&quot;obs&quot; (or equivalently, type=&quot;marginal&quot;) returns the marginal variance-covariance matrix of the effect size estimates, type=&quot;fitted&quot; returns the variance-covariance matrix of the fitted values, type=&quot;resid&quot; returns the variance-covariance matrix of the residuals. The values &quot;beta&quot; and &quot;alpha&quot; (location and scale coefficients of location-scale models) are also accepted, as in R.<br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>type</code>, default <code>&quot;fixed&quot;</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>type</code>, default <code>&quot;fixed&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not an argument of as_vcovmat</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr><tr data-args="m" data-r=""><td><code>m</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="rownames" data-r=""><td><code>rownames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="colnames" data-r=""><td><code>colnames</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of as_vcovmat</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="vcov.html"><code>vcov</code></a> (<code>x</code>, default <code>required</code>), <a href="vcov_mat.html"><code>vcov_mat</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr></tbody></table>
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

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html#examples">the examples of the R help page <code>vcov.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;R functions: vcovmat (class constructor) (every model class and edge inputs)&quot;, matched: 35 of 37 recorded R cases and the record lists gaps (see the gap line); for the group &quot;vcov(res, type = &#x27;obs&#x27;/&#x27;fitted&#x27;/&#x27;resid&#x27;) (class vcovmat, values, dimnames); as_vcovmat is exercised through vcov_mat&quot;, matched: 12 of 12 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>R functions: vcovmat (class constructor) (every model class and edge inputs)</dd>
<dt>R reference cases</dt><dd>37</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>35 of the 37 compared R cases matched, 2 did not; 0 of the 37 are R errors; first comparison 35 of 37 (first comparison on 6 December 2026 (3489 of 3742 counted); post-fix rerun the same day of the Python side only (3610 of 3742) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 2 case(s) (uk1_FE/vctor/obs, uk1_DL/vctor/obs): implementation difference: cosmetic: for k = 1 R&#x27;s vcov(type=&#x27;obs&#x27;) is a bare number of class c(&#x27;vcovmat&#x27;, &#x27;numeric&#x27;); <code>metafor</code> for Python&#x27;s 0-d result (vcov_mat and as_vcovmat alike) carries (&#x27;vcovmat&#x27;, &#x27;matrix&#x27;, &#x27;array&#x27;). Caveat: as_vcovmat has no R counterpart</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparison of the as_data_frame family, se and the list.rma methods (the fault of that comparison, which read R&#x27;s confint matrix as a data frame, is gone). 4426 cases were fixed before the first run; 684 were skipped by rules fixed before the run (an R fit or R producer stops) and are not counted, leaving 3742 counted. Post-fix rerun, not blind: the first comparison matched 3489 of 3742 cases; after fixes to the package the Python side alone was run again against the same stored R results, tolerances and script, and 3610 of 3742 matched (132 did not). 121 cases changed from not matched to matched and none changed from matched to not matched; 90 of the 121 are cases where R stops and the package now stops with the matching error text, not numeric agreement (cases that depend on a set-up where R stops, 64; vcov, 22; as.matrix of a vcov matrix, 17; as.matrix of list.rma results, 13; and one case each for se, as.data.frame of confint, as.data.frame of list.anova, print of list.anova and vif). The 132 that still differ are 19 differences of the package, 34 R numerical noise by the rule fixed before the run, 22 where R itself fails at k = 1 and the package also stops with another text, and 57 undecided: R does not reproduce itself under a change of 1e-12 in one input, but the rule is not met (a fifth class that the written rules did not have). The undecided cases are neither noise nor bugs here and count as not matched; they were not changed by the fixes. All numeric and NA failures sit on 12 location-scale or selection-model fits that R does not reproduce under the 1e-12 change. In the first comparison, 312 of the matches were identical error messages, 212 an R NULL equal to a Python None with no value compared, and 98 had R names that the package&#x27;s result lacks (counted, not failed); these were not recounted for the rerun. 260 cases where R stops while building the object belong to no exported name and are counted only in the total. A per-function count depends on which way the cases are labelled (by the call typed for the case, or by the R function reached); the numbers here are by exported name. Independently verified, with caveats: the verifier&#x27;s own recount agrees case by case (3489 before, 3610 after, 121 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: 90 of the 121 fixes are cases where R stops and the package now stops with matching error text, not numeric agreement; the 132 that still differ include 57 undecided cases; the review of the source changes was limited (the working copy held 821 changed files, so the fixes could not be separated from other work). From the first comparison: no record of an earlier dry run is kept, so &#x27;tolerance fixed before any R output&#x27; holds for the retained outputs only; the numeric and NA failures sit on 12 fits (nine location-scale and three selection-model fits); the &#x27;undecided&#x27; class was made after the results and is conservative, so do not read it as settled noise; the 22 cases where R fails at k = 1 are internal errors on both sides, and the package&#x27;s own messages there are raw Python errors, so it is not clean either. Post-fix rerun, not blind: the first comparison matched 35 of 37; the post-fix rerun matched 35 of 37. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. </p>
<dl class="ev">
<dt>Group</dt><dd>vcov(res, type = &#x27;obs&#x27;/&#x27;fitted&#x27;/&#x27;resid&#x27;) (class vcovmat, values, dimnames); as_vcovmat is exercised through vcov_mat</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 of the 12 R cases matched, 0 did not; 0 of the 12 are R errors, which Python also raised with the same text in 0 (first run on 5 December 2026 at 11:01, after the fixes made at about 10:51 (not blind to them), with R 4.6.0, <code>metafor</code> 5.3.4, metadat 1.6.0 and ape 5.8.1; post-fix rerun on 6 December 2026 of the Python side only, against the same stored R results and tolerances (not blind to the fixes): this rerun is the basis of the label)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Checked against the nearest R behaviour because these names have no R function of their own; the R function, option, dataset or file read that each stands for is named in the group label. No change was made to the comparison after its first run (adapters, R results, tolerances and inputs were fixed before it). Cases held only to &#x27;both sides stop&#x27; (kind T) show only that both sides stop, not that the messages agree. Not covered: 4 R datasets that Python does not bundle, and 37 Python names with no R function at all. Three passes compare empty or NULL results. The counts rest on the comparison&#x27;s own rule; a second check counts 656 matches and 8 not matched when a missing name is counted as a failure. as_vcovmat is reached through vcov_mat. Post-fix rerun, 6 December 2026, not blind: the first run on 5 December matched 660 of the 664 cases; after <code>metafor</code> for Python was fixed, the Python side was run again against the same stored R results and the same tolerances and matched 662 of the 664. No case changed from matched to unmatched. The two unmatched cases are read as a fault of the comparison script, not of <code>metafor</code> for Python: R&#x27;s reporter() stops with the same message as Python, but the script took an empty file left on disk as written output. This page&#x27;s label rests on the rerun (662 of 664). No case of this group changed in the rerun. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#asdfse_as_vcovmat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.as_vcovmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html"><code>vcov.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>vcov.rma</code>.</p>
<p>R help page: <a href="topics/vcov.rma.html"><code>vcov.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>vcov.rma</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
