```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_selmodel`

```{raw} html
<p class="rd-title sig-summary">Print and Summary Methods for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_selmodel(</span><span class="sig-l">    x, digits=None, showfit=False, signif_stars=True, signif_legend=None,</span><span class="sig-l">    num=False, legend=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L366-L490">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.rma.html"><code>print.rma</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: print.rma.uni() for an object of model &quot;rma.uni.selmodel&quot; (class c(&quot;rma.uni.selmodel&quot;, &quot;rma.uni&quot;, &quot;rma&quot;)).</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples.</p><h4 class="py-notes-h">Description: the Python version</h4><ul><li>Printing and summarising rma_glmm fits is not available from the top-level functions in Python yet.</li></ul><h4 class="py-notes-h">Details: the Python version</h4><ul><li>R can create styled/coloured output with the crayon package; the output here is plain text.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>The print functions write the text and return None. summary returns the fitted model wrapped in an object (SummaryRma) that prints with the fit statistics; its fields are those of the model.</p></div>
```

## Description

```{raw} html
<p>Functions to print fitted models from rma_uni, rma_mh, rma_peto, rma_glmm and rma_mv, and to summarise them.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'rma.uni'
res.print(
    digits=None, showfit=False, signif_stars=True, signif_legend=None,
    num=False, file=None
)
# S3 method for class 'rma.mh'
res.print(digits=None, showfit=False, file=None, **kw)
# S3 method for class 'rma.peto'
res.print(digits=None, showfit=False, file=None, **kw)
# S3 method for class 'rma.glmm'
# not available in Python: print.rma.glmm()
# S3 method for class 'rma.mv'
render_rma_mv(
    x, digits=None, showfit=False, signif_stars=True, signif_legend=None,
    num=False, legend=None
)
# S3 method for class 'rma'
summary(object, *args, **kw)
# S3 method for class 'summary.rma'
render_summary_rma_mv(
    x, digits=None, signif_stars=True, signif_legend=None, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model from rma_uni, rma_mh, rma_peto, rma_glmm or rma_mv, or the result of summary (for print).</td></tr><tr data-args="" data-r="object"><td><em>not an argument of render_selmodel</em></td><td><code>object</code></td><td><code>n/a</code></td><td>A fitted model (for summary).<br><span class="small">Python: taken by <a href="summary_rma.html"><code>summary_rma</code></a> (<code>object</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the value is taken from the object.</td></tr><tr data-args="showfit" data-r="showfit"><td><code>showfit</code></td><td><code>showfit</code></td><td><code>False</code></td><td>Whether the fit statistics and information criteria should be printed (the default is False for print and True for summary).</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>Whether p-values should be encoded visually with significance stars. In R the default comes from the show.signif.stars option (TRUE unless changed); here the default is True.<br><span class="small">Python: Not accepted for rma_mh and rma_peto fits, as in R.</span></td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>Whether the legend for the significance stars should be printed. Defaults to the value of signif_stars.</td></tr><tr data-args="" data-r="..."><td><em>not an argument of render_selmodel</em></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments.<br><span class="small">Python: Only file (an open text stream; default sys.stdout) is used.</span></td></tr><tr data-args="num" data-r="..."><td><code>num</code></td><td><code>...</code></td><td><code>False</code></td><td><strong>In R passed through <code>...</code> (as <code>num</code>).</strong> Whether to number the rows of the coefficient table. (R accepts this through its dots.)</td></tr><tr data-args="legend" data-r=""><td><code>legend</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output includes:</p><p>the log-likelihood, deviance, AIC, BIC and AICc value (when showfit=True or by default for summary).</p><p>for rma_uni and rma_glmm fits, the amount of (residual) heterogeneity in the random/mixed-effects model (the estimate of $\tau^2$ and its square root). Suppressed for equal-effects models. The (asymptotic) standard error of the estimate of $\tau^2$ is also given (where possible).</p><p>for rma_mv fits, a table with information about the variance components and correlations in the model. For $\sigma^2$ components, the estimate and its square root are given, together with the number of values/levels, whether the component was fixed or estimated, and the name of the grouping variable/factor. If the R argument was used to give a known correlation matrix for a random effect, this is also shown. For models with a &#x27;~ inner | outer&#x27; formula term, the names of the inner and outer grouping variables/factors and their numbers of values/levels are given. In addition, for each $\tau^2$ component, the estimate and its square root are given, the number of effect size estimates observed at each level of the inner grouping variable/factor (only for struct=&quot;HCS&quot;, &quot;DIAG&quot;, &quot;HAR&quot; and &quot;UN&quot;) and whether the component was fixed or estimated. Finally, either the estimate of $\rho$ (for struct=&quot;CS&quot;, &quot;AR&quot;, &quot;CAR&quot;, &quot;HAR&quot; or &quot;HCS&quot;) or the whole estimated correlation matrix (for struct=&quot;UN&quot;) between the levels of the inner grouping variable/factor is given, again showing whether each correlation was fixed or estimated and how often each combination of levels of the inner grouping variable/factor was observed across the levels of the outer grouping variable/factor. If there is a second &#x27;~ inner | outer&#x27; term, the same information is given for the $\gamma^2$ and $\phi$ components.</p><p>for rma_uni fits: the $I^2$ statistic, which estimates (in percent) how much of the total variability in the effect size estimates (heterogeneity plus sampling variability) can be attributed to heterogeneity among the true effects (for a meta-regression model, how much of the unaccounted variability can be attributed to residual heterogeneity); the $H^2$ statistic, which estimates the ratio of the total amount of variability in the effect size estimates to the amount of sampling variability (for a meta-regression model, the ratio of the unaccounted variability to the sampling variability); and the $R^2$ statistic, which estimates the amount of heterogeneity accounted for by the moderators and can be regarded as a pseudo $R^2$ statistic (Raudenbush, 2009), only given for models with moderators. See Note for how these are computed.</p><p>for rma_glmm fits, the amount of study level variability (only for models that treat study level differences as a random effect).</p><p>the results of the test for (residual) heterogeneity: the usual $Q$-test for heterogeneity without moderators and the $Q_E$-test for residual heterogeneity with moderators. For rma_glmm fits, the results of a Wald-type test and a likelihood ratio test are given (see rma_glmm).</p><p>the results of the omnibus (Wald-type) test of the coefficients in the model (the indices of the tested coefficients are also shown). Suppressed if the model has only one coefficient (for example only an intercept, as in equal- and random-effects models).</p><p>a table with the estimated coefficients, standard errors, test statistics, p-values and confidence interval bounds.</p><p>the Cochran-Mantel-Haenszel test and Tarone&#x27;s test for heterogeneity (only when analysing odds ratios with the Mantel-Haenszel method, that is, for rma_mh fits).</p>
```

## Value

```{raw} html
<p>The <code>print</code> functions do not return an object. The <code>summary</code> function returns the object passed to it (with additional class <code>&quot;summary.rma&quot;</code>).</p>
```

## Note

```{raw} html
<p>For random-effects models, the $I^2$ statistic is computed with $I^2 = 100\% \times \hat{\tau}^2 / (\hat{\tau}^2 + \tilde{v})$, where $\hat{\tau}^2$ is the estimated value of $\tau^2$ and $\tilde{v} = (k-1) \sum w_i / ((\sum w_i)^2 - \sum w_i^2)$, where $w_i = 1/v_i$ is the inverse of the sampling variance of the $i$th study ($\tilde{v}$ is equation 9 in Higgins &amp; Thompson, 2002, and can be regarded as the &#x27;typical&#x27; within-study variance of the effect size estimates). The $H^2$ statistic is computed with $H^2 = (\hat{\tau}^2 + \tilde{v}) / \tilde{v}$. Analogous equations are used for mixed-effects models. Therefore, the values of $I^2$ and $H^2$ change with the estimator of $\tau^2$. For random-effects models, $I^2$ and $H^2$ are often computed as $I^2 = (Q-(k-1))/Q$ and $H^2 = Q/(k-1)$, where $Q$ is the statistic of the test for heterogeneity and $k$ the number of studies. The equations used here are more general and keep $I^2$ and $H^2$ consistent with the estimated value of $\tau^2$ (if $\hat{\tau}^2 = 0$, then $I^2 = 0$ and $H^2 = 1$; if $\hat{\tau}^2 &gt; 0$, then $I^2 &gt; 0$ and $H^2 &gt; 1$). The two definitions coincide when using the DerSimonian-Laird estimator of $\tau^2$ (the common equations are special cases of the more general ones). For the conventional definitions, use method=&quot;DL&quot; when fitting the model with rma_uni. The conventional definitions are also used automatically for equal-effects models. For mixed-effects models, the pseudo $R^2$ statistic (Raudenbush, 2009) is computed with $R^2 = (\hat{\tau}_{RE}^2 - \hat{\tau}_{ME}^2) / \hat{\tau}_{RE}^2$, where $\hat{\tau}_{RE}^2$ is the estimate of $\tau^2$ from the random-effects model (total heterogeneity) and $\hat{\tau}_{ME}^2$ the estimate from the mixed-effects model (residual heterogeneity). If $\hat{\tau}_{RE}^2 &lt; \hat{\tau}_{ME}^2$, $R^2$ is set to zero (and also if $\hat{\tau}_{RE}^2 = 0$). Again, $R^2$ changes with the estimator of $\tau^2$. It is only computed when the random-effects model is nested within the mixed-effects model. The anova function can also compute $R^2$ for any two nested models. The pseudo $R^2$ may not be very accurate unless $k$ is large (López-López et al., 2014). For fixed-effects with moderators models, $R^2$ is the standard $R^2$ (coefficient of determination) based on weighted least squares; to be precise, the adjusted $R^2$ is given, since $k$ is often small in meta-analyses.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Higgins, J. P. T., &amp; Thompson, S. G. (2002). Quantifying heterogeneity in a meta-analysis. Statistics in Medicine, 21(11), 1539-1558. <a href="https://doi.org/10.1002/sim.1186">https://doi.org/10.1002/sim.1186</a></li><li>López-López, J. A., Marín-Martínez, F., Sánchez-Meca, J., Van den Noortgate, W., &amp; Viechtbauer, W. (2014). Estimation of the predictive power of the model in mixed-effects meta-regression: A simulation study. British Journal of Mathematical and Statistical Psychology, 67(1), 30-48. <a href="https://doi.org/10.1111/bmsp.12002">https://doi.org/10.1111/bmsp.12002</a></li><li>Raudenbush, S. W. (2009). Analyzing effect sizes: Random effects models. In H. Cooper, L. V. Hedges, &amp; J. C. Valentine (Eds.), The handbook of research synthesis and meta-analysis (2nd ed., pp. 295-315). New York: Russell Sage Foundation.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li></ul>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>print.rma.uni of rma.uni.selmodel fits (printed text; types beta, halfnorm, negexp, logistic, power, stepfun)</dd>
<dt>R reference cases</dt><dd>33</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>33 of the 33 R cases matched, 0 did not; 1 of the 33 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-printers-selperm-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/ps); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/ps))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun, third: the first comparison gave 191 of 210 (printers); the package was then fixed (class-check texts, number formatting in format_real) and only the Python side was rerun, which gave 200 of 210, and again on 6 December 2026 and on 9 December 2026 with the same 200. On 9 December 2026 the comparison script was repaired after the results were seen (not blind): in the four format_real cases fmt/avogadro-d8, fmt/exp3-mixed, fmt/huge300, fmt/tiny300 the two sides had been given different input numbers, because R reads four typed constants a few ulps off, and the package is now given the numbers R used. Run again on 10 December 2026 on the package after further fixes, it gave 204 of 210: those 4 cases changed to matched and none changed from matched to not matched. Each rerun used the same stored R results and the same tolerances. The comparison is not blind to these results. Of the 204 matches in this comparison, 11 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the format_real cases hand the package the doubles R used, because R&#x27;s parser reads four typed constants a few ulps off, so the two sides had different inputs; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched (fmt/nan, fmt/nan-mid, perm/LS, perm/LS-d2-nostars, perm/LS-legend-false, sel/FE) and none to not matched; the comparison as a whole now matches 210 of its 210 compared cases (204 of 210 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 210 of its 210 compared cases (210 of 210 before; skipped cases and rows not run are not counted). </p>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (printers_selperm_render_selmodel_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), so it does not show which of the switches a given case depends on. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#printers_selperm_render_selmodel_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_selmodel(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/print.rma.html"><code>print.rma</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.rma.html"><code>print.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.rma.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.rma.uni</code>.</p>
<p>R help page: <a href="topics/print.rma.html"><code>print.rma</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.rma</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
