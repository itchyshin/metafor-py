```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `print_predict_matreg`

```{raw} html
<p class="rd-title sig-summary">Predicted Values for &#x27;matreg&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.print_predict_matreg(x, digits=None, file=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_matreg_methods.py#L403-L404">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/predict.matreg.html"><code>predict.matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="matreg.html"><code>matreg</code></a>: regression fitted from a correlation or covariance matrix</li><li><a href="summary_matreg.html"><code>summary_matreg</code></a>: coefficient table and fit statistics of a matrix regression</li><li><a href="confint_matreg.html"><code>confint_matreg</code></a>: confidence intervals for the coefficients of a matrix regression</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A PredictMatreg object (R class c(&quot;predict.matreg&quot;,&quot;list.rma&quot;)) with attributes pred, se, ci_lb, ci_ub and, with addx=True, X. If vcov=True (and no transf), a dict {&#x27;pred&#x27;: PredictMatreg, &#x27;vcov&#x27;: ndarray, &#x27;vcov_names&#x27;: [...]} is returned instead. The object prints like R&#x27;s print.list.rma; as_data_frame gives a data frame.</p><h4 class="py-notes-h">Examples</h4><p>R&#x27;s example first fits the model with lm() and predict(); that comparison step has no counterpart here.</p></div>
```

## Description

```{raw} html
<p>The function computes predicted values, corresponding standard errors, and confidence intervals for objects of class &quot;matreg&quot;.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'matreg'
predict_matreg(
    object, newmods=None, intercept=None, addx=False, level=None, adjust=False,
    digits=None, transf=None, targs=None, vcov=False, names=None,
    colnames=None, rownames=None, na_action="na.omit"
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="object"><td><em>not an argument of print_predict_matreg</em></td><td><code>object</code></td><td><code>n/a</code></td><td>An object of class &quot;matreg&quot;.<br><span class="small">Python: A Matreg object from matreg().</span><br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="newmods"><td><em>not an argument of print_predict_matreg</em></td><td><code>newmods</code></td><td><code>n/a</code></td><td>Vector or matrix to specify the values of the moderator/predictor values for which the predicted values should be calculated. See &#x27;Details&#x27;.<br><span class="small">Python: A scalar, 1-D sequence or 2-D array. R&#x27;s element names (c(hp=120, wt=4.2)) are given through names; matrix dimnames through colnames and rownames.</span><br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>newmods</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="intercept"><td><em>not an argument of print_predict_matreg</em></td><td><code>intercept</code></td><td><code>n/a</code></td><td>Logical to specify whether the intercept should be included when calculating the predicted values for newmods. If unspecified, the intercept is automatically added when the model also included an intercept.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>intercept</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="addx"><td><em>not an argument of print_predict_matreg</em></td><td><code>addx</code></td><td><code>n/a</code></td><td>Logical to specify whether the values of the moderator/predictor variables should be added to the returned object.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>addx</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="level"><td><em>not an argument of print_predict_matreg</em></td><td><code>level</code></td><td><code>n/a</code></td><td>Numeric value between 0 and 100 to specify the confidence interval level. If unspecified, the default is to take the value from the object.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>level</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="adjust"><td><em>not an argument of print_predict_matreg</em></td><td><code>adjust</code></td><td><code>n/a</code></td><td>Logical to specify whether the width of confidence intervals should be adjusted using a Bonferroni correction (the default is False).<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>adjust</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="" data-r="transf"><td><em>not an argument of print_predict_matreg</em></td><td><code>transf</code></td><td><code>n/a</code></td><td>Optional argument to specify a function to transform the predicted values and interval bounds (e.g., transf=exp). If unspecified, no transformation is used.<br><span class="small">Python: A callable, for example np.exp.</span><br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>transf</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="targs"><td><em>not an argument of print_predict_matreg</em></td><td><code>targs</code></td><td><code>n/a</code></td><td>Optional arguments needed by the function specified under transf.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>targs</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="vcov"><td><em>not an argument of print_predict_matreg</em></td><td><code>vcov</code></td><td><code>n/a</code></td><td>Logical to specify whether the variance-covariance matrix of the predicted values should also be returned (the default is False).<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>vcov</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: Not available in Python yet; no further arguments are accepted beyond those listed.</span></td></tr><tr data-args="x" data-r=""><td><code>x</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="file" data-r=""><td><code>file</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A file-like object to write the output to (default: standard output).</td></tr><tr data-args="" data-r=""><td><code>names</code><br><em>not an argument of print_predict_matreg</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Names for the elements of a vector newmods (R: the names of a named vector, as in c(hp=120, wt=4.2, am=1)); used to match the values to the model&#x27;s predictors.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>names</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>colnames</code><br><em>not an argument of print_predict_matreg</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Column names for a matrix newmods (R: colnames of the matrix); used to match columns to the model&#x27;s predictors.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>colnames</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>rownames</code><br><em>not an argument of print_predict_matreg</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Row names for a matrix newmods (R: rownames of the matrix); used to label the predicted values.<br><span class="small">Python: taken by <a href="predict_matreg.html"><code>predict_matreg</code></a> (<code>rownames</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>For models including $p&#x27;$ moderator/predictor variables, new moderator/predictor values (for $k_{new}$ hypothetical new studies/cases) must be specified by setting newmods equal to a $k_{new} \times p&#x27;$ matrix with the corresponding new moderator/predictor values (if newmods is a vector, then only a single predicted value is computed unless the model only includes a single moderator/predictor, in which case predicted values corresponding to all the vector values are computed). If the model object includes an intercept (so that the model has $p&#x27; + 1$ coefficients), then it will be automatically added to newmods unless one sets intercept to false; alternatively, if newmods is a $k_{new} \times (p&#x27;+1)$ matrix, then the intercept argument is ignored and the first column of the matrix determines whether the intercept is included when computing the predicted values or not. If the matrix specified via newmods has row names (given here via rownames), then these are used to label the predicted values in the output.</p><p>When computing multiple predicted values, one can set adjust to true to obtain confidence intervals whose width is adjusted based on a Bonferroni correction (e.g., instead of 95% CIs, the function provides (100-5/$k_{new}$)% CIs, where $k_{new}$ denotes the number of predicted values computed).</p>
```

## Value

```{raw} html
<p>An object of class <code>c(&quot;predict.matreg&quot;,&quot;list.rma&quot;)</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>pred</code></td><td><code>pred</code></td><td>predicted value(s).</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>corresponding standard error(s).</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>lower bound of the confidence interval(s).</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>upper bound of the confidence interval(s).</td></tr><tr><td><code>X</code></td><td><code>X</code></td><td>the moderator/predictor value(s) used to calculate the predicted values (only when addx is true).</td></tr><tr><td><code>...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>If <code>vcov=TRUE</code>, then the returned object is a list with the first element equal to the one as described above and the second element equal to the variance-covariance matrix of the predicted values.</p><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>Under the &#x27;Regular R Matrix&#x27; case (see matreg), confidence intervals are constructed based on the critical values from a t-distribution with $k-p$ degrees of freedom, where $p$ denotes the total number of coefficients (i.e., including the intercept term if the model includes one). Otherwise, critical values from a standard normal distribution (i.e., $\pm 1.96$ for level=95) are used.</p><p>When using the transf option, the transformation is applied to the predicted values and the corresponding interval bounds. The standard errors are omitted from the printed output. Also, vcov is ignored when using the transf option.</p>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/predict.matreg.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import matreg
from metafor import predict_matreg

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

# the lm() fit and predict(lm, ..., interval="confidence") (R line 12) have no counterpart in the package.

### fit a regression model with lm() to the 'mtcars' dataset
### obtain a predicted value
### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)
### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mtcars.mean(axis=0), n=mtcars.shape[0])

### obtain the same predicted value (named vector newmods=c(hp=120, wt=4.2, am=1))
### obtain the same predicted value
print(predict_matreg(res, newmods=[120, 4.2, 1], names=["hp", "wt", "am"]))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (3 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(predict_matreg(res, newmods=[120, 4.2, 1], names=[&quot;hp&quot;, &quot;wt&quot;, &quot;am&quot;]))</code></p><pre class="out">    pred     se   ci.lb   ci.ub 
 19.4991 1.8083 15.7950 23.2033 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>printed predictions of a matreg fit (print.list.rma)</dd>
<dt>R reference cases</dt><dd>17</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>17 of the 17 R cases matched, 0 did not; 1 of the 17 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_print_predict_matreg">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.print_predict_matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/predict.matreg.html"><code>predict.matreg</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/predict.matreg.html"><code>predict.matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/predict.matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>predict.matreg</code>.</p>
<p>R help page: <a href="topics/predict.matreg.html"><code>predict.matreg</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>predict.matreg</code> under Convenience Functions).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
