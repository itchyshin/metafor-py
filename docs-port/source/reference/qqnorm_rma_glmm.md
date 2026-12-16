```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `qqnorm_rma_glmm`

```{raw} html
<p class="rd-title sig-summary">Normal QQ Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.qqnorm_rma_glmm(y, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_missing_plot_methods.py#L829-L831">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html"><code>qqnorm.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``qqnorm.rma.glmm()`` -- not available in metafor: raises R&#x27;s error.</pre></details><h4 class="py-notes-h">Note</h4><p>The list is returned invisibly in R; here it is the return value.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>The envelope is not available in Python yet; use envelope=False.</li><li>If label=&quot;out&quot;, points falling outside of the confidence envelope will be labeled (only for rma_uni fits in R; not available yet here).</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A dictionary of plot data (a dict) with the coordinates, plus the figure and axes when drawn.</p><h4 class="py-notes-h">Examples</h4><p>The R examples call qqnorm(res, grid=TRUE), which draws the envelope by default; those steps raise an error in Python, and each is followed by the same call with envelope=False.</p></div>
```

## Description

```{raw} html
<p>Function to create normal QQ plots for models fitted with rma_uni, rma_mh, and rma_peto.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.mh'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.peto'
qqnorm(
    y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None,
    level=None, bonferroni=False, reps=1000, smooth=True, bass=0, label=False,
    offset=0.3, pos=13, lty=None, seed=None, draw=True, ax=None, _trace=None,
    **ddd
)
# S3 method for class 'rma.glmm'
qqnorm_rma_glmm(y, **kw)
# S3 method for class 'rma.mv'
qqnorm_rma_mv(y, **kw)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="y" data-r="y"><td><code>y</code></td><td><code>y</code></td><td><code>required</code></td><td>a fitted model from rma_uni, rma_mh, or rma_peto. The method is not (yet) implemented for models fitted with rma_glmm or rma_mv.</td></tr><tr data-args="" data-r="type"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>type</code></td><td><code>n/a</code></td><td>character string (either &quot;rstandard&quot; (default) or &quot;rstudent&quot;) to specify whether standardized residuals or studentized deleted residuals should be used in creating the plot. See &#x27;Details&#x27;.<br><span class="small">Python: For rma_mh and rma_peto fits only the standardized residuals are available yet.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>type</code>, default <code>&quot;rstandard&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pch"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>pch</code></td><td><code>n/a</code></td><td>plotting symbol to use for the points. By default, an open circle is used (symbol 21).<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>pch</code>, default <code>21</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="col"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>col</code></td><td><code>n/a</code></td><td>optional character string to specify the (border) color of the points.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>col</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="bg"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>bg</code></td><td><code>n/a</code></td><td>optional character string to specify the background color of open plot symbols.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>bg</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="grid"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>grid</code></td><td><code>n/a</code></td><td>logical to specify whether a grid should be added to the plot (the default is False). Can also be a color name.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>grid</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="envelope"><td><em>not available</em></td><td><code>envelope</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether a pseudo confidence envelope should be simulated and added to the plot. Can also be a color name. Only for rma_uni fits. See &#x27;Details&#x27;.<br><span class="small">Python: The pseudo confidence envelope is not available in Python yet. Because R&#x27;s default is envelope=TRUE, leaving envelope unset for an rma_uni fit raises an error; pass envelope=False.</span></td></tr><tr data-args="" data-r="level"><td><em>not available</em></td><td><code>level</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value between 0 and 100 to specify the level of the pseudo confidence envelope (see misc-options for details). The default is to take the value from the object.<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="bonferroni"><td><em>not available</em></td><td><code>bonferroni</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the bounds of the envelope should be Bonferroni corrected.<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="reps"><td><em>not available</em></td><td><code>reps</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value to specify the number of iterations for simulating the pseudo confidence envelope (the default is 1000).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="smooth"><td><em>not available</em></td><td><code>smooth</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> logical to specify whether the results from the simulation should be smoothed (the default is True).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="bass"><td><em>not available</em></td><td><code>bass</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> numeric value that controls the degree of smoothing (the default is 0).<br><span class="small">Python: Accepted but has no effect, because the envelope is not available yet.</span></td></tr><tr data-args="" data-r="label"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>label</code></td><td><code>n/a</code></td><td>argument to control the labeling of the points (the default is False). See &#x27;Details&#x27;.<br><span class="small">Python: Label=&quot;out&quot; needs the envelope and therefore raises an error.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>label</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="offset"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>offset</code></td><td><code>n/a</code></td><td>argument to control the distance between the points and the corresponding labels.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>offset</code>, default <code>0.3</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pos"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>pos</code></td><td><code>n/a</code></td><td>argument to control the position of the labels.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>pos</code>, default <code>13</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="lty"><td><em>not an argument of qqnorm_rma_glmm</em></td><td><code>lty</code></td><td><code>n/a</code></td><td>optional argument to specify the line type for the diagonal line and the pseudo confidence envelope. If unspecified, the function sets this to [&quot;solid&quot;, &quot;dotted&quot;] by default.<br><span class="small">Python: Only for rma_uni fits.</span><br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>lty</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="kw" data-r="..."><td><code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> <br><span class="small">Python: The Python function has no catch-all argument; unknown keywords raise an error.</span><br><span class="small">Python: also accepted here: <code>draw</code> (If False, the plot is not drawn and only the coordinates are returned.); <code>ax</code> (A matplotlib Axes to draw into.)</span></td></tr><tr data-args="" data-r=""><td><code>seed</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>seed</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>draw</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> If False, the plot is not drawn and only the coordinates are returned.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>draw</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>ax</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> A matplotlib Axes to draw into.<br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>ax</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>_trace</code><br><em>not an argument of qqnorm_rma_glmm</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="qqnorm.html"><code>qqnorm</code></a> (<code>_trace</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The plot shows the theoretical quantiles of a normal distribution on the horizontal axis against the observed quantiles for either the standardized residuals (type=&quot;rstandard&quot;, the default) or the externally standardized residuals (type=&quot;rstudent&quot;) on the vertical axis (see residuals for details on the definition of these residual types).</p><p>For reference, a line is added to the plot with a slope of 1, going through the (0,0) point.</p><p>For rma_uni fits, R can also add a pseudo confidence envelope to the plot. The envelope is created based on the quantiles of sets of pseudo residuals simulated from the given model (for details, see Cook &amp; Weisberg, 1982). The number of sets simulated can be controlled with the reps argument. When smooth=TRUE, the simulated bounds are smoothed with Friedman&#x27;s SuperSmoother. The bass argument can be set to a number between 0 and 10, with higher numbers indicating increasing smoothness. If bonferroni=TRUE, the envelope bounds are Bonferroni corrected, so that the envelope can be regarded as a confidence region for all k residuals simultaneously. The default however is bonferroni=FALSE, which makes the plot more sensitive to deviations from normality.</p><p>With the label argument, one can control whether points in the plot will be labeled (e.g., to identify outliers). If label=&quot;all&quot; (or label=True), all points in the plot will be labeled. If label=&quot;out&quot;, points falling outside of the confidence envelope will be labeled. Finally, one can also set this argument to a numeric value (between 1 and k), to specify how many of the most extreme points should be labeled (for example, with label=1 only the most extreme point is labeled, while with label=3, the most extreme, and the second and third most extreme points are labeled). With the offset argument, one can adjust the distance between the labels and the corresponding points. The pos argument is the position specifier for the labels (1, 2, 3, and 4, respectively indicate positions below, to the left of, above, and to the right of the points; 13 places the labels below the points for points that fall below the reference line and above otherwise; 24 places the labels to the left of the points for points that fall above the reference line and to the right otherwise).</p>
```

## Value

```{raw} html
<p>A list with components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>x</code></td><td><code>x</code></td><td>the x-axis coordinates of the points that were plotted.</td></tr><tr><td><code>y</code></td><td><code>y</code></td><td>the y-axis coordinates of the points that were plotted.</td></tr></tbody></table><p>Note that the list is returned invisibly.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Cook, R. D., &amp; Weisberg, S. (1982). Residuals and influence in regression. London: Chapman and Hall.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219-254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Wang, M. C., &amp; Bushman, B. J. (1998). Using the normal quantile plot to explore meta-analytic data sets. Psychological Methods, 3(1), 46-54. <a href="https://doi.org/10.1037/1082-989X.3.1.46">https://doi.org/10.1037/1082-989X.3.1.46</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li><li><a href="rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/qqnorm.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, qqnorm

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit random-effects model
res = rma("yi", "vi", data=dat)
### draw QQ plot
qqnorm(res, grid=True)   # R default envelope=TRUE (guarded: it raised NotImplementedInPort in earlier versions)
qqnorm(res, grid=True, envelope=False)
### fit mixed-effects model with absolute latitude as moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
### draw QQ plot
qqnorm(res, grid=True)   # R default envelope=TRUE (guarded: it raised NotImplementedInPort in earlier versions)
qqnorm(res, grid=True, envelope=False)
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>qqnorm.rma.glmm (method not available: R&#x27;s error text)</dd>
<dt>R reference cases</dt><dd>6</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>6 of the 6 R cases matched, 0 did not; 6 of the 6 are R errors, which Python also raised with the same text in 6 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of the Python side only on 7 December 2026, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-plot-returns-dispatch-r14); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pd))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun: the first comparison gave 445 of 465 (plots, dispatch); <code>metafor</code> for Python was then fixed (class-check texts, plot_permutest panel names, curly quotes in a message, cbind on escalc objects; later, plot, points, aggregate and rbind on plain data frames and lists) and only the Python side was rerun against the same stored R results and the same tolerances. The latest rerun, 7 December 2026, gave 462 of 465: post-fix rerun, not blind. The comparison is not blind to these results. Of the 462 matches in this comparison, 86 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 463 of 465 cases (462 before). Script repair of 13 December 2026, made after the results were seen (not blind): the record script asserted that every case with a typed cause still failed, which stopped it once the plot_permutest case without zval.perm matched after the fix; it now asserts only that every failing case has a typed cause. No case, R value, tolerance or outcome changed. </p>
<dl class="ev">
<dt>Group</dt><dd>qqnorm_rma_glmm (returned plot data on every model class, edge inputs and named arguments)</dd>
<dt>R reference cases</dt><dd>13</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>13 of the 13 compared R cases matched, 0 did not; 13 of the 13 are R errors, which Python also raised with the same text in 13; first comparison 13 of 13 (first comparison on 6 December 2026 (984 of 1241); rerun the same day after the repair of three faults of the comparison script (1051); reruns of the Python side only on 7 December (1069) and 8 December 2026 (1165 of 1241) against the same stored R results, tolerances and comparison script; post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 12 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-regtest-gosh-addpoly-r2-12dec/plotdata); post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pl); post-fix rerun of 15 December 2026 on the committed source of the package (local git commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pl))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Returned plot data (the sequence of drawing calls with every argument R recorded, the plot limits, hist and density results, and every returned value) on every model class, edge inputs and named arguments. This is a post-fix rerun of an earlier comparison of the same 1241 cases, not blind: the first comparison gave 984 of 1241 matched and 257 not; three faults of that comparison&#x27;s own script were then repaired (the 1e-12 change did not reach one data set; qqnorm was called with an envelope and seed for rma_mh and rma_peto; the pairs layout of plot_gosh), R and <code>metafor</code> for Python were run again, and 1051 of 1241 matched. In that rerun 67 cases changed from not matched to matched, none the other way; <code>metafor</code> for Python&#x27;s output was identical to the first run for all 1241 cases. The rerun of 7 December 2026 (post-fix rerun, not blind; Python side only) matched 1069 of 1241: 18 radial cases changed to matched (the number of points on the arc now equals R&#x27;s), none the other way. The rerun of 8 December 2026 (same conditions) matched 1165 of 1241: 96 plots of a fit with an infinite estimate of weight zero changed to matched, none the other way. The 76 unmatched cases are 1 differences of the package, 36 undecided numeric differences on rma_glmm (UM.FS), 20 where R&#x27;s own rounding error is shown by a 50-digit calculation, 14 R numerical noise on rma_glmm, and 5 faults of R that <code>metafor</code> for Python does not copy. Of the differences of the package, 0 are calls with an extra argument that now complete but do not pass the argument on to the drawing calls as R does, and 0 still stop on an unknown argument. 431 arguments that are R expressions or functions were not compared. 1 error cases stop on both sides with different text, and they are counted as unmatched. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole then matched 1166 of 1241 cases (1165 before). Independently verified, with caveats: the verifier checked the first comparison (984 of 1241, recounted exactly); none of the three reruns was checked separately. Caveats: 984 is not 984 plots matching: of the 970 cases in which R completes, 740 matched in the first comparison, and in 244 of the 271 cases where R stops <code>metafor</code> for Python stops with the same message; the plot data are the package&#x27;s own record of its drawing calls against a trace of R&#x27;s graphics calls, with no pixels compared; qqnorm on rma_glmm and rma_mv, and the 43 text matches of regplot, mean &#x27;stops like R&#x27;, not verified output; 12 labbe matches reproduce an internal R error text; 11 differences of the package are curly against straight quotes in a message; the rma_glmm numeric gaps are up to 3e-5 relative, so do not read these plots as agreeing within tolerance; the comparison is not blind: its code was written after R values for 104 of the 1241 cases already existed. Post-fix rerun, not blind: the previous rerun matched 13 of 13; the rerun of 7 December matched 13 of 13; the rerun of 13 December matched 13 of 13; the post-fix rerun matched 13 of 13. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 0 numbers were compared in these cases. Run again on 11 December 2026 on the source of that day against fresh R 5.3-4 (comparison folder py-qqnorm-radial-r15, same cases and tolerances): 13 of 13 matched then. State of the package at run time: the counts given here are from the rerun of 15 December 2026, on Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local git commit d85341f4 (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. The record published on 9 December predates a later rerun of the same comparison; this one is regenerated from it (no script fault was found in this suite). On 15 December 2026 the Python side alone was run again on the committed source of local git commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 50 cases changed to matched and none to not matched; the comparison as a whole now matches 1216 of its 1241 compared cases (1166 of 1241 before; skipped cases and rows not run are not counted). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#prd_qqnorm_rma_glmm_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.qqnorm_rma_glmm(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html"><code>qqnorm.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/qqnorm.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/qqnorm_rma_glmm.html"><code>qqnorm_rma_glmm</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/qqnorm.rma.html"><code>qqnorm.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/qqnorm.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>qqnorm.rma.glmm</code>.</p>
<p>R help page: <a href="topics/qqnorm.rma.html"><code>qqnorm.rma</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
