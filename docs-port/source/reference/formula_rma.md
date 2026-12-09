```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `formula_rma`

```{raw} html
<p class="rd-title sig-summary">Extract the Model Formula from &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.formula_rma(x, type=&quot;mods&quot;, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_rma_model_object_utilities.py#L115-L127">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html"><code>formula.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: formula(x, type = c(&quot;mods&quot;, &quot;yi&quot;, &quot;scale&quot;)).  Returns the formula as R deparses it, or None (R: NULL).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>The requested formula, as a string (e.g., &quot;~ ablat + alloc&quot;), or None if the model has no such formula (R: NULL).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Function to extract the model formula from fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma'
formula_rma(x, type="mods", **ddd)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model (R class &quot;rma&quot;).</td></tr><tr data-args="type" data-r="type"><td><code>type</code></td><td><code>type</code></td><td><code>&quot;mods&quot;</code></td><td>the formula which should be returned; either &quot;mods&quot; (default), &quot;yi&quot; (in case argument yi was used to specify a formula), or &quot;scale&quot; (only for location-scale models). Can be abbreviated.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: Accepted and ignored.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>The requested formula.</p>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="model_matrix_rma.html"><code>model_matrix_rma</code></a>: the model matrix of the fitted model</li><li><a href="update_rma.html"><code>update_rma</code></a>: refit a model after changing some of its arguments</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/formula.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

# no numbers recorded by R (formula output)
from metafor import formula_rma
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"),
             slab=[a + ", " + str(y) for a, y in zip(load_dataset("dat.bcg")["author"], load_dataset("dat.bcg")["year"])])
### copy BCG vaccine data into 'dat'
### calculate log risk ratios and corresponding sampling variances
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(formula_rma(res, type="mods"))
res = rma("yi ~ ablat + alloc", "vi", data=dat)
print(formula_rma(res, type="yi"))

### mixed-effects meta-regression model
### specify moderators via 'yi' argument
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (2 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(formula_rma(res, type=&quot;mods&quot;))</code></p><pre class="out">~ ablat + alloc</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(formula_rma(res, type=&quot;yi&quot;))</code></p><pre class="out">yi ~ ablat + alloc</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html#examples">the examples of the R help page <code>formula.rma</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;formula (type mods, yi, scale on every class and after update; errors)&quot;, matched: 39 of 41 recorded R cases and the record lists gaps (see the gap line); for the group &quot;formula.rma&quot;, matched: 14 of 14 recorded R cases. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>formula (type mods, yi, scale on every class and after update; errors)</dd>
<dt>R reference cases</dt><dd>41</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>39 of the 41 R cases matched, 2 did not; 5 of the 41 are R errors, which Python also raised with the same text in 3 (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; rerun again on 7 December 2026 in the same way: post-fix rerun, not blind; run again on 8 December 2026 after one repair of the comparison script with the results already seen (not blind); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-update-simulate-allclasses-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. 2 case(s) (formula/scale/mvX1, formula/scale/mh0): formula(type = &#x27;scale&#x27;) on an rma_mv or rma_mh fit: R stops with an internal message (&#x27;missing value where TRUE/FALSE needed&#x27;), Python gives the intended message (&#x27;Can only use type = scale for location-scale models&#x27;); a fault of R, not copied</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes and edge inputs (missing values, k = 1 and 2, zero variance, constant yi, ties); each case is counted for the R function its call exercises. Simulation is compared only with seeded draws (set.seed streams); unseeded draws are not compared. Not covered: rma_glmm beyond one 10-study odds-ratio table (UM.FS, UM.RS, CM.AL, CM.EL; no IRR, moderators only ~x1 or ~x2); rma_mv beyond ~1|slab, ~1|cl and a two-term list (no struct, R or V matrices); selmodel and robust objects; update of fits made through other call styles; plots, anova and predict on updated fits. Names are compared only where the Python result carries names. R was run again with one input moved by 1e-12: no failure is R numerical noise, but that check does not reach rma_glmm, rma_mh or rma_peto (their inputs are counts), and the rma_glmm failures rest on a separate check of R&#x27;s optimisers that is not part of the record. A second check on the first comparison re-counted every figure and re-ran failing cases by hand. The comparison script had six faults of its own, repaired after the first run (597 of 694 matched at first, no case changed from match to failure); one repair extended the rule for names after the results were seen. The first run is kept. 13 of the matches compare a missing formula on both sides (nothing is returned by either), so they test little. Post-fix rerun, not blind: the first comparison gave 597 of 694 (619 after the repair of the comparison script), the rerun of 6 December 672 of 694, and the rerun of 7 December 2026 679 of 694, each of the Python side only against the same stored R results and tolerances, after fixes made knowing which cases failed. No case changed from matched to unmatched. The 7 cases that changed to matched on 7 December are rma_glmm with measure = &#x27;RR&#x27;, which Python now fits, and residuals and rstandard of rma_mv fits, which now read the na.action option when called. On 8 December 2026 the comparison script was repaired after the results were seen (not blind): in one error case of simulate the script gave R an integer vector and Python a decimal one; both now get integers, and 680 of 694 match. The reruns of 7 and 8 December have not been independently checked. Script repair of 8 December 2026, made after the results were seen (not blind): the R and Python inputs of one simulate error case now have the same type (an integer vector). </p>
<dl class="ev">
<dt>Group</dt><dd>formula.rma</dd>
<dt>R reference cases</dt><dd>14</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>14 of the 14 R cases matched, 0 did not; 3 of the 14 are R errors, which Python also raised with the same text in 3 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 546 of 549. So 546 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 6 cases of cooks_distance_mv are read again: 546 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#usa_formula_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.formula_rma(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html"><code>formula.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/formula.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/formula.html"><code>formula</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/formula.rma.html"><code>formula.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/formula.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>formula.rma</code>.</p>
<p>R help page: <a href="topics/formula.rma.html"><code>formula.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#extractor-functions">Extractor Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
