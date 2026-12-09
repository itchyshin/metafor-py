```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `confint_matreg`

```{raw} html
<p class="rd-title sig-summary">Extractor Functions for Matreg Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.confint_matreg(object, parm=None, level=None, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_matreg_methods.py#L179-L196">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: confint.matreg().</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python these are called as methods of the fitted object: res.coef(), res.vcov(), res.sigma(), res.logLik(), res.AIC(), res.BIC(); the module-level coef(), vcov(), logLik(), AIC() and BIC() functions are for fitted rma models.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Depending on the function, either a vector, a matrix, or a scalar with the extracted value(s).</p></div>
```

## Description

```{raw} html
<p>Various extractor functions for objects of class Matreg (R class &quot;matreg&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'matreg'
x.coef()
# S3 method for class 'matreg'
x.vcov()
# S3 method for class 'matreg'
x.sigma(REML=True)
# S3 method for class 'matreg'
x.logLik(REML=False)
# S3 method for class 'matreg'
x.AIC(REML=False)
# S3 method for class 'matreg'
x.BIC(REML=False)
# S3 method for class 'matreg'
confint_matreg(object, parm=None, level=None, digits=None)
# S3 method for class 'confint.matreg'
print_confint_matreg(x, digits=None, file=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>a fitted model of class Matreg (from matreg()).</td></tr><tr data-args="" data-r="REML"><td><em>not an argument of confint_matreg</em></td><td><code>REML</code></td><td><code>n/a</code></td><td>logical whether the returned value should be based on ML or REML estimation.<br><span class="small">Python: taken by <a href="sigma.html"><code>sigma</code></a> (<code>REML</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="k"><td><em>not available</em></td><td><code>k</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value to specify the penalty per parameter. The default (k=2) is the classical AIC.<br><span class="small">Python: Not available in Python yet; the AIC is always the classical one (k=2).</span></td></tr><tr data-args="" data-r="correct"><td><em>not available</em></td><td><code>correct</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the regular (default) or corrected (i.e., AICc) should be extracted.<br><span class="small">Python: Not available in Python yet.</span></td></tr><tr data-args="parm" data-r="parm"><td><code>parm</code></td><td><code>parm</code></td><td><code>None</code></td><td>this argument is here for compatibility with the generic confint function, but is (currently) ignored.<br><span class="small">Python: Accepted and ignored (with a warning), as in R.</span></td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>None</code></td><td>numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="" data-r="x"><td><em>not an argument of confint_matreg</em></td><td><code>x</code></td><td><code>n/a</code></td><td>an object of class ConfintMatreg (R class &quot;confint.matreg&quot;).<br><span class="small">Python: taken by <a href="format_confint_matreg.html"><code>format_confint_matreg</code></a> (<code>x</code>, default <code>required</code>), <a href="print_confint_matreg.html"><code>print_confint_matreg</code></a> (<code>x</code>, default <code>required</code>), <a href="sigma.html"><code>sigma</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: No other arguments are accepted.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The coef method extracts the estimated (standardized) regression coefficients from Matreg objects. The vcov method extracts the corresponding variance-covariance matrix (note: the se() function can also be used to extract the standard errors). The confint_matreg() function extracts the confidence intervals.</p><p>Under the &#x27;Regular R Matrix&#x27; case (see matreg), the sigma method extracts the square root of the estimated error variance (by default, based on the unbiased estimate of the error variance). The logLik, AIC, and BIC methods extract the corresponding values (note: for compatibility with the behavior for lm objects in R, these values are based by default on ML estimation).</p>
```

## Value

```{raw} html
<p>Depending on the function, either a vector, a matrix, or a scalar with the extracted value(s).</p>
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
<ul class="see-also"><li><a href="matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li><li><a href="predict_matreg.html"><code>predict_matreg</code></a>: predicted values from a matrix regression</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.matreg.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import matreg, confint, getmfopt
from metafor import confint_matreg, summary_matreg

# four columns of R's 'mtcars' table (R datasets package), typed in so that the example runs on its own
_cols = ["mpg", "hp", "wt", "am"]
mtcars = np.column_stack([
    [21, 21, 22.8, 21.4, 18.7, 18.1, 14.3, 24.4, 22.8, 19.2, 17.8, 16.4, 17.3, 15.2, 10.4, 10.4,
     14.7, 32.4, 30.4, 33.9, 21.5, 15.5, 15.2, 13.3, 19.2, 27.3, 26, 30.4, 15.8, 19.7, 15, 21.4],            # mpg
    [110, 110, 93, 110, 175, 105, 245, 62, 95, 123, 123, 180, 180, 180, 205, 215,
     230, 66, 52, 65, 97, 150, 150, 245, 175, 66, 91, 113, 264, 175, 335, 109],                              # hp
    [2.62, 2.875, 2.32, 3.215, 3.44, 3.46, 3.57, 3.19, 3.15, 3.44, 3.44, 4.07, 3.73, 3.78, 5.25, 5.424,
     5.345, 2.2, 1.615, 1.835, 2.465, 3.52, 3.435, 3.84, 3.845, 1.935, 2.14, 1.513, 3.17, 2.77, 3.57, 2.78],  # wt
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1],          # am
])

# lines 10-19 of the R example fit the same model with lm(); the package has no lm(), so nothing to translate there.

### fit a regression model with lm() to the 'mtcars' dataset
### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)

### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mtcars.mean(axis=0), n=mtcars.shape[0])
print(summary_matreg(res))
print(res.coef())
print(res.vcov())
print(np.sqrt(np.diag(res.vcov())))   # se(res)
print(res.sigma())
print(confint_matreg(res))
print(res.logLik())
print(res.AIC())
print(res.BIC())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (31 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_matreg(res))</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  &lt;.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Residual standard error: 2.5375 on 28 degrees of freedom
Multiple R-squared: 0.8399,  Adjusted R-squared: 0.8227
F-statistic: 48.9600 on 3 and 28 DF,  p-value: &lt;.0001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.coef())</code></p><pre class="out">[34.00287512 -0.03747873 -2.87857541  2.08371013]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.vcov())</code></p><pre class="out">[[ 6.98364837e+00  8.16982913e-03 -2.11045374e+00 -2.93165581e+00]
 [ 8.16982913e-03  9.22641348e-05 -6.09100873e-03 -5.18775773e-03]
 [-2.11045374e+00 -6.09100873e-03  8.18971675e-01  9.08534063e-01]
 [-2.93165581e+00 -5.18775773e-03  9.08534063e-01  1.89453244e+00]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.sqrt(np.diag(res.vcov())))</code></p><pre class="out">[2.64265934 0.00960542 0.90497054 1.37642015]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.sigma())</code></p><pre class="out">2.537511939942703</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(confint_matreg(res))</code></p><pre class="out">        estimate   ci.lb   ci.ub 
intrcpt  34.0029 28.5896 39.4161 
hp       -0.0375 -0.0572 -0.0178 
wt       -2.8786 -4.7323 -1.0248 
am        2.0837 -0.7358  4.9032 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.logLik())</code></p><pre class="out">-73.06742037265235</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.AIC())</code></p><pre class="out">156.1348407453047</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res.BIC())</code></p><pre class="out">163.46352025930332</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html#examples">the examples of the R help page <code>methods.matreg</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;confint_matreg (every model class and edge inputs; value, printed-text and plot-data cases)&quot;, matched: 24 of 26 recorded R cases and the record lists gaps (see the gap line); for the group &quot;confint.matreg&quot;, matched: 22 of 22 recorded R cases. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>confint_matreg (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>26</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>24 of the 26 compared R cases matched, 2 did not; 1 of the 26 are R errors, which Python also raised with the same text in 1; first comparison 24 of 26 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script, not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-profile-matreg-fivenum-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 2 case(s) (matreg/confint/R-n-nearpd/default/print, matreg/confint/R-n-nearpd/level90/print): R numerical noise: R&#x27;s own printed text changes under the 1e-12 jitter</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix rerun, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that still differ are classed in the record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and now differ only by a number that R itself does not reproduce, after the label problem was fixed. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. Independently verified, with caveats: the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the remaining 49 &#x27;R noise&#x27; cases were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and the result is tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 24 of 26; the post-fix rerun matched 24 of 26. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 6 December 2026 (not a released version: several dozen source files differed from the last saved state, and the source was still being edited while the comparison was prepared, although it did not change during the run). The comparison is therefore not blind to fixes made before the run. Script repair of 9 December 2026, made after the results were seen (not blind): the jitter check in R now also perturbs the block that the nearest-positive-definite step works on, and only the jitter result was regenerated; outcomes did not change, and printed-text differences stay failures. </p>
<dl class="ev">
<dt>Group</dt><dd>confint.matreg</dd>
<dt>R reference cases</dt><dd>22</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>22 of the 22 R cases matched, 0 did not; 1 of the 22 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 546 of 549. So 546 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 6 cases of cooks_distance_mv are read again: 546 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<div class="noise-note" id="noise-note"><p><strong>Differs from R only within R's own run-to-run noise.</strong> matreg(nearpd = TRUE) on an ill-conditioned correlation matrix: R&#x27;s own coefficient x1 ranged from 47206194.89 to 47206195.79 when the off-diagonals were changed by 1e-14 to 1e-8 relative (three seeds each), against 47206194.94 unjittered; the gap to this package is 0.2576. The 0.89 spread is a hand check recorded in prose, not in a result file. Printed-text cases of this group stay failures.</p><p class="small">Record: the written evidence note of 9 December 2026 (&quot;Evidence for the cannot-be-made-Measured names&quot;), Python table, matreg row; R script and output no. none (the hand check is in the matreg repair notes) in the project&#x27;s evidence folder for that day. This note is evidence only: it does not change the label above, and the name is still counted as Partly matches R.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profmat_confint_matreg">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.confint_matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html"><code>methods.matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/methods.matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/confint.html"><code>confint</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>confint.matreg</code>.</p>
<p>R help page: <a href="topics/methods.matreg.html"><code>methods.matreg</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>methods.matreg</code> under Extractor Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
